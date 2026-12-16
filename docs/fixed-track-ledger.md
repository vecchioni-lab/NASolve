# Put a reviewed triangle drawing on an assembled model

## Construct from standard inputs

Given an assembled seven-strand canonical DNA model with seven 5′ hydroxyls,
`nasolve-register-construct` builds one declared cyclic assignment. Supply
the physical target oligos as chain-labelled FASTA or `CHAIN = SEQUENCE`
and install the NASolve topology extra. The NAPrep pair register supplies
the drawn pairings. Give the directed duplex axes in cyclic order.

```bash
nasolve-register-construct placed.cif pair-register.json ordered.txt \
  --axes B D F --rod-shift 0 --out ordered-recut
```

The command also reads the two standard NASolve layouts. A reviewed
`nasolve.duplex-layout/2` carries its original `drawing.json` and its
fingerprinted `target.txt` in the same folder. A physical
`nasolve.duplex-layout/1` numbers each strand from the 5′ end of the exact
sequence file named by its fingerprint. Declare the centre strand for
this format. If the proposed order differs, supply that original file
with `--layout-order`.

```bash
nasolve-register-construct placed.pdb layout.json new-order.fa \
  --layout-order layout-order.fa --centre G --rod-shift 1 --out cyclic-recut
```

**Choosing a cut.** The program reads each observed strand in 5′→3′
coordinate-file order, preserving author IDs, numbering and insertion
codes. It finds the one-to-one assignments compatible with all seven
sequences, allowing a cyclic change of start only on the declared centre.
Outer sequences retain their direction. If sequences occur several
times, specify known copies with `--chain DRAWING=AUTHOR`. The message
lists the compatible author chains. Repeating centre sequences can match
multiple 5′ positions. Select the intended representative with
`--source-strand-start G=POSITION` and `--strand-start G=POSITION`.
The packet records the other sequence-compatible positions. The original
drawing's reviewed issue codes use the existing `--accept-issue CODE`
convention. `--model-number N` selects a model in a coordinate ensemble.

**Following the atoms.** Directly paired positions and their tethered
overhangs define the two tracks of each duplex. The constructor first
replays zero shift in the observed model order. It checks the base and
5′ inventory at every site, the source directed joins and its centre
seam. It then calls the [same seed writer](fixed-track-register.md#construct-the-coordinate-seed)
that accepts a hand-reviewed ledger. Shift zero keeps the arms in their
source assignment. Shifts one and two move the target assignment onto
the corresponding cyclic tracks. The original C1′ coordinates, the
target order and the written phosphate transfers are checked. Each new
bridge still needs inspection of its carbon–oxygen attachments and local
geometry. Raw disconnected MR fragments need an upstream assembly and
physical track assignment. Signs in difference density and refinement
statistics are independent evidence for choosing among constructed seeds.

**Reopening the result.** `construction.json` lists the source and target
centre starts, author-chain correspondence and relative paths and SHA-256
fingerprints. `model-order.fa` records the residues observed in the
coordinate model. The independently supplied oligo order lives under
`inputs/target/`. `ledger.json` and `identity-preview.json` expose the
registered sites and source geometry. `seed/seed.json` records the
source atoms and measured new joins alongside the written model.
Keep the entire output folder together when moving a case. For an ordered
single-centre recut on unchanged duplex tracks, [accommodate the new bridge
and measure the returned model](centre-recut-recovery.md).

The 899 asymmetric control reproduced the prior 126-site ledger and both
the unshifted centre recut and a 72-base cyclic reassignment byte for
byte. The separate 3T18 SI-constructed model reproduced 186 sites and
179 joins from its physical NASolve layout. The repeated outer sequences
and three compatible centre starts required their registered assignments.
These are construction checks on specified inputs. Selecting an
experimental register requires independent evidence.

## Rotate a saved assignment

With a saved `construction.json` or a Register Doctor folder containing
its own construction, try an alternative without retyping the drawing,
physical order or reviewed issues. From the parent directory use

```bash
nasolve-register-construct --current strand-review --rotate 120
nasolve-register-construct --current strand-review --rotate 240
```

From inside `strand-review` omit that folder name. The new siblings are
`strand-review-120` and `strand-review-240`. Supply `--out NEW_FOLDER`
outside the case for a different destination. Existing output is preserved.

* **What turns?** In the saved three-axis order, 120° and 240° mean shifts
  1 and 2. For B, D, F the target rods take D, F, B at 120° or
  F, B, D at 240°. Zero means shift 0. Each starts from the original placed model,
  even when the open folder already contains a different assignment.
  The constructor rethreads the bases on fixed C1′ sites, rebuilding changed
  joins for the saved target cut. It leaves the crystal pose in place.
* **What is current?** Only the named folder or, by default, the working
  directory. The reader verifies the recorded files, reproduces the saved
  construction, then calls the same constructor with the requested shift.
  Centre numbers follow the original drawing or the physical reference
  order for a version 1 layout.
  It never takes the newest file or the active AutoMR workspace.
* **What still needs a choice?** For a different order, cut or chain map,
  use the [full inputs](#construct-from-standard-inputs). A separate
  protected-site comparison needs its own checked seed command from
  `nasolve guide --route register`. This shortcut neither reads that
  comparison nor selects a preferred alternative.

Inspect the written seed, both sugar attachments, crossover identities,
clashes and map evidence. A 120° or 240° reassignment can change many
bases. The [single centre repair](centre-recut-recovery.md) accepts only
the zero-shift single-cut case. No refinement starts here.

## Build the ledger alone

Use the physical strand order and the original drawing to assign every nucleotide to a duplex, face and slot. Supply the seven author chains explicitly. This is the step between a reviewed NAPrep layout and a fixed-track recut preview.

```bash
nasolve-register-ledger assembled.cif reviewed/layout.json \
  --chain A=P --chain B=Q --chain C=R --chain D=S \
  --chain E=T --chain F=U --chain G=V --output registered
```

Use the author chain IDs in the coordinate file. The example has drawing strands A through G and author chains P through V. For a structure containing several coordinate models, add `--model-number N` here and use the same number for subsequent previews.

The layout folder must contain the `layout.json`, original `drawing.json` and physical `target.txt` written by `nasolve premr layout`. The importer verifies their fingerprints and replays the layout from the original base-pair assignments. It follows the three named duplex axes and the reviewed centre start. Each physical strand must match the written canonical DNA sequence in file order. Author numbering gaps, insertion codes and multi-character mmCIF chain IDs are preserved. Each 5′ O5′ must be present and free of modelled phosphate atoms. Every internal site must contain the incoming P, OP1 and OP2. A model with a terminal phosphate or a site needing explicit conformer selection requires the [reviewed manual ledger](fixed-track-register.md#prepare-a-model-bound-ledger).

The new directory contains `ledger.json` for [register previews](fixed-track-register.md), an `identity-preview.json` with all measured joins and the centre seam, the four input files, and a `manifest.json` with relative paths, SHA-256 fingerprints and the seven observed 5′ and 3′ addresses. It is published after a zero-shift replay reproduces every source base, phosphate and directed connection. The command reads coordinates and writes the assignment. The user supplies the crystal placement and strand-to-chain correspondence. On a symmetric drawing, the manifest carries forward any equivalent starts and numbering choice recorded by NAPrep.

An asymmetric seven-strand test checked all 126 assignments and 119 directed joins against an independently assembled site ledger. On the same physical duplexes, one experimentally ordered centre strand mapped its drawing position 10 to author residue 1 and drawing position 9 to author residue 26. The origin-1 model and its own strand file mapped drawing position 1 to author residue 1. These represent different material declarations on the same tracks.
