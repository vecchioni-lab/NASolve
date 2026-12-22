"""Bind the paired transform to an explicit full P1 track, topology and working amplitudes."""
from __future__ import annotations

import json
from pathlib import Path
import re

import gemmi
import numpy as np

from .model_assessment import file_sha256
from .topostitch_inspect import _unique_object

_PAIRS = {'AT': [('N1','N3'), ('N6','O4')], 'GC': [('O6','N4'), ('N1','N3'), ('N2','O2')]}
_RING = 'N1 C2 N3 C4 C5 C6'.split()


def require(valid, message):
    if not valid:
        raise ValueError(message)


def _span(text):
    match = re.fullmatch(r"([A-Za-z0-9]):(-?\d{1,4})\.\.(-?\d{1,4})", str(text))
    require(match, "Use inclusive chain ranges such as A:1..12 and B:12..1.")
    a, b = int(match[2]), int(match[3])
    step = 1 if b >= a else -1
    return [f"{match[1]}:{i}" for i in range(a, b+step, step)]


def atoms(path):
    require(path.suffix.lower()==".pdb","Use a native PDB for motion. Inspection also accepts CIF.")
    s = gemmi.read_pdb(str(path), split_chain_on_ter=True)
    require(len(s) == 1 and s.find_spacegroup() and s.find_spacegroup().number == 1 and
            s.cell.is_crystal(), "Motion requires one P1 model.")
    table, strands, xyz, elements, values = {}, {}, [], [], []
    for chain in s[0]:
        require(len(chain)>0,"Empty chain.")
        require(re.fullmatch('[A-Za-z0-9]', chain.name) and chain.name not in strands,
                "Use distinct single-character physical strands without internal TERs.")
        seq = strands[chain.name] = []
        for res in chain:
            name = f"{chain.name}:{res.seqid}"
            require(res.name in ('DA','DC','DG','DT') and not res.seqid.icode.strip()
                    and name not in table, "Only unambiguous complete standard DNA is supported.")
            seq.append(name)
            idx = {}
            for a in res:
                require(not a.altloc.strip('\x00 ') and a.name not in idx and a.occ == 1
                        and a.element.name in ('P','O','N','C') and a.element.name == a.name[0]
                        and not a.aniso.nonzero(), f"Unsupported atom, occupancy or ADP at {name}.")
                idx[a.name] = len(xyz)
                xyz.append(a.pos.tolist())
                elements.append(a.element.name)
                values.append(a.b_iso)
            needed = set(_RING + "O5' O4' C1' C2' C3' C4' C5' O3'".split())
            needed.update(dict(A='N9 N7 C8 N6', G='N9 N7 C8 N2 O6', T='C7 O2 O4', C='N4 O2')[res.name[1]].split())
            if len(seq)>1 or 'P' in idx:
                needed.update(['P','OP1','OP2'])
            if len(seq)==1 and 'P' in idx:
                needed.add('OP3')
            require(set(idx) == needed, f"Check complete DNA and terminal chemistry at {name}.")
            table[name] = (res.name[1], idx)
    require(0<len(xyz)<=10000 and len(set(values))==1 and 0<values[0]<300 and
            np.isfinite(xyz).all(), "Motion supports up to 10000 heavy atoms with one positive isotropic B.")
    return s.cell, table, strands, np.array(xyz), elements, values[0]


def _contacts(code):
    if code in _PAIRS:
        return _PAIRS[code]
    require(code[::-1] in _PAIRS, f"Noncanonical {code} needs separate review.")
    return [(b,a) for a,b in _PAIRS[code[::-1]]]


