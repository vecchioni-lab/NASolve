"""Private Phenix worker. No input PHIL or command supplied by the operator."""
from pathlib import Path
import json
import sys

# The Phenix runtime supplies its own phaser package. A direct script
# invocation must not shadow it with NASolve's phaser.py.
if __name__ == "__main__" and sys.path and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent:
    sys.path.pop(0)

import numpy as np


def volume(x, groups):
    a, b, c, d = x[groups].transpose(1, 0, 2)
    return np.einsum("ij,ij->i", a-d, np.cross(b-d, c-d))


def barrier(x, groups, ref, fraction, scale, gradient):
    delta = np.minimum(volume(x, groups)*np.sign(ref)-fraction*abs(ref), 0.)
    bad = delta < 0
    if bad.any():
        ids = groups[bad]
        a, b, c, d = x[ids].transpose(1, 0, 2)
        k = (2*scale*np.sign(ref[bad])*delta[bad])[:, None]
        u = k*np.cross(b-d, c-d)
        v = k*np.cross(c-d, a-d)
        w = k*np.cross(a-d, b-d)
        for j, t in enumerate((u, v, w, -u-v-w)):
            np.add.at(gradient, ids[:, j], t)
    return scale*(delta @ delta)


def geometry():
    from cctbx.array_family import flex
    from mmtbx.command_line import geometry_minimization as gm
    from scipy.optimize import minimize

    job = json.loads(Path('geometry.json').read_text())
    names = {tuple(k): i for i, k in enumerate(job['names'])}
    guide = np.load('goal.npy', allow_pickle=False)
    expected = {frozenset(p) for p in job['external']}

    class Complete(Exception):
        pass

    class Engine(gm.run):
        def minimization(self, prefix):
            atoms = self.model.get_hierarchy().atoms()
            geo = self.model.get_restraints_manager().geometry
            labels = [(a.fetch_labels().chain_id+':'+str(int(a.fetch_labels().resseq)), a.name.strip())
                      for a in atoms]
            order = np.array([names[k] for k in labels])
            rev = np.argsort(order)
            if not np.array_equal(order[rev], np.arange(len(names))):
                raise ValueError("Atom changes during interpretation")
            initial = np.array(atoms.extract_xyz())[rev]
            if not np.allclose(initial, job['xyz'], rtol=0, atol=1.e-6):
                raise ValueError("Coordinates changed during interpretation")
            terms = []
            for key, frac, weight in [('sugar', .65, 1600.), ('cage', .28, 150.)]:
                ids = np.array(job[key])
                terms.append((ids, volume(initial, ids), frac, weight))

            def live(x):
                return flex.vec3_double(x[order].tolist())

            def check(x):
                proxies = geo.pair_proxies(sites_cart=live(x)).bond_proxies
                external = []
                for p in proxies.simple:
                    i, j = p.i_seqs
                    if labels[i][0] != labels[j][0]:
                        external.append(frozenset((order[i], order[j])))
                if len(proxies.asu) or set(external) != expected or len(external) != len(expected):
                    raise ValueError("Unexpected or omitted inter-residue restraint")

            x = initial.copy()
            active = slice(None)
            if 'mobile' in job:
                active = np.asarray(job['mobile'])
                if (active.ndim != 1 or active.dtype.kind not in 'iu' or
                        not 0 < len(active) < len(x) or np.min(active)<0 or np.max(active)>=len(x)
                        or np.any(np.diff(active)<=0)):
                    raise ValueError("Invalid paired window atom list")
                held = np.ones(len(x),bool)
                held[active] = False
                # The native PDB reader and parent reader can differ in
                # the last binary digit. Retain the exact plan coordinates.
                parent = np.asarray(job['xyz'],dtype=float)
                if not np.array_equal(guide[held],parent[held]):
                    raise ValueError("Guide changed a protected atom")
                initial[held] = x[held] = parent[held]
            check(x)
            stages = []
            for n, cap in enumerate([250, 300, 350], 1):
                target = initial + (guide-initial)*(n/3)

                def fun(flat):
                    q = initial.copy()
                    q[active] = flat.reshape(-1, 3)
                    e = geo.energies_sites(sites_cart=live(q), compute_gradients=True, normalization=False)
                    value = float(e.target) + 6*np.sum((q-target)**2)
                    grad = np.array(e.gradients)[rev] + 12*(q-target)
                    for ids, ref, frac, weight in terms:
                        value += barrier(q, ids, ref, frac, weight, grad)
                    return value, grad[active].ravel()

                start = fun(x[active].ravel())[0]
                r = minimize(fun, x[active].ravel(), jac=True, method='L-BFGS-B',
                             options=dict(maxiter=cap, maxfun=cap*2+90, maxcor=15,
                                          maxls=30, ftol=1.e-10, gtol=.0003))
                x[active] = r.x.reshape(-1, 3)
                if not np.isfinite(x).all() or not (r.fun <= start) or (
                        not r.success and r.status != 1) or any(
                            np.min(volume(x, ids)/ref) <= 0 for ids, ref, _, _ in terms):
                    raise ValueError("Transfer failed or inverted sites")
                check(x)
                stages.append(dict(iterations=int(r.nit), stop=str(r.message), start=start, end=float(r.fun)))
            Path('stages.json').write_text(json.dumps(stages, allow_nan=False))
            np.save('connected.npy', x)
            raise Complete

    try:
        Engine(args=['source.pdb', 'inside.phil'], log=sys.stdout)
    except Complete:
        return
    raise RuntimeError("Geometry minimization hook did not run")


def release():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from nasolve.cif_refinement_runtime import run_compatible_refinement
    args = [
        'work.mtz', 'start.pdb', 'internal.phil', 'cycle.phil', 'xray_data.file_name=work.mtz',
        'xray_data.labels=F,SIGF', 'main.target="auto"', 'ordered_solvent=False',
        'simulated_annealing=False', 'output.prefix=refined', 'output.write_model_cif_file=True',
        'output.write_reflection_cif_file=True', 'output.export_final_f_model=True',
        'xray_data.force_anomalous_flag_to_be_equal_to=False', 'xray_data.r_free_flags.generate=False',
        'xray_data.r_free_flags.required=False', 'xray_data.r_free_flags.ignore_r_free_flags=True',
        'pdb_interpretation.sort_atoms=False', 'main.random_seed=1',
        'pdb_interpretation.automatic_linking.link_ligands=False',
        'pdb_interpretation.automatic_linking.link_residues=False', 'xray_data.outliers_rejection=False',
        'main.apply_overall_isotropic_scale_to_adp=False', 'refinement.target_weights.fix_wxc=1.0',
        'refinement.target_weights.wc=1.0', 'refinement.target_weights.shake_sites=False']
    run_compatible_refinement(args, evidence_directory=Path.cwd()/'calls')


if __name__ == '__main__':
    {'geometry': geometry, 'release': release}[sys.argv[1]]()
