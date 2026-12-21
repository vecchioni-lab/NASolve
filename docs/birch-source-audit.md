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
It then reopens the original coordinate file, reproduces the site and
whole-molecule operations with their lattice translations, and checks
that P lies inside the four occupied oxygen positions O3′, O5′, OP1 and
OP2. It carries coordinate rounding through the two transformations
and checks for consistent OP1 and OP2 order within the source. This
requires the topology extra. An unresolved assembly, ambiguous oxygen
positions or a missing pair annotation can hold the entire source.
The screen controls what teaches a new model. It makes no decision
about a candidate's register.

In the local 18-card check, 3T12 and 3T16 passed. At 3T13 B18→B19
the O3′–P distance is 1.601 Å but P lies outside the four oxygens.
Three warnings represent one deposited site in three related copies.
The separate pairing check also flags the missing annotation at slot
30 of 3T18.

The version 2 audit binds the exact index and manifest. If you made a
version 1 draft, keep it for inspection. Run `--make-source-audit` again
with the original notes and a fresh output path before using a donor.
A campaign bound to that draft needs a new directory for the new policy.
An identical copy of the collection can move. A changed edition needs a new review. Keep the audit
and notes with the private experiment. The separate retrospective
`--compare-arms` reads both structures and refuses audited mode. These
checks cannot establish the independence of an external scaffold, a mixed
private registry, a supplied search model or an already placed arm.

## Restrict a new drawing campaign

For a new `nasolve campaign premr` run, use one audited collection. Name
each proposed original explicitly. This example checks the preparation
without authorizing a new search. A drawing manifest can also replace the
prepared batch. Even at zero search budget a new manifest can run Coot.

~~~sh
nasolve campaign premr "$BATCH" --out limited --max-new-searches 0 --source-audit "$AUDIT" --original-only --exclude-family 2T7 --exclude-family DXL --birch-donor "$BIRCH" 3T16
nasolve campaign premr limited --max-new-searches 0
nasolve campaign premr limited --max-new-searches 0 --no-private-donors
nasolve campaign premr limited --max-new-searches 0 --private-donors
~~~

Choose exclusions for **every recipient** before starting. A restriction
applies to the entire campaign. An arbitrary lab name cannot identify a
recipient's relatives. Repeat `--birch-donor` for additional originals.
If a nominated source is ineligible, resolve that before starting a fresh
campaign. Omit all other library, contribution and earlier-donor switches.
The personal private-donor switch and the campaign must both allow access.
For no donor assistance use only `--no-private-donors`.

This mode pins the audit and checks the named source decisions before
placement. It reads the actual donor coordinates for advice only after
the first pass and only while enabled. No private registry, environment
fallback or implicit reviewed case contributes candidates in this mode.
Nothing is added to a shared library. The receiving experiment still checks
the crystal, prior placements and topology. Advice never launches another
search. Any later shape transfer needs its own explicit checks.

Keep the campaign, collection and audit at the same relative locations
when moving them. The new version 2 workflow or placement plan binds
`private-birch-selection.json` at the campaign root. Preserve that file
and the enclosing workflow. A pause blocks access to it, even on direct
placement resume. Re-enable at the outer workflow. Resume with the
campaign folder alone and omit donor inputs. Changed or missing evidence
stops review. A different choice requires a fresh campaign. Older clients
refuse version 2. Existing version 1 campaigns keep their mixed-library
behavior and cannot acquire the audit retroactively.