def track(model, plans):
    cell, table, strands, xyz, elements, b = atoms(model)
    bb = np.array(cell.orth.mat)
    get = lambda r, k: table[r][1][k]
    links = [(get(a,"O3'"),get(z,'P')) for strand in strands.values() for a,z in zip(strand,strand[1:])]
    require(links and all(1.25 <= np.linalg.norm(xyz[i]-xyz[j]) <= 2.10 for i,j in links),
            "Interior O3′–P gap or missing link. Supply the correct physical strands.")
    require(type(plans) is list and 1 <= len(plans) <= 100, "Supply a complete list of tracks.")
    seen, tracks, assignment, contacts, stacks = set(), [], {}, [], []
    for plan in plans:
        require(type(plan) is dict and set(plan)=={'axis','return','repeat','tips'},
                "Each track needs axis, return, repeat and tips.")
        left = _span(plan['axis'])
        require(type(plan['return']) is list and 0<len(plan['return'])<=len(table),
                "Specify the ordered partner spans.")
        right = [site for item in plan['return'] for site in _span(item)]
        require(len(left)==len(right) and left==strands.get(left[0][0]) and len(left)>=9,
                "Require the whole forward strand and one partner at each of at least nine stations.")
        repeat, tips = plan['repeat'], plan['tips']
        require(type(repeat) is list and len(repeat)==3 and all(type(n) is int and abs(n)<=4 for n in repeat)
                and type(tips) is int and 0<=tips<=len(left)-5 and bool(tips)==any(repeat),
                "Use the actual integer repeat and its leading external paired count, or zeros.")
        step = bb @ repeat
        centres, groups = [], []
        for k, (u,v) in enumerate(zip(left,right)):
            require(u!=v and u in table and v in table and not {u,v}&seen,
                    f"Missing or multiply assigned site near {u}/{v}.")
            if k and right[k-1][0] == v[0]:
                prev = strands[v[0]].index(right[k-1])
                require(strands[v[0]].index(v) == (prev-1)%len(strands[v[0]]),
                        "The returning rail must be antiparallel, including at its nick.")
            seen.update([u,v])
            shift = -step if k<tips else np.zeros(3)
            for site in (u,v):
                assignment[site] = len(tracks),k
            groups.append([list(table[t][1].values()) for t in (u,v)])
            centres.append((xyz[get(u,"C1'")]+xyz[get(v,"C1'")]+shift)/2)
            names = _contacts(table[u][0]+table[v][0])
            for a,z in names:
                i,j = get(u,a), get(v,z)
                d = np.linalg.norm(xyz[i]-xyz[j]-shift)
                # A borderline starting contact is repairable. The output screen
                # remains 2.40–3.50 Å. Do not admit an open or colliding track.
                require(2.2<=d<=4., f"Inspect {u} {a} / {v} {z} at {d:.3f} Å. Repair register or image first.")
                contacts.append((i,j,shift.tolist(),k<tips))
        path = centres + ([centres[0]+step] if tips else [])
        require(np.all((np.linalg.norm(np.diff(path,axis=0),axis=1) >= 1.5) &
                       (np.linalg.norm(np.diff(path,axis=0),axis=1) <= 6.5)),
                "Register or repeat interrupts the paired axis.")
        tracks.append(dict(left=left, right=right, centres=centres, groups=groups,
                           step=step, tips=tips))
    require(seen==set(table), "Every nucleotide must be assigned once.")
    for seq in strands.values():
        for u,v in zip(seq,seq[1:]):
            i,a = assignment[u]
            j,z = assignment[v]
            if i==j:
                size = len(tracks[i]['left'])
                require(abs(a-z)==1 or (abs(a-z)==size-1 and tracks[i]['tips']),
                        "Unexplained within-track step.")
                stacks.append((u,v))
    return dict(tracks=tracks, links=links, contacts=contacts, table=table, xyz=xyz,
                cell=cell, elements=elements, b=b, stacks=stacks)


def guide_window(graph, endpoints):
    """Resolve an inclusive window in the declared forward direction, never by proximity."""
    require(isinstance(endpoints,list) and len(endpoints)==2
            and all(isinstance(site,str) for site in endpoints),
            "Supply two forward sites in window, for example [\"B:37\", \"B:6\"].")
    first, last = endpoints
    hits = [(i,t) for i,t in enumerate(graph["tracks"]) if first in t["left"] and last in t["left"]]
    require(len(hits)==1, "Window endpoints must lie on one declared forward rail.")
    index, track = hits[0]
    rail = track["left"]
    start, end = rail.index(first), rail.index(last)
    if end < start:
        require(track["tips"], "A window can wrap only on a declared repeat.")
        end += len(rail)
    require(end-start>=3, "Move at least four complete paired stations.")
    require(end-start+1<=len(rail)-2 and (track["tips"] or (start>0 and end<len(rail)-1)),
            "Leave a fixed flanking station at each boundary.")
    stations = [k%len(rail) for k in range(start,end+1)]
    atoms = sorted(a for k in stations for group in track["groups"][k] for a in group)
    return dict(track=index, stations=stations, atoms=atoms,
                axis=[rail[k] for k in stations], partner=[track["right"][k] for k in stations])


def _column(table, key):
    cols = [c for c in table.columns if c.label==key]
    require(len(cols)==1, f"Require exactly one {key} column.")
    return cols[0].array.astype(float)


