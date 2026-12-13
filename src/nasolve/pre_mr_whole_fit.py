"""Fit three rigid duplexes at their drawn crossover ports without an experimental cell."""
from itertools import combinations, product

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from .pre_mr_whole_geometry import local_exclusions, template_geometry


def _unit(v):
    length = np.linalg.norm(v)
    if length < 1.e-8:
        raise ValueError("Coincident crossover centres cannot define a duplex axis")
    return v/length


def _align(a, b):
    a, b = _unit(a), _unit(b)
    axis = np.cross(a, b)
    if np.linalg.norm(axis) < 1.e-10:
        if a@b > 0:
            return np.eye(3)
        axis = np.cross(a, np.eye(3)[np.argmin(abs(a))])
    return Rotation.from_rotvec(_unit(axis)*np.arccos(np.clip(a@b, -1, 1))).as_matrix()


def _triangle(ports, axes):
    """Three measured chord lengths determine the starting triangle, up to a proper pose."""
    nodes = list(combinations(sorted(axes),2))
    incidence = [[edge for edge in nodes if axis in edge] for axis in axes]
    distances = {tuple(sorted((a,b))):np.linalg.norm(ports[a,axis]-ports[b,axis])
                 for axis,(a,b) in zip(axes,incidence,strict=True)}
    ab,ac,bc = [distances[e] for e in combinations(nodes,2)]
    if min(ab,ac,bc) <= 1.e-8 or 2*max(ab,ac,bc) >= ab+ac+bc:
        raise ValueError("The crossover-port spacings cannot form a nondegenerate triangle")
    x = (ab*ab+ac*ac-bc*bc)/(2*ab)
    locations = dict(zip(nodes, np.array([[0.,0.,0.],[ab,0.,0.],[x,np.sqrt(ac*ac-x*x),0.]])))
    rot, origin, dest, unit = [], [], [], []
    for axis,(a,b) in zip(axes,incidence,strict=True):
        p, q = ports[a,axis], ports[b,axis]
        s, t = locations[a], locations[b]
        origin.append((p+q)/2)
        dest.append((s+t)/2)
        unit.append(_unit(t-s))
        rot.append(_align(q-p,t-s))
    return list(map(float,(ab,ac,bc))), tuple(np.array(v) for v in (rot,origin,dest,unit))


def fit_rods(keys, xyz, rods, sequences, axes):
    crossings, pairs, targets, sign = template_geometry(keys, xyz, rods, sequences)
    index = {k:i for i,k in enumerate(keys)}
    owner = np.array([axes.index(rods[k[:2]]) for k in keys])
    blocked = local_exclusions(keys)
    ends, ports = [], {}
    for c,i in crossings:
        a,b = rods[c,i],rods[c,i+1]
        edge = tuple(sorted((a,b)))
        for arm,n,atom in [(a,i,"O3'"),(b,i+1,"P")]:
            ports.setdefault((edge,arm),[]).append(xyz[index[c,n,atom]])
        ends.extend([(index[c,i,left],index[c,i+1,right]) for left,right in pairs])
    lengths,(rot,origin,dest,axes_u) = _triangle({e:np.mean(p,axis=0) for e,p in ports.items()},axes)
    centred = xyz-origin[owner]
    left,right = np.array(ends).T
    ideal = np.tile(targets,len(crossings))
    sigma = np.tile([.10,.20,.22,.25,.25],len(crossings))

    def near(x, cutoff):
        i,j = cKDTree(x).query_pairs(cutoff,output_type="ndarray").T
        eligible = (owner[i]!=owner[j]) & ~np.isin(i*len(keys)+j,blocked)
        return i[eligible], j[eligible]

    def place(basis, v, ids):
        r,t = basis.copy(),dest.copy()
        relative = v.reshape(2,6)
        r[1:]=Rotation.from_rotvec(relative[:,:3]).as_matrix()@basis[1:]
        t[1:]+=relative[:,3:]
        owners=owner[ids]
        return np.einsum("nij,nj->ni",r[owners],centred[ids])+t[owners]

    def residual(x, l, r, a, b):
        links = (np.linalg.norm(x[l]-x[r],axis=1)-ideal)/sigma
        floor = np.minimum(np.linalg.norm(x[a]-x[b],axis=1)-2.45,0.)/.25
        return np.r_[links,floor]

    def score(x):
        value = residual(x,left,right,*near(x,2.45))
        return float(value@value)

    zero = np.zeros(12)
    grid = []
    for degrees in product(range(-150,151,60),repeat=3):
        basis = Rotation.from_rotvec(axes_u*np.deg2rad(degrees)[:,None]).as_matrix()@rot
        grid.append((score(place(basis,zero,slice(None))),degrees,basis))
    grid.sort(key=lambda row:(row[0],row[1]))
    fits, winner = [], None
    for starting, degrees, basis in grid[:24]:
        v = zero.copy()
        for radius in (5.5,3.6):
            near_left,near_right = near(place(basis,v,slice(None)),radius)
            ids = np.unique(np.r_[left,right,near_left,near_right])
            local = [np.searchsorted(ids,k) for k in (left,right,near_left,near_right)]
            fit = least_squares(lambda value: residual(place(basis,value,ids),*local),v,
                                max_nfev=150,ftol=1.e-8,xtol=1.e-8,gtol=1.e-8)
            v = fit.x
        x = place(basis,v,slice(None))
        objective = score(x)
        info = {"initial_roll_deg":list(degrees),"initial_objective":starting,"objective":objective,
                "last_fit_converged":bool(fit.success),"last_fit_evaluations":int(fit.nfev)}
        fits.append(info)
        if winner is None or (objective, degrees) < winner[0]:
            winner = (objective, degrees), x
    fits.sort(key=lambda row:(row["objective"],row["initial_roll_deg"]))
    return winner[1],sign,{"method":"two anchored crossover ports per rigid duplex with interarm heavy-atom exclusion",
        "axes":axes, "starting_triangle_lengths_A":lengths, "grid_size":len(grid), "local_fits":fits,
        "selected_roll_deg":fits[0]["initial_roll_deg"],"crossovers":[[c,i,i+1] for c,i in crossings],
        "crossover_targets_A":[{"atoms":[a,b],"median_intact_template_distance_A":float(t)}
                               for (a,b),t in zip(pairs,targets,strict=True)],
        "nonbonded_floor_A":2.45,"nonbonded_width_A":.25,"named_phosphate_order":sign}
