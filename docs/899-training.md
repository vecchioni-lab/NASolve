# Taking 899-9N past molecular replacement

A placement can locate three duplexes without locating the six strand changes
between them. With a misplaced strand change, an oxygen and a phosphate can be
close because both were moved together, leaving a broken attachment one atom
away. The exercise tests a register through repair and a real five-cycle
diffraction fit. It never adds a model to the ordinary checkpoint registry.

## Choose a question

Run from the source checkout with the `topology-fit` extra, Coot and Phenix.
For an installed wheel elsewhere, give `--inputs /path/to/examples/899/inputs`
on the **first** command. Copy `drawing.json` and `9N.mtz` together.
`nasolve check --offline` checks discovery. Use a complete installation
directory for `--phenix-root`. The working example uses Phenix 2.2.1-6174,
Coot 1.3.3 and NARestraints 1.2.0.

* To reproduce the known register, run `nasolve solve 899 --through fit`.
  Stop earlier with `--through place`, `--through build` or `--through repair`.
  Ask for the next stage with the same `--out` and no input options.
* To ask which registers the software would try on its own, run
  `nasolve solve 899 --auto`. This uses a fresh placement or reopens the
  same verified placement. It never injects the taught register. Each
  selected path gets its own rebuild, geometry and five-cycle fit.
* To review without running any calculation, run `nasolve solve 899 --check`.
  The default study directory is `899-solve`. Set `--out PATH` for a different
  one. Move the complete directory together. Keep notes and pictures outside
  the numbered outputs. Only Finder’s `.DS_Store` files are ignored.
  Automatic trials do not resume inside a partially completed panel. An incomplete or altered stage is held for review.
  Leave that directory untouched and use a new one for a fresh experiment.

Both routes use choices learned on this particular crystal. They start at G1
(the first drawing base of the centre strand, with the nick before it),
assume seven 5′ hydroxyls, bend each of three freshly built duplexes by −35°
and use the first complete P 6₅ placement. One Phaser process searches each
duplex once with ordinary purges enabled and translational NCS disabled. There is
no deposited structure, imported solution, predicted model or private donor.
The [original exercise](../examples/899/README.md) supplies the drawing
and flagged MTZ. It omits nine axial absences in making the P 6₅ selection.
The training history includes prior exposure to this crystal’s test data. All 136 test
observations are physically removed before placement. **There is no test-set
estimate in this exercise**, even if a native log repeats the working residual
in a second column.

## How to read the result

1. Inspect `place/PHASER.1.pdb` and the reported LLG and TFZ. The three
   duplexes are search fragments. They do not yet encode the final strands.
2. The taught trial maps drawing B, D and F to reversed host F, B and D at
   steps 6, 5 and 7. It requires a unique assignment including the crystal
   images. The automatic trial uses all direct-return assignments of this
   placement in the oxygen search window. It aligns independent straight
   Coot guides to the through-rail P markers, projects the opposing sugars
   and ranks by the RMS of six projected C1′ spans. It tries up to three
   distinct directed paths. An unresolved tie within 0.005 Å across the limit
   stops the comparison. Read `auto/assignments.json` and `auto/plan.json`.
   Search rank, path rank and agreement with measurements are different
   quantities.
3. The files under `build` are unregularized. Do not refine them directly.
   [Geometry repair](training-geometry.md) checks the two sugar attachments
   as well as each joining phosphate. Review
   `repair/chemistry/receipt.json` for close contacts and iteration limits.
4. Inspect `fit/cycles/refined_001.pdb`, the corresponding MTZ and
   `fit/complete.json`. The automatic branch has the same files below
   `auto/rank-1`, `auto/rank-2` and `auto/rank-3` where available.
   Review phosphate orientation, extreme B factors, contacts, stacking,
   end partners across the crystal and the placement of the nick.
   A lower Rwork alone cannot validate a register or a deposition.

## Measurement and replay

The native preflight and writer require the same 119 directed links and
57 interior pairs. Their 148 distances, 250 angles and 170 plane terms
include the 113 within-rod stacks. No sticky ends are forced. The fitted
model starts at B = 36.93 Å² and uses grouped displacement parameters per
residue without TLS, reciprocal and local real-space site refinement, five
cycles of up to 200 iterations and one processor. The fixed XYZ and ADP
multipliers are 0.1 and 1.0. Weight optimization is off. The native factor check compares all 2,228 signed working
observations. It requires the original F and σ(F) in the primary output
and allows a single common positive scale on both in the internal arrays.
The model check uses Phenix's reported final k1 and the exported isotropic,
anisotropic, atomic and mask terms. It checks the complex sum within MTZ
rounding and computes Rwork from the printed amplitudes without re-fitting.

The new `nasolve.899-training/1` receipts record elapsed time and relative
file digests, plus the preceding receipt or trial plan. A saved training
study and an ordinary campaign are separate. The ordinary full-auto preset
expects a prepared starting model and processing reports. See the
[899 exercise](../examples/899/README.md) for the longer manual inspection
route and its different G2 control.

## What happened on the test installation

On Phenix 2.2.1-6174 each path kept all 119 links, the expected phosphate
order and the checked sugar handedness. All four used exactly the same 2,228
working amplitudes. The automatic order was fixed before rebuilding. Of 45
assignments the taught path ranked 14th by the sugar-span measure.

| Path in trial order | Rwork | Bonds / angles over four widths | Nonadjacent contacts under 2.2 Å | Closest contact |
|---|---:|---:|---:|---|
| Taught | 0.2584 | 0 / 1 | 16 | F8 O4 … G22 N6, 1.20 Å |
| Automatic 1 | 0.2784 | 0 / 4 | 5 | D21 O4 … E3 N6, 1.74 Å |
| Automatic 2 | 0.2799 | 0 / 2 | 5 | D11 N6 … G2 O4, 1.79 Å |
| Automatic 3 | 0.2843 | 0 / 2 | 5 | A8 N2 … B8 O2, 1.79 Å |

**Keep all four under review.** These distances count heavy atoms on
nonadjacent residues in the written molecule. The separate crystal-image
count is directional. Inspect F8 and G22 first on the taught path. The
atoms overlap badly even though the agreement with the measurements looks
encouraging. The geometry stages reached their iteration limits. A pass
on covalent geometry alone cannot establish a correct base arrangement.

A matched four-cycle control used TLS, a 0.5 XYZ multiplier and up to 25
iterations per cycle. It gave Rwork 0.2873, 0.2969, 0.3028 and 0.2984 in
the same order. The five-cycle policy improved working agreement and reduced
covalent warnings on every path, but the taught model went from 11 to 16
short contacts. Several settings changed together. These figures are
reference observations, not acceptance thresholds. Even changing the order
of the same base-pair restraints can move the final coordinates.

Earlier, lower working residuals on this crystal followed a different
sequence of fragment refinement, register choices and repair using mean
intensities. The comparison here starts from the written placement and uses
the shipped amplitudes throughout. It does not reproduce that entire route.
