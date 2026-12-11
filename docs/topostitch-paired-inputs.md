# Create a paired-end preparation from the CLI

This is the complete input-authoring path for an **explicitly chosen canonical
paired window**. It packages your reviewed choices, constructs an alternative
and reopens that alternative for inspection. It does not choose partners or
images, recover native geometry, run Phenix or select a structure.

## Run the installed example

Change into the NASolve source checkout you intend to use, then install with
its existing topology-fit dependencies:

```sh
python -m pip install '.[topology-fit]'
```

After installation, change to a writable working directory and run these
commands using new output names:

```sh
nasolve-topostitch-prepare example --out example-001
nasolve-topostitch-prepare request --source example-001/source.pdb --template example-001/template.pdb --review example-001/review.json --out input-001
nasolve-topostitch-prepare paired --request input-001/request.json --anchor INPUT=input-001 --out prepared-001
nasolve-topostitch-prepare inspect prepared-001
```

The installed example supplies all files; no atom editing, hash calculation,
private scripts, test modules, Coot or Phenix are needed to run it. It deliberately
uses **synthetic arithmetic coordinates**, not a chemically validated DNA model
or diffraction benchmark. Four antiparallel pairs are split across four source
fragments. The outer records stay fixed and the construction removes six
temporary template phosphate atoms at the declared inner OH ends. The example's
3 Å screen is a software-test choice, not a recommended physical movement limit.

`request` prints `INPUTS_BOUND_REVIEW_REQUIRED`. This means the explicit input
record is bound, not that its chemistry or geometry has passed. `paired` prints
`PREPARED_REVIEW_REQUIRED` or a retained `REFUSED` result. The constructor and
its checks are the same as for existing schema-1 requests.

Inspect `prepared-001/preparation.json` for the candidate, unchanged-parent
reference, moved/held atoms, removed temporary atoms, flank fit and displacement.
A successful candidate is `prepared-001/candidate.pdb`. The unchanged source is
the frozen file named by `unchanged_parent.relative_path`; it is not overwritten.
Both `chemical_admission` and `scientific_acceptance` remain false.

To demonstrate detached reopening without deleting either original input:

```sh
mv example-001 example-001-retained
mv input-001 input-001-retained
mv prepared-001 relocated-001
nasolve-topostitch-prepare inspect relocated-001
```

Inspection reads the preparation's own frozen inputs, reconstructs its candidate
and report, and writes nothing. It does not need the old input paths. The bound
input directory can also move before construction: supply its new path in both
`--request` and `--anchor INPUT=...`.

## Supply your model and reviewed choices

Use the actual placed source PDB, including its authentic `CRYST1` cell and space
group. This receiver currently supports complete isotropic canonical DNA, without
alternate conformers, atom aliases or modified components. Do not invent a cell,
rename atoms or delete unsupported chemistry merely to pass intake. Use the
supported PDB export from the model's existing preparation/native source; mmCIF
conversion and incomplete-atom repair are outside this command.

