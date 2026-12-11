# Review a prepared DNA model in Phenix

Use this workflow when you already have a repaired DNA placement and measured
diffraction data. It keeps a portable review copy of the coordinates, original
reflection assignments and declared restraints. A zero-cycle Phenix preflight
checks the native backbone graph and records the complete active force inventory.
Ordinary AutoMR, PostMR and AutoRefine use their existing checkpoint entry points.

## Supply the inputs

From a NASolve checkout, install the topology extra with `python3 -m pip install '.[topology]'`.
Phenix is needed for `preflight`. The installed command's other stages work offline.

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
and active image additions. This is a zero-cycle model interpretation. Refinement,
map calculation and checkpoint selection belong to subsequent workflows.

To move the review, move the whole directory and repeat `inspect` with the new
path. `inspect` rechecks the local bytes, reflection and strand evidence, and any
requested native attempt. It runs offline and leaves the bundle untouched.

An input refusal exits with status 2 and reports the issue before publishing a
review root. A native refusal retains the attempt, diagnostic and launcher log.
An interrupted attempt leaves its files available for investigation. After a
correctable preflight failure, use a fresh `--attempt 2` on the same source.
Corrected coordinates, data or restraints belong to a fresh `prepare` directory.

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