def measured(path, cell):
    mtz = gemmi.read_mtz_file(str(path))
    require(mtz.spacegroup and mtz.spacegroup.number==1 and cell.is_similar(mtz.cell,.0001,.02),
            "Working data have a different cell or symmetry.")
    return mtz


def _check_printed_factors(f, amplitudes, observed, combined, phase, scale, *, k1=1.):
    """Check a terminal writer against the rounding envelope of its complex MTZ fields."""
    positive = ('K_ISOTROPIC', 'K_ANISOTROPIC')
    waves = ('FCALC', 'FMASK', 'FMODEL')
    require(all(np.all(f(k) > 0) for k in positive)
            and all(np.all(f(k) >= 0) for k in waves + ('K_MASK',))
            and all(np.all(abs(f('PHI'+k)) <= 360) for k in waves)
            and np.array_equal(f('PHIFMODEL'), phase)
            and np.array_equal(f('FMODEL'), amplitudes),
            "Inconsistent release phases, amplitudes or scale factors.")

    def half(k):
        return .5 * np.spacing(abs(f(k)).astype('f4')).astype(float)

    def polar(k):
        # |exp(i*x)-exp(i*y)| <= |x-y| in radians.
        return half(k) + (f(k)+half(k))*np.deg2rad(half('PHI'+k))

    def product(a,b,da,db):
        return abs(a)*db + abs(b)*da + da*db

    k, l = positive
    d_scale = product(f(k),f(l),half(k),half(l))
    d_mask = product(f('FMASK'),f('K_MASK'),polar('FMASK'),half('K_MASK'))
    d_wave = polar('FCALC') + d_mask
    bound = k1 * product(combined,f(k)*f(l),d_wave,d_scale) + polar('FMODEL')
    computed = combined * (f(k)*f(l)) * k1
    delta = abs(computed-amplitudes*np.exp(1j*np.deg2rad(phase)))
    total = observed.sum() * scale
    discrepancy = abs(abs(computed)-amplitudes)
    require(np.isfinite(bound).all() and np.all(delta <= bound)
            and bound.sum() <= 1.e-5*total and discrepancy.sum() <= 1.e-6*total,
            "Release exceeds the native MTZ rounding envelope.")
    return dict(method="complex MTZ half-bin bound",
                outside_point_tolerance=int(np.sum(discrepancy > 2.e-5*(scale+amplitudes))),
                max_fraction=float(np.max(delta/bound)),
                relative_amplitude_difference=float(discrepancy.sum()/total),
                printed_Rwork=float(abs(amplitudes/scale-observed).sum()/observed.sum()))


def support(work, factors, maps, cell, *, release_audit=None):
    """Cross-match signed work indices and values before using any calculated term."""
    return _aligned_work(measured(work, cell), measured(factors, cell), measured(maps, cell),
                         release_audit=release_audit)


