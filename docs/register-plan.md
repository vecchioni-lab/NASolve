# Which duplex assignments change the molecule?

`nasolve-register-plan` follows the ordered strands across the three duplexes.
If two arms exchange names, which bases, phosphate joins and physical termini
actually change? The ordered drawing can answer this before molecular replacement.
The result names the unchanged parent and retains every assignment, including
alternatives that have no matching track.

```sh
nasolve-register-plan layout.json order.fa --centre G --reference-start G=1 > registers.json
```

For a NAPrep drawing, declare the three directed rods in cyclic order and
the terminal chemistry of the supplied oligos. Additional orders can place
the centre nick at another drawing position.

```sh
nasolve-register-plan pair-register.json reference.fa --order ordered.fa \
  --axes B D F --five-prime all=OH > registers.json
```

The design inputs and their checksums follow the standard-input constructor.
NASolve `duplex-layout/1` numbers positions from its own fingerprinted reference
oligos. Use `--layout-order` when those differ from the comparison parent.
NASolve `duplex-layout/2` binds its reviewed NAPrep drawing. An original
`naprep.pair-register/2` requires any reviewed `--accept-issue CODE` values.
Give physically ordered strands as chain-labelled FASTA or `CHAIN=SEQUENCE`.
When the centre sequence repeats, `--reference-start G=N` identifies the
parent for comparison. Every sequence-compatible start still appears in the
output. [Standard-input constructor](fixed-track-ledger.md#construct-from-standard-inputs)

## Read the fixed-track result

`nasolve.drawn-register-plan/1` gives each nominal assignment a stable ID
within this input order. In `candidates`, a drawing address identifies a
residue along the target sequence. A reference address identifies the fixed
location it would occupy in the parent drawing. A track consists of the named
rod, duplex side and directed slot. These labels require no crystal coordinates.

| Result | Meaning and next observation |
| --- | --- |
| `unchanged_fixed_track_material` | Every base, directed join, drawn pair and named terminal group lies on the same fixed site as in the parent. A shared `same_material_representative` identifies descriptions of the same material. |
| `different_centre_cut` | The physical centre termini and incoming join differ. The graphs become identical if the centre is provisionally closed and its two terminal markers are removed. Check the actual two oxygen sites, phosphate inventory and written join in the coordinate preview. |
| `different_fixed_track_material` | Inspect changed base identities, 5′ groups and directed crossover edges. A coordinate model can test the end-to-end reach and the crystal neighbours. |
| `unavailable_fixed_slots` or `incompatible_directed_polarity` | The fixed-track route cannot carry this assignment. The report gives the missing site or polarity conflict. A different placement remains a separate hypothesis. |

For each strand, `ends` gives the 5′ and 3′ sites and the contiguous unpaired
terminal sequence in 5′→3′ order. A drawing comparison cannot assign an
intermolecular lattice mate. Use the placed model and its actual crystal
operators to test whether the two sticky sequences can meet.

The chemistry scope is canonical DNA with standard 3′ ends. The native
layout already declares seven 5′ hydroxyls. For a raw drawing, specify the
chemistry from the physical order. For example, `--five-prime all=OH
--five-prime G=P` preserves a terminal phosphate on G. Models with a
phosphorylated terminus require an appropriate coordinate receiver. The
standard-input seed writer currently requires all seven 5′ hydroxyls.
Every additional order in one comparison shares the declared terminal
chemistry. Strand-specific labels, other chemical modifications and external
restraints need independent handling.

## Keep the rigid orientation question open

```mermaid
flowchart LR
    A["Drawing and physical order"] --> B["Reassign sequences on fixed duplex slots"]
    B --> C["Compare directed joins, bases and ends"]
    C --> D["Measure the proposed cut in a placed model"]
    E["One placed, chemically complete molecule"] --> F["Turn the entire body with its labels"]
    F --> G["Recompute crystal images, contacts and work-data fit"]
```

Reversing the rod order on fixed tracks leaves each slot, side and local
5′→3′ direction in place. Turning the complete molecule over is a proper
180° spatial rotation about an axis in its plane. All atoms, terminal groups
and anisotropic displacement tensors travel together. An unrealisable
fixed-track exchange cannot exclude the opposite face.

The optional lattice check evaluates the rotational parts of the MTZ symmetry
operations against a hypothesized triangle normal. It verifies the explicit
`SYMM` records against the named setting. For an assumed pivot it also
reports which operations fix that point modulo an integer lattice translation.
The normal uses direct fractional vector components. The pivot uses
fractional point coordinates in the same setting.

```sh
nasolve-register-plan layout.json order.fa --centre G --reference-start G=1 \
  --lattice-mtz work.mtz --normal-fractional 0 0 1 --pivot-fractional 0 0 0 > registers.json
```

The `whole_body` block lists proper ±120° rotations about the stated normal
and proper half-turns that reverse it. A screw operation can have the required
rotation and a different translation. A nonstandard setting whose recorded
operators disagree with the space-group name needs an explicit frame review.
Confirm the actual plane, centre, full labelled placement and allowed origin
before treating two poses as crystallographically equivalent. The library
calculation reads the MTZ header for the symmetry test and hashes the input
file for provenance. It uses no reflection amplitudes or R thresholds.
The proposed post-first-refinement experiment tests each complete placed
molecule against its own crystal. [Whole-body orientation protocol](campaign-model-roadmap.md#physical-nick-as-a-register-control-2-december-clarification-planned)

## Methods

NASolve uses the same validated duplex layout and directed strand paths as the
coordinate constructor. Every site has one rod, side and slot. The three cyclic
and three reversed assignments permute only the rod name. For each compatible
centre start, the comparison hashes the canonical bases, directed connections
from one O3′ to the following 5′ phosphate, paired sites, free 3′ sites, and the location and
chemistry of each 5′ end on the fixed tracks. A second digest closes only the
centre in the comparison to identify changes local to that cut. Termini and
directions remain explicit in the physical state. The summary gives the
number of cyclic descriptions, distinct materials and distinct materials
after that diagnostic closure. An incompatible additional order stays in
the order ledger with its reason. The unchanged parent remains available
for backtracking.
