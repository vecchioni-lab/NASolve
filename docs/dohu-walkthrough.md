# DOHU from diffraction to a density check

Can a refinement improve both R values while making a sugar angle worse?
Follow one modified pair from the W search model to the final map. This
is a **known control**. The input kit and earlier results are public.
The search starts from the catalogue C:G pair, without a solved DOHU model.

![How to follow the same pair from the search model to the map](figures/dohu-checkpoint.svg)

The [four input files](../examples/DOHU) and [frame catalogue](../MR_frames/5W6W)
come with the source checkout. The installed guide lists the laboratory
commands. It never starts them.

## Prepare a fresh copy

Start at the root of a clean checkout containing this guide. Use the
[installation steps](../README.md#install) and the environment you
installed. On a POSIX system the `topology` extra supplies Gemmi and
NumPy for the page. `topology-fit` includes both. Check that the
installed program actually has the command. Earlier builds share the
same version number.

```sh
. .venv/bin/activate
nasolve guide --route dohu
nasolve show --help
shasum -a 256 -c examples/inputs.sha256
```

Look for `--density-html`. Stop on a failed checksum. If your system
uses GNU coreutils, `sha256sum -c examples/inputs.sha256` checks the
same file. Keep the catalogue and repository marker beside the dataset
so the run can resolve them after a move. Copy only these example inputs
into a **new** directory outside the checkout. Change the first line
for a different destination.

```sh
LAB="$HOME/NASolve-DOHU"
mkdir "$LAB" &&
  mkdir -p "$LAB/examples/DOHU" &&
  cp pyproject.toml "$LAB/" &&
  cp -R MR_frames "$LAB/" &&
  cp examples/DOHU/nasolve.txt examples/DOHU/staraniso_alldata-unique.mtz \
     examples/DOHU/Data_1_autoPROC_STARANISO_all.cif examples/DOHU/summary.html \
     "$LAB/examples/DOHU/" &&
  cd "$LAB"
```

Continue only after the copy succeeds. NASolve remembers discovered
tools and the active workspace. The following optional line keeps that
state in the example directory for this shell. With an isolated
configuration make the installations discoverable, for example with
`NASOLVE_PHENIX_ROOT` and `NASOLVE_COOT`.

```sh
export NASOLVE_CONFIG_FILE="$LAB/config.json"
nasolve check --offline
```

Check the printed Phenix tools including `phenix.python`, Coot and
NARestraints. The external-tool check can complete without Coot.
This run needs Coot at PostMR. The December check used Python 3.12.14,
Gemmi 0.7.5, NumPy 2.5.5, NARestraints 1.2.0, Phenix 2.2.1-6174 and
Coot 1.3.3. Budget a few minutes after installation. A different
machine, dictionary or Phenix build can change times and results.

## Place and prepare the pair

Look at `examples/DOHU/nasolve.txt`. It specifies standard mode,
frame W and `pair = D:OHU`. No drawing or manually fitted donor is
needed. Run one stage at a time.

```sh
nasolve automr examples/DOHU --frames-dir MR_frames --execute
```

Look for `MR_SUCCESS` and a printed run directory. In the worked
example Phaser used [C_G.pdb](../MR_frames/5W6W/C_G.pdb) with DC at A12
and DG at B4. TFZ was 14.30 and LLG was 318 in about 7 s. A prepared
run alone has no placement. If the search stops, read its report and
Phaser log before starting any other stage.

Use the **printed** directory throughout. This is the example value
for a fresh copy.

```sh
RUN=examples/DOHU/AutoMR/run_001
nasolve postmr "$RUN"
```

Check `POSTMR_READY`, `PostMR/report.json`, the ReadySet model and
the named restraints. In about 14 s, Coot and ReadySet produced
**1AP at A12** (2,6-diaminopurine) and **OHU at B4**
(5-hydroxydeoxyuridine). NARestraints supplied the pair restraints.
The 1AP dictionary and OHU ReadySet supplement have distinct roles.
The OHU ring substituent O5 is different from backbone O5′.
The D in `D:OHU` names a base. Chain D residue 1 separately carries a
5′ phosphate with OP3 under the W recipe. Both modified sites are
internal. Stop on the wrong register or chemistry. This example
skips AutoSol.

## Follow one refinement

```sh
nasolve autorefine "$RUN"
nasolve checkpoints list "$RUN"
```

Take the child ID from the list. In this example `refine-001` has parent
`postmr`. Five cycles took about 48 s. `AUTOREFINE_READY` reports a
numerical pass. A usable review child can also be inspected by ID.
For a failed or incomplete child, read its log before proceeding.

| Quantity | Phenix start after initial scaling | Final |
| --- | ---: | ---: |
| Rwork | 0.2416 | 0.1417 |
| Rfree | 0.2723 | 0.2068 |

The trend log also contains earlier values before this starting scale.
Phaser received every measured F/SIGF pair, **including the 76 Free
indices**. This limits any claim of independent validation. Refinement
used IMEAN/SIGIMEAN and the original `FreeR_flag` test value 0.
No test set was generated. Of 2,100 stored indices, 540 have no
measurements. Native processing excluded 20 of 1,484 measured work
rows. The final selection has 1,464 work and all 76 measured Free.
The combined refinement MTZ keeps the original flags. Its maps include
the 76. The Phenix reflection CIF export warned about unknown MTZ
labels. Use the checkpoint's own combined MTZ for this comparison.

```sh
ID=refine-001
nasolve cif-doctor assess --run "$RUN" --checkpoint "$ID" --refined-links --json
```

Run this check separately. Read the status even on a nonzero exit.
The worked example returned **REVIEW** (exit 2). The 1AP dictionary
has two `PLANE-01` questions about the compatibility of ideal targets
at C5 and N9. They do not measure the plane of the written ring.
CIF Doctor has no matched isolated preparation for comparison. The
terminal pre-refinement GEO still records the starting geometry.
The final table reports **OBSERVED** with 38 direct backbone bonds,
36 bond-like rows and eight supplied distances. This gives no declared image-link match.
If you request `refine-002` in this one-round run the reader refuses
the unknown checkpoint. List the checkpoints again and use the
existing ID. No new round is needed to look.

## Compare the same sites

Begin with the [bond and angle check](cif-doctor.md#checking-bonds-and-angles-in-the-refined-model).
Repeat `--site` for each residue. The short output ranks discrepancies
by their distance from the target in restraint widths. Add `--json`
for every row and the coverage at each site.

```sh
nasolve cif-doctor residue-geometry "$RUN" --checkpoint "$ID" --site A:12 --site B:4
```

Write a fresh private file **outside the numbered run** in an existing
directory. A local page contains coordinates and density. Open it in
a WebGL-capable browser. It works offline.

```sh
nasolve show "$RUN" --checkpoint "$ID" --site A:12 B:4 --density-html pair.html
```

1. Rotate the pair. Switch from the child to its parent and back.
   Both use the **same child map and camera**. Select an atom to follow
   its movement. Turn on positive difference density as well as negative.
2. On the child, choose **Lowest atom Δρ**. It finds the smallest
   interpolated signed value at a displayed atom even when no red
   contour reaches it. In this view it was 1AP A12 N3, about −1.68σ,
   above the default −3.5σ contour. It does not seek a nearby peak.
   The parent has no samples of its own.
3. Choose **Measure → Final GEO**. In this run the largest departure
   in the pair is OHU B4 C4′–C3′–O3′. Pick it and press **Centre picks**.
   Switch models. The gold 2 stays at C3′ while the angle narrows.
   The rounded PDB coordinates give **107.56° → 84.49°**. Phenix
   printed **84.54°** in the final geometry table. The −8.46σ
   reading compares 84.49° with the 109.86° target using the printed
   3° width. The displayed target belongs to the child.
4. Press **Clear**, choose **Distance** and click 1AP A12 N6 and
   OHU B4 O4 or select their labels. The coordinates give
   **2.536 Å → 3.286 Å**. Pick across residues freely. Check
   such restraints separately in the inter-residue table.
   **Link to picks** records the ordered atom labels in a link to
   this page. Keep it private with the file.

These are the **printed geometry tables** for the same run. A lower
Rfree coexists with a strained sugar and a model-wide clashscore of 38.2.

| Same written sites | Before | After | Restraint |
| --- | ---: | ---: | ---: |
| OHU C4′–C3′–O3′ | 107.56° | 84.54° | 109.86 ± 3.00° |
| OHU C1′–N1–C6 | 116.46° | 136.14° | 120.19 ± 3.00° |
| 1AP N2 ··· OHU O2 | 3.314 Å | 3.573 Å | 2.80 ± 0.20 Å |
| 1AP N1 ··· OHU N3 | 2.926 Å | 3.423 Å | 2.80 ± 0.20 Å |
| 1AP N6 ··· OHU O4 | 2.536 Å | 3.285 Å | 2.80 ± 0.20 Å |

The geometry tables give the three model distances. NARestraints
supplied their targets. The page shows 42 atoms and 45 internal
covalent sticks from the child's final GEO on both models. The three
contact lines and four links to adjacent nucleotides are absent from
that stick drawing. To include the flanks, request `--site A:11 A:12 A:13 B:3 B:4 B:5`
in the `show` command and choose a fresh HTML name. The ruler uses
direct 3D distances. It never assigns a symmetry mate. Compare `terminal_geometry_pre_refine.geo` and
`refined_001_final.geo` under `AutoRefine/round_001`. Follow the
actual output paths for other children. Changes between the two
stages do not identify a cause.

For neighbours and symmetry, open the same child in graphical Coot.

```sh
nasolve show "$RUN" --checkpoint "$ID"
```

Check A11 O3′–A12 P–OP2 and both strands beside the pair.
With B1 P fixed, the image `−x+y,−x,z` of B7 O3′ is 2.883 Å away.
With C8 P fixed, the image `−y,x−y,z` of D7 O3′ is 3.042 Å away.
Both are **nonbonded** in the final GEO. Confirm physical intent
from the construct before considering a repair. The earlier
[September inspection](history/validation-dohu.md) used different
1AP restraints and predates the present terminal rule.

## What the page checks

The page requires checked run-relative references for the two
single-model PDBs, the child's own coefficient MTZ and its final GEO.
Use matching site and atom names in one asymmetric unit. Cells and
operators are checked. A shared origin is assumed. No superposition,
wrapping, symmetry mate, refinement or change of checkpoint occurs.
A mismatched identity, stale file or missing unfilled map stops the
export. If a region is too large, select fewer neighbouring residues.

Phenix reads the paired unfilled `2FOFCWT_no_fill / PH2FOFCWT_no_fill`
and signed `FOFCWT / PHFOFCWT` coefficients in one MTZ dataset on identical signed
indices, 1,540 in this example. It samples each map at four grid
points per resolution interval and scales by the whole-cell standard
deviation. Atom values use trilinear interpolation on that grid.
Contours use a 0.5 Å local grid. The filled map has 564 extra rows
and is excluded. See the [implementation and checks](architecture.md#density-from-a-refinement-checkpoint).
