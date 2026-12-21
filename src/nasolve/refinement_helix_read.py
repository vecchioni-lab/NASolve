"""Re-open the actual ASU, named restraints, physical mates and work after release."""
from collections import Counter
from itertools import product

import gemmi
import numpy as np
from scipy.spatial import cKDTree

from .model_assessment import file_sha256
from .cif_phosphate_angles import visit_printed_angles
from .cif_printed_parallelity import parse_printed_parallelity
from .refinement_link_geometry import _model_labels, _printed_rows
from .refinement_paired_motion import paired_display, scan, write_report
from .topostitch_helix import require, support, _RING


def _shorts(g, names, x, covalent):
    tree = cKDTree(x)
    adj = [set() for _ in x]
    for i,j in covalent:
        adj[i].add(j)
        adj[j].add(i)
    rows = [(names[i],names[j],[0,0,0],float(np.linalg.norm(x[i]-x[j])))
            for i,j in sorted(tree.query_pairs(2.2)) if j not in adj[i] and not adj[i]&adj[j]]
    frac = np.array(g['cell'].frac.mat)
    radii = np.ptp(x@frac.T,axis=0)+2.2*np.linalg.norm(frac,axis=1)
    require(max(radii)<8, "Unbounded packing check. Verify cell images.")
    for k in product(*(range(-int(d),int(d)+1) for d in radii)):
        if k <= (0,0,0):
            continue
        other = cKDTree(x+np.array(g['cell'].orth.mat)@k)
        hits = tree.sparse_distance_matrix(other,2.2,output_type='coo_matrix')
        rows.extend((names[i],names[j],k,float(d)) for i,j,d in zip(hits.row,hits.col,hits.data))
    return rows


def metrics(g, x, names, covalent):
    chi, planes = {}, {}
    for s,(b,row) in g['table'].items():
        ring = x[[row[k] for k in _RING]]
        planes[s] = np.linalg.svd(ring-ring.mean(0))[2][-1]
        atoms = ["O4'","C1'"]+(['N9','C4'] if b in "AG" else ['N1','C2'])
        chi[s] = float(np.degrees(gemmi.calculate_dihedral(*[gemmi.Position(*x[row[k]]) for k in atoms])))
    contacts = []
    for i,j,delta,external in g["contacts"]:
        d = float(np.linalg.norm(x[i]-x[j]-delta))
        contacts.append(dict(left=names[i],right=names[j],external=external,add_to_right=delta,
                             distance=d,in_range=2.4<=d<=3.5))
    pairs = [(a,b) for t in g['tracks'] for a,b in zip(t['left'],t['right'])]
    def angles(rows):
        return [(a,b,float(np.degrees(np.arccos(min(1.,abs(planes[a]@planes[b])))))) for a,b in rows]
    return dict(chi=chi,pairs=angles(pairs),stacks=angles(g['stacks']),contacts=contacts,
                shorts=_shorts(g,names,x,covalent))


def _restraints(text, g, labels):
    internal = {frozenset((a,b)) for t in g["tracks"]
                for a,b in list(zip(t["left"],t["right"]))[t["tips"]:]}
    return _printed_planes(text, internal, g["stacks"], labels)


def _printed_planes(text, internal, stacks, labels):
    """Verify explicit interior sites against the native geometry, independent of hand."""
    angles = []
    def visit(atoms, images, origin, values):
        require(not any(images), "Unexpected symmetry angle.")
        if origin == "User supplied":
            require(frozenset(s for s,_,_ in atoms) in internal, "Unexpected pairing angle.")
        if abs(float(values[2]))>4*float(values[3]):
            angles.append(dict(origin=origin,atoms=atoms,values=values))
    counts = visit_printed_angles(text,labels,visit)
    require(counts.get("covalent geometry") and counts.get("User supplied"), "Missing angle section.")
    planes = []
    for section in parse_printed_parallelity(text)['sections']:
        require(section['origin']=='User supplied', "Unexpected plane section.")
        for row in section['restraints']:
            sites = []
            for plane in ('plane_1','plane_2'):
                points = {labels.get(label[5:-1],((None,),))[0][0] for label in row[plane]}
                require(len(points)==1 and None not in points, "Unidentified plane atom or site.")
                sites.extend(points)
            planes.append(frozenset(sites))
    require(Counter(planes)==Counter([*internal,*map(frozenset,stacks)]),
            "Final pair or stacking planes changed.")
    return dict(angle_counts=counts,angles_over_four_widths=angles,verified_parallelity=len(planes))


def read_role(folder, g, geom, clock, *, pending=None):
    from .refinement_helix_trial import _check, _reopen
    from .topostitch_helix_motion import turns
    pdb = folder/'refined_001.pdb'
    geo = folder/'refined_001_final.geo'
    maps = folder/'refined_001.mtz'
    factors = folder/'refined_001_f_model.mtz'
    x = _reopen(pdb,g)
    span = _check(x,g,geom)
    labels = _model_labels(pdb)[1]
    printed = _restraints(geo.read_text(),g,labels)
    sections, rows = _printed_rows(geo.read_text(),labels,
                                   intra_components=('DA','DC','DG','DT'))
    expected = Counter((frozenset(v),'covalent geometry' if n<len(g['links']) else 'User supplied')
                       for n,v in enumerate(geom['external']))
    external, covalent = Counter(), []
    for ((a,_,u),(b,_,v)),origin,_,image in rows:
        require(image is None,"Unexpected image bond.")
        i,j = g['table'][a][1][u],g['table'][b][1][v]
        if a!=b:
            external[frozenset((i,j)),origin] += 1
        if origin=='covalent geometry':
            covalent.append((i,j))
    require(external==expected,"Final printed inter-residue graph changed.")
    proof = {}
    h,fo,model,mult,_,_ = support(folder/'work.mtz',factors,maps,g['cell'],release_audit=proof)
    r = float(np.sum(abs(mult*abs(model)-fo))/fo.sum())
    result = metrics(g,x,geom["names"],covalent)
    warning = bool(proof or printed['angles_over_four_widths'] or result['shorts'] or
                   any(abs(v)<90 for v in result['chi'].values()) or
                   not all(p['in_range'] for p in result['contacts']))
    if folder.name=='unchanged':
        result['starting_geometry'] = metrics(g,g['xyz'],geom['names'],covalent)
    files = dict(model=file_sha256(pdb),maps=file_sha256(maps))
    screen = dict(schema="nasolve.helix-check/1", checkpoint=None, selection_applied=False,
                  input_sha256=files, maps="matched working rows", **scan(pdb,maps,for_report=True))
    screen['turns'] = turns(g,x)
    screen['paired'] = paired_display(g)
    if pending is None:
        write_report(folder,screen)
    else:
        pending[folder.name] = screen
    return dict(clock=clock,rows=len(h),Rwork=r,sections=sections,joins=span,review_warning=warning,
                files=dict(files,geo=file_sha256(geo),factors=file_sha256(factors)),
                turns=screen['turns'],negative=screen["red"],blue=screen["blue"],
                **({"factor_rounding":proof} if proof else {}), **printed,**result)
