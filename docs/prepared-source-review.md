# Review a prepared DNA model in Phenix

Use this workflow when you already have a repaired DNA placement and measured
diffraction data. It keeps a portable review copy of the coordinates, original
reflection assignments and declared restraints. A zero-cycle Phenix preflight
checks the native backbone graph and records the complete active force inventory.
After inspecting an admitted preflight, you can run one bounded coordinate
refinement and retain the verified written result for REVIEW. Ordinary AutoMR,
PostMR and AutoRefine use their existing checkpoint entry points.

## Supply the inputs

From a NASolve checkout, install the topology extra with `python3 -m pip install '.[topology]'`.
Phenix is needed for `preflight` and `refine`. Preparation and inspection work offline.

| Input | What to supply |
| --- | --- |
| `model.pdb` | An already placed single asymmetric unit of complete canonical DNA. Use distinct chain IDs, consecutive residue numbers starting at 1, and a real 5′ hydroxyl on every strand. The PDB crystal frame must match the refinement MTZ. |
| `observations.mtz`, `original.mtz` | Merged measured amplitudes, sigmas and original integer Free-R flags. Use the same file for both options when the original table already has the refinement setting. A second table must keep the same cell and reciprocal rotations. It may omit only measured systematic absences of its declared screw group. |
| `reviewed.phil` | The Phenix restraints you intend to use for this source, such as the ordered files from `postmr RUN` in `PostMR/Restraints`. Repeat `--restraint` in the intended order. Expand PHIL includes before supplying the files. Supply the reviewed whole-model background terms and the pair declarations for the additional image interactions. |
| `pairs.json` | The explicit residue sites and fractional symmetry operators for the supplemental canonical pair terms. Determine the partner image and site labels from the physical model before this step. |

Create `pairs.json` in a text editor or shell. Match the chain and residue
numbers to your actual model. The example declares one G:C pair across a
P6₅ mate. Add one row for each intended pair. Use `x,y,z` for an identity image.

```bash
cat > pairs.json <<'JSON'
[
  {"id": "end-GC", "source": ["A", 1], "target": ["B", 12], "image": "y,-x+y,z+1/6"}
]
JSON
```

Each pair compiles through the installed canonical NARestraints recipe. Review
the background PHIL and the supplemental pairs together so each intended
interaction occurs once. The preflight reports the active terms for that declared
policy.
For a previously saved image-pair recipe, pass `--pair-recipe recipe.json`
and `--pair-model recipe-source.pdb` in place of `--pair-spec pairs.json`.
The command checks the recipe against that exact source model and rebinds it
to the prepared coordinates with the same ordered atom identities.

## Freeze, inspect and preflight

Choose a fresh output directory. Set `--test-value` to the original Free-R
test flag. `F`, `SIGF` and `FreeR_flag` are the default column labels. Override
them with `--amplitude`, `--sigma` and `--free-label` when your MTZ uses other labels.

```bash
nasolve-prepared-review prepare prep-001 --model model.pdb \
  --original-observations original.mtz --observations observations.mtz \
  --test-value 0 --restraint reviewed.phil --pair-spec pairs.json \
  --source-label 'Manually repaired and reviewed DNA placement'
nasolve-prepared-review inspect prep-001
nasolve-prepared-review preflight prep-001 --phenix-root /path/to/phenix
nasolve-prepared-review inspect prep-001 --attempt 1
```

`prepare` reports `PREPARED_REVIEW`. The schema-1 `prepared-source.json`
names the frozen inputs, measured work and test counts, omitted absences,
strand ends, backbone links and pair recipe. The original supplied coordinates
are in `inputs/model.pdb` for local inspection. Optional repeated `--source-record`
files are stored as historical provenance bytes. Operational references belong
to this bundle's own inputs and new preflight.

`preflight` uses the compact counted worker with the supplied ordered restraint
files and original flags. It reads the native forces while holding XYZ, B and Q.
`PREFLIGHT_ADMITTED_REVIEW` records the matched O3′–P graph, native term inventory
and active image additions after zero cycles of model interpretation.
Choose this admitted preflight explicitly when requesting a refinement.

To move the review, move the whole directory and repeat `inspect` with the new
path. `inspect` rechecks the local bytes, reflection and strand evidence, and any
requested native attempt. It runs offline and leaves the bundle untouched.

An input refusal exits with status 2 and reports the issue before publishing a
review root. A native refusal retains the attempt, diagnostic and launcher log.
An interrupted attempt leaves its files available for investigation. After a
correctable preflight failure, use a fresh `--attempt 2` on the same source.
Corrected coordinates, data or restraints belong to a fresh `prepare` directory.

## Run and reopen a coordinate refinement

