"""Work-only P1 diagnostics. Nothing here can register or select a checkpoint."""
from __future__ import annotations

import json
import os
from pathlib import Path
import time

import numpy as np

from ._helix_native import volume
from .campaign_process import run_owned_command, process_alive
from .model_assessment import file_sha256
from .topostitch_helix import atoms, require
from .topostitch_helix_motion import proposal

_CYCLE = """refinement {
 main {
  number_of_macro_cycles = 2
  max_number_of_iterations = 80
  target = "auto"
  scattering_table = n_gaussian
  nproc = 1
 }
 refine {
  strategy = *individual_sites
  sites.individual = all
 }
 target_weights {
  optimize_xyz_weight = False
  optimize_adp_weight = False
  wxc_scale = 1
 }
 output.write_final_geo_file = True
}
"""


def _record(path, doc):
    with path.open("x") as f:
        json.dump(doc, f, indent=2, allow_nan=False)


def _geometry(g):
    names, sugar, cage = [], [], []
    prev = {j:i for i,j in g["links"]}
    for site, (base, row) in g["table"].items():
        names.extend((site,a) for a in row)
        gly = "N9" if base in "AG" else "N1"
        sugar.extend([[row[n] for n in group] for group in
                      [(gly,"O4'","C2'","C1'"), ("C2'","C4'","O3'","C3'"), ("C5'","C3'","O4'","C4'")]])
        if "P" in row:
            p = row["P"]
            if p in prev:
                q = [prev[p],row["O5'"],row["OP1"],row["OP2"]]
                cage.extend([q]+[q[:j]+[p]+q[j+1:] for j in range(4)])
    pairs = [(i,j) for i,j,_,tip in g["contacts"] if not tip]
    return dict(names=names, sugar=sugar, cage=cage, xyz=g["xyz"].tolist(),
                external=g["links"]+pairs)


def _check(x, g, geom):
    i,j = np.array(g["links"]).T
    lengths = np.linalg.norm(x[i]-x[j],axis=1)
    require(np.isfinite(x).all() and lengths.min()>=1.25 and lengths.max()<=2.10,
            "Broken or compressed O3′–P linkage.")
    require(np.all(volume(x, np.array(geom["cage"]))>0) and
            np.all(volume(x, np.array(geom["sugar"])).reshape(-1,3)*[1,-1,1]>0),
            "Inverted sugar, wrong phosphate order or P outside cage.")
    return [float(lengths.min()),float(lengths.max())]


def _phil(g, geom):
    from restraints.phenix import PairResidue
    from .register_refinement_policy import _text
    roles = {s:PairResidue(*s.split(':'), {a:a for a in atoms}, b)
             for s,(b,atoms) in g["table"].items()}
    pairs = [(a,b) for t in g["tracks"] for a,b in list(zip(t['left'],t['right']))[t["tips"]:]]
    release = _text(pairs,g['stacks'],roles,set())
    inside = ["pdb_interpretation.sort_atoms = False",
              "pdb_interpretation.automatic_linking.link_ligands = False",
              "pdb_interpretation.automatic_linking.link_residues = False"]
    for i,j,_,tip in g["contacts"]:
        if tip:
            continue
        (s,a),(t,b) = geom["names"][i],geom["names"][j]
        target = {('N1','N3'):2.92 if g['table'][s][0] in 'GC' else 2.82,
                  ('N6','O4'):2.95, ('N4','O6'):2.91, ('N2','O2'):2.88}[tuple(sorted((a,b)))]
        inside.append('geometry_restraints.edits.bond {\n  action = add')
        for k,(r,n) in enumerate(((s,a),(t,b)),1):
            inside.append(f'  atom_selection_{k} = "chain {r[0]} and resid {r[2:]} and name {n}"')
        inside.extend(['  symmetry_operation = "x,y,z"', f'  distance_ideal = {target}',
                       '  sigma = 0.2','}'])
    return '\n'.join(inside)+'\n', release


def _writer(path, model, g, geom, x):
    # Keep only checked DNA records. Phenix may label internal H bonds as LINK.
    require(model.suffix.lower()==".pdb", "Use a native PDB for motion. Inspection also accepts CIF.")
    records = []
    links = {frozenset((geom["names"][a],geom["names"][b])) for a,b in geom["external"][len(g["links"]):]}
    k = 0
    for line in model.read_text().splitlines():
        if line.startswith("LINK"):
            ids = frozenset((line[r]+':'+str(int(line[r+1:r+5])),line[r-9:r-5].strip()) for r in (21,51))
            require(ids in links and not line[59:].strip(),"Unknown LINK. Review covalent intent first.")
        elif line.startswith("ATOM  "):
            records.append(line[:30]+''.join(f'{v:8.3f}' for v in x[k])+line[54:])
            k += 1
        elif line[:6].strip() in ("TER","CRYST1"):
            records.append(line)
        elif line[:6].strip() in ("HETATM","CONECT","SSBOND","MODEL"):
            raise ValueError("Cannot transfer explicit connectivity or extra models.")
    require(k == len(x), "Unexpected coordinate inventory.")
    path.write_text('\n'.join(records+['END','']))
    written = _reopen(path,g)
    require(np.max(abs(written-x))<.00051,"Rounding or identity change in connected writer.")
    return _check(written,g,geom)