def _aligned_work(m, z, t, *, release_audit=None, native_k1=None):
    """Reconcile observed and scaled arrays after each caller has checked its own crystal frame."""
    require(m.column_labels()==['H','K','L','F','SIGF'] and [c.type for c in m.columns][-2:]==['F','Q']
            and 60<=len(m.array)<=20000 and np.isfinite(m.array).all() and (m.array[:,3:] > 0).all(),
            "Provide only measured, positive, explicitly separated F,SIGF work data (60–20000 rows).")
    h = m.array[:,:3].astype(int)
    require(np.array_equal(h,m.array[:,:3]) and len({min(tuple(r),tuple(-r)) for r in h})==len(h)
            and not np.any(np.all(h==0,axis=1)), "Duplicate or invalid working HKL.")
    def ordered(t, key):
        real = np.isfinite(_column(t,key))
        signed = [tuple(row) for row in t.array[real,:3]]
        idx = dict(zip(signed,np.flatnonzero(real)))
        require(len(signed)==len(idx)==len(h) and set(idx)==set(map(tuple,h)),
                f"{key} signed work set changed.")
        return np.array([idx[tuple(r)] for r in h])
    ix = ordered(z,'FOBS')
    require(len(z.array)==len(ix) and np.all(_column(z,'R_FREE_FLAGS')==0),
            "Require work-only native factors with no test observations.")
    require(not any("free" in c.label.lower() or "flag" in c.label.lower() for c in t.columns),
            "Do not submit an ordinary flagged refinement as a work-only motion packet.")
    j = ordered(t,'F-obs')
    for k in ('F-obs-filtered','F-model','PHIF-model','2FOFCWT_no_fill','PH2FOFCWT_no_fill','FOFCWT','PHFOFCWT'):
        ordered(t,k)
    require(np.array_equal(t.array[j][:,[t.column_with_label(k).idx for k in ('F-obs','SIGF-obs')]],m.array[:,3:]),
            "Signed work amplitudes or uncertainties changed.")
    fo = m.array[:,3].astype(float)
    f = lambda k: _column(z,k)[ix]
    scale = np.median(f('FOBS')/fo)
    require(np.isfinite(scale) and scale>0 and np.allclose(f('FOBS'),fo*scale,rtol=1e-6)
            and np.allclose(f('SIGFOBS'),m.array[:,4]*scale,rtol=5.e-6)
            and all(np.allclose(f(a),_column(t,b)[j],rtol=3.e-6,atol=1.e-6)
                    for a,b in [('FOBS','F-obs-filtered'),('SIGFOBS','SIGF-obs-filtered'),('FMODEL','F-model')]),
            "Inconsistent filtered work values, factors or scale.")
    fc = lambda k: f(k)*np.exp(1j*np.deg2rad(f("PHI"+k)))
    model = fc('FCALC')+f('K_MASK')*fc('FMASK')
    mult = f('K_ISOTROPIC')*f('K_ANISOTROPIC')/scale
    require(np.isfinite(model).all() and np.isfinite(mult).all() and (mult>0).all(),
            "Native amplitude replay failed.")
    if native_k1 is not None:
        # Phenix exports f_model_scaled_with_k1 but the two individual K
        # arrays do not include this last scalar. Only a terminal read may
        # consume the explicitly recorded value, never a starting force.
        require(release_audit is not None and np.isfinite(native_k1) and native_k1 > 0,
                "Invalid recorded model scale.")
        mult *= native_k1
        release_audit.update(_check_printed_factors(
            f, _column(t,'F-model')[j], fo, model, _column(t,'PHIF-model')[j], scale, k1=native_k1))
    elif not np.allclose(mult*abs(model),f('FMODEL')/scale,atol=2.e-5,rtol=2.e-5):
        # Never use a rounding exception to supply a starting force or a guide.
        require(release_audit is not None, "Native amplitude replay failed.")
        release_audit.update(_check_printed_factors(
            f, _column(t,'F-model')[j], fo, model, _column(t,'PHIF-model')[j], scale))
    order = np.lexsort((h[:,2],h[:,1],h[:,0],-m.make_d_array()))
    return h,fo,model,mult,order,fc('FCALC')


def prepare_motion(model, maps, plan, report, phenix_root):
    from .config import load_config
    from .phenix_runtime import discover_phenix

    request = json.loads(plan.read_text(),object_pairs_hook=_unique_object)
    require(isinstance(request,dict) and set(request)-{'window'}=={'schema','input_sha256','work','factors','tracks','work_only'}
            and request['schema']=='nasolve.helix-motion/1' and request['work_only'] is True
            and request['input_sha256']==report['input_sha256'],
            "Supply a model-bound helix-motion/1 plan attesting physical work-only separation.")
    def bound(name):
        r = request[name]
        require(type(r) is dict and set(r)=={'file','sha256'} and isinstance(r['file'],str)
                and Path(r['file']).name==r['file'], "Use one sibling file and digest per input.")
        p = plan.parent/r['file']
        require(not p.is_symlink() and p.is_file() and file_sha256(p)==r['sha256'], "Stale "+name)
        return p
    work,factors = bound('work'),bound('factors')
    if report['observation'] is not None:
        inputs = report['observation']['context']['inputs']
        require([(r['role'],r['sha256']) for r in inputs]==[
                ('model',report['input_sha256']['model']),('observations',request['work']['sha256'])],
                "This checkpoint has different observations, phases or inherited restraints. Inspection only.")
    require(model.suffix.lower()=='.pdb',"Use the PDB from the native work-only run.")
    graph = track(model, request['tracks'])
    if 'window' in request:
        graph['window'] = guide_window(graph, request['window'])
    data = support(work, factors, maps, graph['cell'])
    installation = discover_phenix(load_config(), explicit=phenix_root)
    require('phenix.python' in installation.executables,"The comparison requires phenix.python.")
    from .refinement_helix_trial import compare
    def launch(out, verify):
        def check():
            verify()
            for key in ('work','factors'):
                bound(key)
        return compare(out,report,request,installation,graph,data,work,model,check)
    return launch
