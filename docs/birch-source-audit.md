# Withhold a family before borrowing a duplex shape

A model can keep its own sequence while borrowing another crystal's bend.
For an independent comparison, record both parents. Excluding either family
then removes that bend from consideration, even after a second transfer.
The optional audit applies to the [Birch template and bend commands](pre-mr-models.md).
It does not choose a placement or change any prior search.

## Use a prepared local review

Install NASolve with the topology extra. Set `BIRCH` to the checked Birch v4
directory and `AUDIT` to the curator's matching JSON. Keep these local.
Before looking at transferred coordinates, inspect the donor's ancestry.

~~~sh
nasolve premr templates "$BIRCH" --source-audit "$AUDIT" --audit-source 3T16 --exclude-family 3T18 --original-only
nasolve premr templates "$BIRCH" --source-audit "$AUDIT" --like 3T18 --exclude-family 3T18 --original-only --check-cards
~~~

* `--audit-source` explains one decision. In JSON read `eligible` and
  `reasons`. A successful inspection can report HOLD. It needs the index
  and manifest but opens no arm coordinates.
* `--exclude` withholds a named entry, its aliases and, under audit, its
  descendants. `--like` still uses the drawing for comparison and excludes it.
  For all relatives use `--exclude-family` with a family, entry or alias.
  It takes the union of the member's declared families and those of **all**
  its parents. Repeat for independent families. Unknown names stop the call.
* `--original-only` further restricts the list to reviewed originals.
  All discovery orders still use the same drawing lengths and tie rules.
  `--check-cards` under audit reopens only the remaining templates and
  verifies their measured evidence against the review.

Carry the **same exclusions** to the explicit transfer. These are individual
commands. A previous shortlist does not set preferences. This example uses
the registered 3T18 recipient parts and the seven paired sites starting at
B12 on 3T16. Use a new output folder.

~~~sh
nasolve premr borrow-bend --parts "$PARTS" --body body_001 --birch-donor "$BIRCH" 3T16 --source-arm B --source-start 12 --target-span 12 18 --max-shift 20 --source-audit "$AUDIT" --exclude-family 3T18 --original-only --out proposed
nasolve premr inspect-bend-body --parts "$PARTS" --bend proposed
~~~

The command checks the requested card before reading its measured arm.
The usual pair, sequence, image and backbone requirements still apply.
The local `body-bend.json` retains the applied exclusions, audit digest
and selected ancestry alongside the trace. Reopening checks that ancestry,
the actual card and coordinate digests and the reproduced motion. Keep the
recipient parts and the entire bend folder together. Older, unaudited
recipes still replay as before. Their replay cannot establish independence.

## Prepare a review before splitting the experiments

This separate curator step **opens every indexed template**, including a
future held target. Use a different reader for a blind study. Start with an
inventory, then create a second file after checking the sources. Neither
command writes to the library. Choose new filenames outside it.

~~~sh
nasolve premr templates "$BIRCH" --make-source-audit inventory.json
nasolve premr templates "$BIRCH" --make-source-audit reviewed.json --source-notes notes.json
~~~

The first file holds every source by default. For `notes.json`, copy the
exact index digest from `collection["index.json"]` and each verified
coordinate digest from `sources[ENTRY].sha256` in the inventory. Replace
the placeholders below. Describe the independent source check in `basis`.
The review is a curator's declaration. Checksums detect changed bytes but
cannot establish a sample's experimental identity or an undeclared ancestor.

~~~json
{
  "schema": "nasolve.birch-source-notes/1",
  "index_sha256": "<64 lowercase hexadecimal digits>",
  "sources": [
    {
      "entry": "8SJQ",
      "sha256": "<digest of original coordinate bytes>",
      "aliases": [],
      "families": ["3T16"],
      "kind": "original",
      "parents": [],
      "basis": "Verified the public file and the physical order on the 3T16 drawing.",
      "review": "accept"
    }
  ]
}
~~~

Use exact entry IDs for parents. A `derived` source needs every immediate
parent. An `original` has none. For a proposed `correction` include parents,
a nonempty `changes` list of site-specific edits and `review` set to `hold`.
Keep the original entry. This version cannot promote a correction.
Use `hold` for other unresolved sources too. Every omitted template stays
unreviewed. External records can document a relationship, including a
DXL family absent from the measured index. The curator must check their
digests separately. Such records and their descendants stay outside the
teaching set. A reviewed derivative would also require its own registered
measured card and usable parents.

The audit adds registered aliases and catalogue parent names. Thus 3GBI
resolves to 8D93 under the 2T7 card for exclusion. The two files have
different coordinate bytes. Add related crystals from other collections
explicitly to the same family. No inference is made from an accession's
spelling, a shared space group or a sequence match. Record both models of
the same experiment under a common family. Duplicate identifiers, duplicate
digests, parent cycles, missing parents and changed source pins stop the audit.

### What passes

The optional whole-template screen checks the drawing against observed
strand roles and paired intervals, unique annotated complementary pairs,
an image assignment and every expected directed intrachain link. It uses
the existing broad 1.25–2.10 Å O3′–P interval for unplaced search bodies.
A missing annotation can hold a model even when its arm is useful for
a different purpose. This is a conservative teaching set, not a judgment
of refinement quality. In the local 18-card check, 3T12, 3T13 and 3T16
passed. 3T18 had all its links but lacked a pair annotation at slot 30.

The version 1 audit binds the exact index and manifest. Moving identical
files is supported. A changed edition needs a new review. Keep the audit
and notes with the private experiment. The separate retrospective
`--compare-arms` reads both structures and refuses audited mode. These
checks do not filter an external scaffold, a private registry, a supplied
search model or an already placed arm. For an independent drawing campaign
pause mixed private suggestions with `--no-private-donors`.