def _reopen(path,g):
    cell, table, _, x, _, b = atoms(path)
    require(cell.is_similar(g["cell"],.0001,.02) and b==g['b'] and set(table)==set(g['table']),
            "Cell, site inventory or scattering treatment changed.")
    result = np.empty_like(g["xyz"])
    for site,(code,row) in g['table'].items():
        other, idx = table[site]
        require(code==other and set(row)==set(idx),"Register or chemistry changed.")
        for atom, i in row.items():
            result[i] = x[idx[atom]]
    return result


def _native(folder, installation, step, worker, digest):
    command = [str(installation.executables["phenix.python"]),str(worker),step]
    env = {k:v for k,v in os.environ.items()
           if not k.startswith(("PYTHON","PHENIX","LIBTBX","CONDA","DYLD"))}
    env.update({k:"1" for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS",
                                "OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","PYTHONNOUSERSITE")})
    owner = {}
    def save(doc):
        owner.update(doc)
        _record(folder/(step+"-owner.json"),doc)
    require(file_sha256(worker)==digest, "Worker changed.")
    start = time.monotonic()
    code = run_owned_command(command, log_path=folder/(step+".log"), cwd=folder, environment=env,
                             timeout_seconds=1200, on_process=save)
    receipt = dict(seconds=time.monotonic()-start, exit_code=code,
                   stopped=bool(owner) and process_alive(owner) is False)
    _record(folder/(step+"-terminal.json"),receipt)
    require(code==0 and receipt['stopped'],f"Inspect {folder.name}/{step}.log before further work.")
    return receipt


def compare(out, report, request, installation, graph, data, work, model, check):
    from .refinement_helix_read import read_role
    from .refinement_paired_motion import paired_display, comparison_views, write_report
    from .topostitch_helix_motion import turns
    from .cif_explicit_na_policy import _implementation
    worker = Path(__file__).with_name('_helix_native.py')
    digest = file_sha256(worker)
    g = graph
    geom = _geometry(g)
    if 'window' in g:
        geom['mobile'] = g['window']['atoms']
    _check(g["xyz"],g,geom)
    inside,release = _phil(g,geom)
    roles = ['unchanged','zero','moved']
    origin = dict(schema='nasolve.paired-comparison/1', plan=request, parent=report['observation'],
                  selection_applied=False, native=installation.version, worker=digest, arms=roles,
                  work_rows=len(data[0]), policy="P1 paired v1, two XYZ cycles, no external pair terms",
                  restraints=_implementation())
    if 'window' in g:
        origin.update(window=g['window'], release_scope='all sites')
    _record(out/'intent.json',origin)
    result, screens = {}, {}
    report["paired"] = paired_display(g)
    report["turns"] = turns(g,g['xyz'])
    try:
        check()
        _writer(out/'source.pdb',model,g,geom,g['xyz'])
        start = time.monotonic()
        target,guide = proposal(g,data)
        if 'window' in g:
            held = np.ones(len(target),bool)
            held[geom['mobile']] = False
            require(np.array_equal(target[held],g["xyz"][held]), "Guide moved an atom outside the window.")
        guide.update(parent_turns=turns(g,g['xyz']), proposed_turns=turns(g,target))
        _record(out/'guide.json',dict(guide,seconds=time.monotonic()-start))
        for role in roles:
            check()
            folder = out/role
            folder.mkdir()
            if role=="unchanged":
                x = g["xyz"]
            else:
                (folder/'source.pdb').write_bytes((out/'source.pdb').read_bytes())
                _record(folder/'geometry.json',geom)
                (folder/'inside.phil').write_text(inside)
                np.save(folder/'goal.npy', g["xyz"] if role=="zero" else target)
                _native(folder,installation,'geometry',worker,digest)
                x = np.load(folder/'connected.npy',allow_pickle=False)
                if 'window' in g:
                    require(np.array_equal(x[held],g["xyz"][held]), "Geometry moved an atom outside the window.")
            span = _writer(folder/'start.pdb',model,g,geom,x)
            (folder/'work.mtz').write_bytes(work.read_bytes())
            require(file_sha256(folder/'work.mtz')==request['work']['sha256'], "Work changed.")
            (folder/'cycle.phil').write_text(_CYCLE)
            (folder/'internal.phil').write_text(release)
            _record(folder/'ready.json',dict(joins=span, files={
                p.name:file_sha256(p) for p in folder.iterdir() if p.is_file()}))
        for role in roles:
            folder = out/role
            saved = json.loads((folder/'ready.json').read_text())
            require(all(file_sha256(folder/p)==sha for p,sha in saved['files'].items()),
                    "Release input changed.")
            check()
            clock = _native(folder,installation,'release',worker,digest)
            result[role] = read_role(folder,g,geom,clock,pending=screens)
            require(result[role]['rows']==len(data[0]) and
                    file_sha256(folder/'work.mtz')==request['work']['sha256'],
                    "Working comparison changed.")
            _record(folder/'review.json',result[role])
        check()
        comparison_views(report, screens)
        for role, screen in screens.items():
            write_report(out/role, screen)
        _record(out/'motion.json',dict(origin,status='INSPECT',results=result,guide=guide))
    except Exception as exc:
        _record(out/'hold.json',dict(status='HOLD',completed=list(result),reason=str(exc)))
        raise
