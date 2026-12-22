# Recover a centre-strand phosphate bridge

A changed 5′ cut closes the old break and opens a new one. The drawn-register constructor transfers five atoms from an intact phosphate bridge and fixes all sugar C1′ positions. Either oxygen can then sit too far from its own carbon. `nasolve-register-recover` gives the local backbone room to settle while preserving the registered bases, sugars and crystal placement.

Run the command on a constructed, single-centre recut with unchanged duplex assignment, canonical DNA, a real unit cell and a 5′ hydroxyl on every chain. Supply the complete constructor folder, your installed Phenix dispatcher's path, and the two matching geometry declarations.

```bash
nasolve-register-recover recut/construction.json \
  --geometry-phil target-linear.phil --force-policy drawing-policy.json \
  --phenix-python /path/to/phenix.python --out centre-recovery
```

Generate both inputs directly from the constructor with `nasolve-register-refine restraints`. The [matched diffraction handoff](centre-recut-diffraction.md) gives the complete preparation and the optional four-cycle comparison.

The input PHIL selects atoms in the written seed’s linear residue numbering. The force policy carries the original drawing-site `atom_identities` and `compiled_requests` produced by the NASolve explicit nucleic-acid force compiler. Each request gives full named atom membership with its target and weight. Add `--omit-pair CHAIN:POS CHAIN:POS` for each drawing-site pair whose terms were intentionally omitted from the PHIL. The program lists how many terms each declaration removes and checks every retained term inside Phenix. Presently the receiver supports harmonic distances, angles and two-plane parallelities. The packet carries its own model, design, oligo order, site register and fingerprints. Keep that folder intact. [Constructor input formats](fixed-track-ledger.md#construct-from-standard-inputs)

For a [paused campaign](register-doctor.md#review-a-paused-campaign),
`--try-join` prepares these declarations for one explicit alternative.
Both centre and terminal path workers load NASolve from the calling
installation and use Phenix’s own compiled scientific libraries. Mixes of
incompatible Python extensions can stop a run before minimization.
Treat `UNTESTED` separately from a failed chemical trial.

## What moves and what gets measured

The changed edge defines the two bridged residues and their immediate linear neighbours, clipped at a chain end. Eligible atoms there are the phosphate group and sugar/backbone heavy atoms other than C1′. Every base, every C1′ and every atom outside that neighbourhood stays fixed. The local minimizer uses the full Phenix covalent and crystal nonbonded objective with the declared base forces. A 2.45 Å interresidue contact penalty, signed phosphate and sugar volume penalties, and a positional spring protect the local chemistry. Three directional finite differences check the objective gradient at the seed. One bounded L-BFGS-B stage uses 400 iterations. A second stage can use 650 if the first written model misses a physical check.

The receiver reads all covalent interresidue proxies from the live model. It requires the declared O3′–P bond, four link angles and three link torsions on every ordered edge. Extra image links or an unexpected covalent connection fail the physical graph check. Every written model is measured again at its serialized coordinates. A successful writer also has to survive a fresh Phenix interpretation from disk. The checks cover phosphate enclosure and oxygen order, the three signed sugar stereocentres, backbone continuity, heavy-atom contacts within the molecule and across the actual lattice, and native covalent bond and angle deviations. The acceptance limits are 2.2 Å for eligible interresidue contacts and 5σ for native bonds and angles. The closure result records both local O–C attachment lengths and the O3′–P distance.

### How NASolve reads base planes

Direct calls to the installed Cartesian plane calculation, including this
recovery step, can read atom indices and individual gradient vectors by
position. This avoids repeated traversal through the Python iterator in
the tested Phenix 2.2.1-6174 build. It requires both recorded CCTBX binary
digests and the exact native array types. Other installations retain the
original iteration path and the same Phenix compatibility checks.

Look in `worker.log` for `NASolve plane reads indexed` or
`NASolve plane reads original`. Direct Python callers see the same line
on standard error when a nonempty plane set first uses that path.
The default is `NASOLVE_PLANE_READS=auto`. For a conventional comparison
prefix the same command with `NASOLVE_PLANE_READS=original` and choose a
new output directory. A failed scientific check still stops that calculation.

NASolve reads the current restraints on every call. It evaluates both
plane orders, checks individual energies against the native sum and
adds gradients in the original order. It reuses no coordinates or forces.
Previously qualified round-local workers keep their archived source.
This does not change Phenix settings, iteration limits or model selection.

In two matched replays the installed code reproduced every energy,
incoming and outgoing gradient buffer, and written coordinate file.
One three-stage geometry calculation used 1,662 calls. A second model
used two preflight calls and 194 calls in two refinement cycles. The
signed working reflections and final residual were unchanged. Time saved
depends on how much of a job is spent reading these small arrays.

## Read the return

`recovery.json` uses schema `nasolve.register-recovery/1`. It binds the source coordinates, construction, constructed seed, two force inputs and any written coordinate file by SHA-256. Run directories are immutable. A new attempt requires a new destination.

| Status | Meaning |
| --- | --- |
| `WRITTEN_GEOMETRY_PASS` | The returned coordinates passed the written chemical and crystal checks, including a new native geometry interpretation. |
| `MEASURED_GEOMETRY_HOLD` | The native graph or a measured coordinate check failed. The stage and reason identify it. A written candidate, when available, accompanies the measurements. |
| `UNTESTED` | An input, supported model class, native installation, force match or complete return was unavailable. Interrupted attempts begin with this status. |

The record links to the native return, which in turn identifies the measured writer and its fresh geometry intake. `admission.json` lists the actual movable atoms, force counts, fixed-site counts and numerical gradient checks. `cycle-*.json` records the actual joins, largest deviations, contact counts and coordinate motion per written stage.

The command uses the geometry-only Phenix interface. Its output prepares a model for an independent diffraction comparison and Coot inspection. Assignment of the mounted oligos, density support for a cut and sticky-end pairing require their own evidence. A cyclic arm change, phosphorylated 5′ terminus, absent crystal placement or model needing global backbone motion falls outside this local repair.
