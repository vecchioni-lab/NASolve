# Rerunnable example inputs

Use these inputs with the checked-out NASolve source, its installed Python
dependencies, the repository's `MR_frames` catalogue, and working Phenix/Coot
installations. Start with the installation instructions in the [main
README](../README.md) and run `./nasolve check` from the checkout root.

| Dataset | Repository directory | Configured pair | Workflow |
| --- | --- | --- | --- |
| DOHU | `examples/DOHU` | `D:OHU` → `1AP:OHU` | AutoMR → PostMR → AutoRefine |
| QiC | `examples/QiC_120325_0513` | `Q:iC` → `S6G:C38` | AutoMR → PostMR → conditional AutoSol → AutoRefine |

Each of these two directories contains `nasolve.txt`, `staraniso_alldata-unique.mtz`,
`Data_1_autoPROC_STARANISO_all.cif`, and `summary.html`. The user's uploaded
`examples/QiC` inputs are byte-for-byte identical to the four corresponding
files already stored in `examples/QiC_120325_0513`; use the dated repository
directory. Other existing examples include `QE_120325_0607`, `EG_091325-0302`,
and `FD_dummy` (the synthetic integration fixture).

## Trace a triangle from its drawing

[899-9N and 899-8N](899/README.md) use the same seven-strand drawing and separate flagged amplitude files. Run their drawing campaign in a fresh folder. It needs no solved model or frame catalogue.

## Run DOHU

Start with the [worked DOHU example](../docs/dohu-walkthrough.md).
Use `nasolve guide --route dohu` for the commands. Copy the four
published files and the catalogue into a new folder before starting
Phaser. Follow the same numbered run and named refinement through
PostMR, AutoRefine, the bond check and a local density comparison.
The [earlier inspection](../docs/history/validation-dohu.md) used
different restraints.

## Run QiC

```bash
./nasolve automr examples/QiC_120325_0513 --execute
./nasolve postmr
./nasolve autosol
./nasolve autorefine
./nasolve checkpoints list
```

QiC's iodine makes guarded MR-SAD phasing applicable. `AUTOSOL_READY` confirms
accepted phases; an AutoSol warning can withhold phase approval even when the
command exits successfully. Inspect that result before proceeding. This input
publication adds no new live AutoSol or anomalous-refinement validation.

An `AUTOREFINE_REVIEW` result does not become current automatically. Use the
checkpoint ID printed by AutoRefine with `./nasolve show --checkpoint ID` to
inspect it. Bare `show` follows the selected current checkpoint, which may
still be PostMR. `./nasolve refine-doctor --from ID` can audit a reported
refinement and compare bounded branches.

## Integrity and scope

[inputs.sha256](inputs.sha256) covers eight ordinary inputs and six 899 drawing-campaign inputs.
Verify their bytes from the repository root:

```bash
shasum -a 256 -c examples/inputs.sha256
```

These are inputs for fresh executions, not a package for resuming the user's
latest checkpoints. The new DOHU addition includes no generated models, maps,
logs, GUI state, environment directories, or run histories. Existing historical
run directories in other examples are unchanged.

Publication validation checks configuration parsing, dataset discovery,
standard-frame model and ligand resolution, and exact file hashes. It does not
run Phaser, Coot, or Phenix. No workflow algorithm or checkpoint schema changes
are required to use these inputs. For sharing a selected completed run, follow
the separate [collaboration artifact guidance](../docs/collaboration.md#what-to-commit).
