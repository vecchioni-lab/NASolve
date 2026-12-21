"""Station-wise shared rigid displacements. Scattering objective is a guide only."""
import gemmi
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import block_diag
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

from .topostitch_helix import require


def _norm(x):
    return np.linalg.norm(x, axis=-1)


def _unit(x):
    length = _norm(x)
    require(np.min(length) > 1.e-6, "Degenerate helical axis.")
    return x/length[...,None]


def turns(graph, xyz):
    """Compare local slopes of each paired rail midpoint trace in the track frame."""
    names = ["C1'", "N1", "C2", "N3", "C4", "C5", "C6"]

    def markers(site):
        atoms = graph["table"][site][1]
        points = xyz[[atoms[name] for name in names]]
        return np.array([points[0], points[1:].mean(axis=0)])

    rows = []
    for tr in graph["tracks"]:
        left, right = tr["left"], tr["right"]
        n, step = len(left), tr["step"]
        if n < 15:
            continue
        points = np.array([(markers(a) + markers(b) - (step if i < tr["tips"] else 0)) / 2
                           for i, (a, b) in enumerate(zip(left, right))])
        for half in (7, 10):
            width = 2*half + 1
            if n < width:
                continue
            z = np.arange(half+1)
            phase = z * (2*np.pi/10.5)
            design = np.column_stack((z, np.ones_like(z), np.cos(phase), np.sin(phase)))
            slope = np.linalg.pinv(design)[0]
            for i in range(n) if tr["tips"] else range(half, n-half):
                k = np.arange(i-half, i+half+1)
                path = points[k % n] + (k//n)[:, None, None]*step
                wings = np.stack([path[:half+1], path[half:]])
                direction = np.einsum("i,wijk->wjk", slope, wings)
                lengths = _norm(direction)
                angles = []
                for j in range(2):
                    if min(lengths[:, j]) <= 1.e-6:
                        angles.append(None)
                        continue
                    dot = direction[0,j] @ direction[1,j] / lengths[:, j].prod()
                    angles.append(float(np.degrees(np.arccos(np.clip(dot, -1., 1.)))))
                rows.append(dict(axis=left[i], partner=right[i], window=width,
                                 sugar_deg=angles[0], ring_deg=angles[1]))
    return rows


def frames(graph):
    """Unwrap each axis, and return the centres to each atom's own image."""
    xyz = graph['xyz']
    centre = np.zeros_like(xyz)
    ids = np.full(len(xyz),-1,int)
    bases, axes, sizes = [], [], []
    for track in graph['tracks']:
        x = np.array(track["centres"])
        n = len(x)
        wrap = bool(track['tips'])
        offset = len(axes)
        for i,(a,b) in enumerate(track['groups']):
            indices = np.arange(i-5,i+6) if wrap else np.arange(max(0,i-5),min(n,i+6))
            positions = x[indices%n] + (indices//n)[:,None]*track['step']
            axis = _unit((indices-indices.mean())@positions)
            mid = positions.mean(axis=0)
            if not i:
                first = xyz[graph["table"][track["left"][0]][1]["C1'"]]-mid
                first = _unit(first-axis*(axis@first))
            u = _unit(first-axis*(axis@first))
            axes.append([axis,u,np.cross(axis,u)])
            centre[a] = mid
            centre[b] = mid+(track['step'] if i<track['tips'] else 0.)
            ids[a+b] = offset+i
        extent = n if wrap else n-1
        grid = np.linspace(0,extent,max(3,round(extent/4))+1)
        coefs = np.eye(len(grid))
        if wrap:
            coefs = coefs[:,:-1]
            coefs[-1] = coefs[0]
        else:
            coefs = coefs[:,1:-1]
        weights = CubicSpline(grid,coefs,bc_type='periodic' if wrap else 'clamped')(np.arange(n))
        if not wrap:
            weights[[0,-1]] = 0
        bases.append(weights)
        sizes.append(len(grid)-1)
    require(np.all(ids>=0) and max(_norm(xyz-centre))<=25, "Check complete pair images or an anomalous turn.")
    if 'window' in graph:
        # Use the unwrapped station order for the spline. Each atom retains
        # its own image-specific pivot. Nothing joins the two open termini.
        window = graph['window']
        stations = np.asarray(window['stations'])
        n = len(stations)
        grid = np.linspace(0, n+1, max(3, round((n+1)/4))+1)
        local = CubicSpline(grid, np.eye(len(grid))[:,1:-1], bc_type='clamped')
        basis = np.zeros((len(axes),len(grid)-2))
        offset = sum(len(t['groups']) for t in graph['tracks'][:window['track']])
        basis[offset+stations] = local(np.arange(1,n+1))
        return centre, ids, np.array(axes), basis, [len(grid)-2]
    return centre, ids, np.array(axes), block_diag(*bases), sizes


def _left(w):
    """SO(3) left Jacobian, batched in lab axes."""
    k = np.zeros((len(w),3,3))
    k[:,0,1],k[:,0,2],k[:,1,2] = -w[:,2],w[:,1],-w[:,0]
    k -= k.copy().transpose(0,2,1)
    t = np.maximum(_norm(w),1.e-5)[:,None,None]
    return np.eye(3)+(1-np.cos(t))/t**2*k+(t-np.sin(t))/t**3*(k@k)


def proposal(graph,data):
    """Exact zero replay plus the change in a direct P1 IT92 sum at fixed uniform B."""
    h,fo,model,mult,order,fc = data
    xyz = graph["xyz"]
    require(len(h)*len(xyz)<=24_000_000, "Direct P1 calculation exceeds the bounded trial.")
    centre,ids,axes,basis,sizes = frames(graph)
    i,j = np.array(graph['links']).T
    old = xyz[i]-xyz[j]
    fit = order[np.arange(len(order))%5!=0]
    fq = h@np.array(graph['cell'].frac.mat)
    ss = np.sum(fq**2, axis=1)/4
    element,kind = np.unique(graph['elements'],return_inverse=True)
    table = np.array([[gemmi.Element(str(e)).it92.calculate_sf(float(t)) for e in element]
                      for t in ss])*np.exp(-graph['b']*ss[:,None])
    def blocks(indices, x):
        for start in range(0,len(indices),64):
            k = indices[start:start+64]
            p = (fq[k]* (2*np.pi)) @ x.T
            v = table[k][:,kind]
            yield k,v*np.cos(p),v*np.sin(p)
    direct = np.empty(len(h),complex)
    for k,c,s in blocks(order,xyz):
        direct[k] = c.sum(axis=1)+1j*s.sum(axis=1)
    mismatch = np.linalg.norm(fc-direct)/np.linalg.norm(fc)
    require(mismatch < .025, "Parent factors do not match this model or its scattering convention.")
    constant = model-direct
    weight = 100/fo[fit].sum()
    soft = .20*np.median(fo[fit])
    def pose(a):
        pars = basis@a.reshape(-1,6)
        rv = np.einsum('ij,ijk->ik',pars[:,3:],axes)/9
        spin = Rotation.from_rotvec(rv).as_matrix()
        moved = np.einsum('ijk,ik->ij',spin[ids],xyz-centre)
        candidate = centre+moved+pars[ids,:3]
        if 'window' in graph:
            held = ~basis.any(axis=1)[ids]
            candidate[held] = xyz[held]
        return candidate,moved,rv
    def target(a):
        x,moved,rv = pose(a)
        grad = np.zeros_like(x)
        value = 0.
        for k,c,s in blocks(fit,x):
            z = constant[k]+c.sum(axis=1)+1j*s.sum(axis=1)
            err = mult[k]*np.abs(z)-fo[k]
            length = np.hypot(err,soft)
            value += weight*np.sum(length-soft)
            f = 2*np.pi*weight*mult[k]*err/length/np.maximum(np.abs(z),1.e-12)
            grad += (c*(z.imag*f)[:,None]-s*(z.real*f)[:,None]).T @ fq[k]
        link = x[i]-x[j]
        length = np.maximum(_norm(link),1.e-8)
        delta = length-_norm(old)
        v = link-old
        value += (.13*np.sum(v*v)+.35*delta@delta)/len(i)
        g = 2*(.13*v+.35*(delta/length)[:,None]*link)/len(i)
        np.add.at(grad,i,g)
        np.add.at(grad,j,-g)
        r = x-xyz
        d = _norm(r)
        extra = np.maximum(0.,d-5)
        value += np.mean(.022*d**2+5*extra**2)+.00066*np.mean(a*a)
        grad += 2*(.022+5*extra/np.maximum(d,1.e-6))[:,None]*r/len(x)
        trans = np.zeros((len(axes),3))
        rot = np.zeros_like(trans)
        np.add.at(trans,ids,grad)
        np.add.at(rot,ids,np.cross(moved,grad))
        turn = np.einsum('ni,nij,nkj->nk',rot,_left(rv),axes)/9
        return value,(basis.T@np.column_stack([trans,turn])).ravel()+.00132*a/len(a)
    initial = np.zeros(6*basis.shape[1])
    rng = np.random.default_rng(26)
    a = rng.normal(size=len(initial))*.7
    d = _unit(rng.normal(size=len(initial)))
    numeric = (target(a+1.e-5*d)[0]-target(a-1.e-5*d)[0])/2.e-5
    analytic = target(a)[1]@d
    require(np.isclose(numeric,analytic,rtol=.001,atol=2.e-5), "Guide derivative check failed.")
    fit_result = minimize(target,initial,jac=True,method='L-BFGS-B',
                          options=dict(maxiter=95,maxls=30,ftol=1.e-11,gtol=1.e-6))
    candidate = pose(fit_result.x)[0]
    shift = _norm(candidate-xyz)
    require(np.isfinite(shift).all() and max(shift)<=10, "Excessive or nonfinite helical displacement.")
    def preview(x):
        err = np.zeros_like(fo)
        for k,c,s in blocks(order,x):
            err[k] = np.abs(mult[k]*np.abs(constant[k]+c.sum(1)+1j*s.sum(1))-fo[k])
        return [float(err[k].sum()/fo[k].sum()) for k in (fit,order[::5],order)]
    return candidate, dict(knots=sizes, iterations=int(fit_result.nit), stopping=str(fit_result.message),
                           converged=bool(fit_result.success), derivative=[float(numeric),float(analytic)],
                           relative_direct_error=float(mismatch), max_motion=float(max(shift)),
                           order="working four fifths, exposed complement, all working rows",
                           start=preview(xyz), guide=preview(candidate), opposite=preview(pose(-fit_result.x)[0]))