After checking the declared restraints and the force inventory, select the
admitted preflight by number. Use a fresh refinement attempt number.
`--attempt` numbers independent refinements of the coordinates frozen by
`prepare`. To start from a written child, use it as `--model` in a new
`prepare` directory with the original observations and reviewed restraints
for that model. Retain the previous refinement receipt with `--source-record`
and run a fresh preflight.

```bash
nasolve-prepared-review refine prep-001 --preflight 1 --attempt 1 \
  --phenix-root /path/to/phenix --timeout 780
nasolve-prepared-review inspect prep-001 --refinement 1
```

A new native admission in `refinement_001/` must match the selected native
terms, compiled image terms, providers and counted scope. The admitted attempt
runs one all-atom XYZ macrocycle with a 100-iteration ceiling, fixed unit
weights and fixed B and occupancies. It uses one process and the existing
counted v15 restraints. It sets `main.bulk_solvent_and_scale=False`, so the
separate bulk-solvent and anisotropic scale optimization is disabled. The
reported residuals follow Phenix's internal scalar treatment. Both native
stages share the `--timeout` budget in seconds. The process owner stops its
group on timeout and verifies cleanup.

`REFINEMENT_WRITTEN_REVIEW` binds the Phenix PDB to the native writer evidence.
The command checks the ordered atom identities, fixed B/Q, crystal frame and
strand/backbone inventory. It verifies the measured HKL, F/SIGF and original
integer Free R flags in both the unfiltered and filtered columns of the native
output MTZ. The MTZ can also contain calculated rows and maps. Those maps use
the native refinement's retained test observations and serve as descriptive
inspection products. The JSON report points to the PDB and native MTZ
relative to the numbered attempt. The written result remains a REVIEW alternative.

For isotropic atoms the printed B must match exactly. For anisotropic
atoms all six `ANISOU` integers must match. Phenix can print a different
last digit of B after reading that rounded tensor. NASolve checks the
incoming B against 8π² times the mean of its three diagonal elements,
allowing half a printed B step plus the rounding of U. A changed output
B must agree with that same tensor to half a B step (0.005 Å²).
Occupancies always have to match. A disagreement leaves the attempt for
review. Earlier refusals remain in place.

A stopped refusal writes `REFINEMENT_REFUSED` with the failed stage, preserved
diagnostics and an empty child field. `inspect --refinement` reports that refusal
offline. Inspect the process and logs after an incomplete or unverified stop
before considering a fresh numbered attempt. The original source and selected
preflight remain intact. Move the entire folder to inspect either result
offline or to start a new attempt with a fresh local admission.

## Inspect the written pairs

Use this after `REFINEMENT_WRITTEN_REVIEW`. Choose the refinement number
from the saved result. The preflight number identifies a different record.
These commands require only the installed reader and the complete review
directory. They work after a move and run no refinement.

```bash
nasolve-prepared-review inspect prep-001 --refinement 1 --pair-geometry
nasolve-prepared-review inspect prep-001 --refinement 1 --pair-geometry json
```

Read each line from the first site to the named image of the second.
The 899 control has **two sticky pairs at one interface**. A1 faces F2
and A2 faces F1. Both use `y,-x+y,z+1/6` on F. Four additional pairs
describe the flanks. The 15 distance terms across all six pairs deviate
from their targets by 0.164 Å RMS. That number measures restraint error.
Use the coordinates for the distance between two specific atoms.

The table gives the unweighted root mean square deviation from each
pair’s distance and angle targets, with the number of contributing terms
in parentheses. A dash means the family is unmeasured. The JSON form
adds `final_pairs` to the ordinary inspection result. It includes the
per-pair and combined values, planarity, parallelity, coverage counts
and model hashes. Omitting the option preserves the existing JSON.

The reader verifies the saved final state against the completed Phenix
writer and the current prepared model, then joins each pair ID to its
declared sites and image. A missing or changed capture cannot be replaced
by a nearby GEO. For a refused child, omit the option to read the
recorded reason. Covalent geometry remains `UNASSESSED` in this view.
This result leaves the model under review. It provides no evidence for
undeclared interfaces, density support or approval of the whole model.

## Evidence and limits

The installed command received the corrected 899 study return with its original
measured P6 table and P6₅ refinement interpretation. It retained 1,881 working
and 88 original test observations and recorded ten measured systematic-absence
omissions, including one original test observation. One Phenix 2.2.1-6174
zero-cycle preflight verified 119 backbone joins and recorded 7,951 native terms
and 51 active image additions. The bundle reopened after relocation. The native
force readback and command transcripts are in the local scientific evidence archive. The command covers complete canonical 5′-hydroxyl DNA in one
written native geometry frame. Modified residues, terminal phosphates, fragmented
ASUs, and a change of reciprocal rotation setting require other qualified workflows.