The template must contain the complete canonical duplex for the selected window,
with the correct bases. The existing [Birch duplex producer](pre-mr-models.md#build-separate-duplexes)
builds it from physical sequences and a reviewed drawing or manual pairing layout:

```sh
nasolve premr parts --target-sequences target.txt --layout layout.json --out parts-library
```

That separate operation uses Coot. Read `parts-library/parts.json` and the actual
body PDB to identify its chain/residue numbering; a single body is normally
`body_001.pdb`. Do not assume its numbering is the same as the source molecule.
The [manual register example](pre-mr-models.md#supply-a-manual-register) explains
the target-sequence hash and antiparallel intervals. A template supplied by
another qualified producer is also allowed. Template construction evidence and
native chemical quality remain separate from input binding.

For a manual Birch layout, obtain the exact sequence-file digest with the ordinary
terminal command `shasum -a 256 target.txt` and copy the first field into that
layout's `target_sha256`. The paired-input `request` command calculates its own
model/template/review hashes automatically.

Write one `review.json`, then use the same `request` command with your source,
template and review paths. The following is the **complete** review from the
installed example, with no omitted fields or checksum placeholders:

```json
{
  "schema_version": 1,
  "kind": "topostitch-paired-review",
  "strategy": "tapered-paired-template-v1",
  "routing_scope": "explicit-distinct-end-occurrences",
  "cell": [60, 60, 80, 90, 90, 90],
  "space_group": "P 1",
  "note": "Deliberately synthetic software example. Coordinates test input binding and paired transport only; no native DNA geometry, physical routing or experimental acceptance is claimed.",
  "windows": [{
    "ordered_template_pairs": [
      [["A", 1], ["B", 4]], [["A", 2], ["B", 3]],
      [["A", 3], ["B", 2]], [["A", 4], ["B", 1]]
    ],
    "mapping": [
      {"template_site": ["A", 1], "source_site": ["A", 1], "image": "x,y,z"},
      {"template_site": ["B", 4], "source_site": ["D", 2], "image": "x,y,z"},
      {"template_site": ["A", 2], "source_site": ["A", 2], "image": "x,y,z"},
      {"template_site": ["B", 3], "source_site": ["D", 1], "image": "x,y,z"},
      {"template_site": ["A", 3], "source_site": ["C", 1], "image": "x,y,z"},
      {"template_site": ["B", 2], "source_site": ["B", 2], "image": "x,y,z"},
      {"template_site": ["A", 4], "source_site": ["C", 2], "image": "x,y,z"},
      {"template_site": ["B", 1], "source_site": ["B", 1], "image": "x,y,z"}
    ],
    "fixed_template_sites": [["A", 1], ["B", 4], ["A", 4], ["B", 1]],
    "anchor_atoms": ["C1'", "O4'", "C2'"],
    "pivot_atom": "C1'"
  }],
  "terminal_inventory": [
    {"site": ["A", 1], "five_prime": "OH"},
    {"site": ["B", 1], "five_prime": "OH"},
    {"site": ["C", 1], "five_prime": "OH"},
    {"site": ["D", 1], "five_prime": "OH"}
  ],
  "protected_sites": [],
  "movement_screen": {
    "mode": "original_source_cap", "cap_A": 3.0,
    "reason": "Software-example cap only; not a physical allowance for a real model."
  }
}
```

Review these choices against the actual experiment before binding:

| Choice | Meaning and check |
| --- | --- |
| `cell`, `space_group` | The exact source frame, matching its PDB. These are not template-cell parameters. |
| `ordered_template_pairs` | Complete antiparallel pairs in physical order across the window; at least three pairs, with the first and last as held flanks. Every template residue occurs once. Weights follow pair order, not residue numbers. |
| `mapping` | One template site to one physical source site and its **fractional** crystal-image operation, including any lattice translation, e.g. `x+1,y,z`. Verify the selected partner, register and whole-window image. Proximity alone does not establish intent. |
| `fixed_template_sites` | Exactly the two outer pairs. Their mapped source records stay exact. They must not alias an inner destination in any window. |
| `anchor_atoms`, `pivot_atom` | The explicit paired sugar frame used for the proper flank fits and motion. The example uses C1′/O4′/C2′ and C1′. |
| `terminal_inventory` | Actual physical source OH or phosphate state, using `OH` or `phosphate`. Every mapped real OH must be declared. A residue numbered 1 is not automatically OH. Only explicitly temporary template phosphates can disappear. |
| `protected_sites` | Physical source sites that cannot be written, such as protected junctions. Held outer sites are additionally protected by the window rule. |
| `movement_screen` | Your declared original-source displacement cap, or explicit `{"mode":"report_only","reason":"..."}`. Report-only is not acceptance; no physical cap is inferred. |
| `note` | The basis for these reviewed choices and any remaining uncertainty. Hashing this note is not independent chemical certification. |

Only distinct physical source destinations are qualified; arbitrary self-image
incidence and conflicting simultaneous windows refuse. The mapping describes
placement, not permission to create a covalent bond across a true nick.

## What the input binder writes

`request` creates a new directory containing exact copies of the source, template
and original review bytes under `inputs/`, then `authority.json` and
`request.json`. It calculates source/template/review hashes first, the authority
hash next, then writes the request. All references use the local `INPUT` anchor;
no original host path is needed after binding. The request and authority use the
existing schema-1 contract; existing manually authored requests remain supported.

Binding does not execute the constructor. `paired` performs the full existing
identity, image, held/write, inventory and movement checks. It fits both paired
flanks, applies the existing tapered pair-frame motion, restores the exact outer
records and writes only the allowed inner atoms. Pair rigidity is measured before
outer restoration and PDB rounding; native sugar/attachment and packing recovery
remain later gates.

```mermaid
flowchart LR
  A[Source PDB + duplex template] --> C[request: bind exact inputs]
  B[Scientist-reviewed sites, images, ends and bounds] --> C
  C --> D[paired: existing construction and checks]
  D --> E[Unchanged parent + REVIEW alternative or refusal]
  E --> F[inspect: detached replay]
```

## Interpret a refusal

Success from `example`, `request` or `paired` returns exit code 0; input errors
and finite construction refusals return 2. `inspect` returns 2 for a correctly
replayed refusal. Output directories are exclusive: use a new name after either
a completed or interrupted attempt. Do not repair a receipt in place.

For a safe example refusal, copy `review.json` to another file and change one
`image` to `x+1/2,y,z`. That fractional translation is not a P1 group member.
Bind a new input directory and run `paired` with a new output name. The latter
retains `REFUSED`, the unchanged source and exact intent; it writes no candidate.
`inspect` can replay the refusal. Fix the reviewed operation and create a new
request only if the scientific choice was wrong; do not loosen the check.

Missing review fields are named in the error. A checksum error on an existing
request means the frozen inputs no longer match; bind a new reviewed packet
instead of changing the stored hash. A held/write conflict needs a corrected
physical window, and unsupported chemistry needs its own qualified route.

This completes **explicit preparation**, not the full repair-to-refinement
pipeline. Native graph/forces, surrounding packing, bounded accommodation,
ordinary REVIEW intake, working density and deposition validation remain
separately qualified steps. Private research examples do not silently enable
those steps in this CLI.


## Qualified command path (W541)

At source `0768766c`, 87 affected tests pass and all 445 branch package files
match source, wheel and isolated installation. An independent 13-command check
uses only public installed scripts and exported files: input relocation before
construction, output relocation afterward, wrong-image and held/write refusals,
missing-field errors and overwrite protection all pass. The new unmocked CLI
regression fails on the previous command set. The example remains arithmetic-only;
these results do not qualify scientific repair or ordinary refinement. The
[roadmap evidence](topostitch-roadmap.md#e_paired_input_cli) retains exact pins and
the separate combined-release gate.
