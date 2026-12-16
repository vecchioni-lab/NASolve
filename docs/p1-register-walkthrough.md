# Does the lowest phosphorus peak mark a strand end?

Follow a single phosphorus through three proposed strand assignments on
[7U3O](https://www.rcsb.org/structure/7U3O), then try the same commands
on [9ZYW](https://www.rcsb.org/structure/9ZYW). Each crystal contains
seven DNA strands in P1. The two experiments give different reasons to
inspect a proposed change before accepting it.

![The same M115 phosphorus occupies either an internal or a terminal site under two 7U3O assignments. The 9ZYW arms have unequal lengths.](figures/p1-register.svg)

**Scope.** Start with the deposited coordinates and their own signed map
coefficients. The polymer sequences, model and phases share a source.
This is a known-model replay of the register and contact checks. It does
not reproduce molecular replacement or refinement, and the deposited
interpretation can itself contain local errors. No Phenix, Coot, private
library or beamline processing folder is needed.

## Get the public inputs

Use a checkout containing this page, Python 3.10 or newer and `curl`.
Start in the repository root and keep the same terminal open. The example
uses a new working directory on each run. Allow a few minutes for
installation and downloads and about a minute for the local checks.

```bash
LAB=$(mktemp -d)
echo "$LAB"
python3 -m venv "$LAB/env"
. "$LAB/env/bin/activate"
python -m pip install ".[topology]"
```

Fetch the uncompressed mmCIF files. The [input worksheet](../scripts/prepare_p1_example.py)
contains the four SHA-256 checksums, strand directions and physical
slot ranges. It verifies the public file revisions before preparing each
example. A revision mismatch requires checking the new deposition before
reusing these assignments. Keep the check in place.

```bash
curl -fLsS https://files.rcsb.org/download/7U3O.cif -o "$LAB/7u3o.cif"
curl -fLsS https://files.rcsb.org/download/7U3O-sf.cif -o "$LAB/7u3o-sf.cif"
curl -fLsS https://files.rcsb.org/download/9ZYW.cif -o "$LAB/9zyw.cif"
curl -fLsS https://files.rcsb.org/download/9ZYW-sf.cif -o "$LAB/9zyw-sf.cif"
python scripts/prepare_p1_example.py 7u3o "$LAB/7u3o.cif" "$LAB/7u3o-sf.cif" --out "$LAB/7u3o"
python scripts/prepare_p1_example.py 9zyw "$LAB/9zyw.cif" "$LAB/9zyw-sf.cif" --out "$LAB/9zyw"
```

Each folder contains `model.cif`, `order.fa`, `slots.json` and `maps.mtz`.
Chain labels here follow **deposited author IDs** throughout. In 7U3O,
author M101 is drawing M1. In 9ZYW numbering starts at 1.

| Input | 7U3O | 9ZYW |
| --- | --- | --- |
| Directed arms and lengths | A, B, C · 21, 21, 21 | A, C, E · 20, 21, 22 |
| Centre 5′ group | M101 · phosphate | G1 · OH |
| Reflection block | `r7u3osf` | `r9zywsf` |
| Complete signed coefficients | 8,782 including 443 test | 1,188 including 51 test |

The worksheet uses the deposited polymer sequences in their linear
order. It checks both rails against the identity-image NDB base-pair
table. All 57 paired slots agree in 7U3O. In 9ZYW the table identifies
55 pairs. C12·G14 and C14·G12 are explicit continuity assumptions between
flanking pairs. The six outer 5′ overhangs extend each opposite rail by
two slots. For your own crystal, supply an [independently reviewed
ledger and order](fixed-track-register.md#prepare-a-model-bound-ledger).

Gemmi converts the named block and the worksheet checks the saved indices,
intensities, uncertainties, Free flags and map columns at MTZ precision,
including missing entries. `pdbx_DELFWT` and `pdbx_DELPHWT` become
`DELFWT` and **`PHDELWT`**. These maps include test reflections. Use them
for inspection only. They cannot give an independent fit comparison.

## Follow the lowest reading

Run the same three commands on both structures. The subshells leave your
terminal in the checkout. The viewer and reports go under the printed
`$LAB` directory. Each output folder must be new.

```bash
(
  for entry in 7u3o 9zyw
  do
    cd "$LAB/$entry" &&
    nasolve-register-preview model.cif slots.json order.fa --centre-start 1 --cyclic --json > comparison.json &&
    nasolve-register-preview model.cif slots.json order.fa --centre-start 1 --cyclic --html > arms.html &&
    nasolve-nick-register model.cif maps.mtz slots.json --amplitude DELFWT --phase PHDELWT \
      --hypothesis 1 order.fa --p-sampling fourier --main FWT PHWT --out review || exit "$?"
  done
)
```

Open **7u3o/review/index.html** locally. Choose **Lowest at P** and
rotate the trace. The gold dot marks M115 P. Hide **Input phosphate
flags** to see the centre strand. Switch from A→A to A→B and A→C.
Watch the proposed chemistry and the ordered position of that same atom.

| Ordered arm A goes to | Centre 5′ site | Physical M115 becomes | Changed bases |
| --- | --- | --- | ---: |
| A · 0° | M101 | M15, internal | 0 |
| B · 120° | M115 | M1, terminal P | 56 |
| C · 240° | M108 | M8, internal | 56 |

The 120° change opens the original M114→M115 link and requires a new
M121→M101 link. M115 **keeps its phosphorus**. A phosphorylated end
and an unphosphorylated nick make different predictions. The old
M114 O3′–M115 P distance is 1.611 Å. The proposed new bond spans
3.188 Å in the original coordinates. All three junctions keep their
two strand crossing sites here. Use **7u3o/arms.html** to inspect the
individual positions and the new join. The degrees name assignments
on fixed sites. No atoms rotate in the preview.

Open **7u3o/review/density.html** and select M115. Rotate the local
view and toggle the main and signed contours. The P value belongs to
the deposited coordinates. The table follows the same physical site.

Now open **9zyw/review/index.html**. Choose **Lowest at P** even though
the table of flagged phosphates is empty. E20 is the lowest reading.
Use **Input P by signed density** for the next atom. Compare equivalent
measurements within each map. Each map has its own scale and resolution.

| Deposited map | Lowest occupied P | Direct sum at P | Grid at P | Median, direct | At or below −3σ, direct / grid |
| --- | --- | ---: | ---: | ---: | ---: |
| 7U3O · 3.31 Å | M115 | −9.42σ | −8.98σ | −3.24σ | 75 / 57 of 120 |
| 9ZYW · 7.11 Å | E20 | −1.90σ | −1.70σ | +0.19σ | 0 / 0 of 119 |

The direct Fourier sum and periodic grid interpolation sample the same
atom by different methods. The **local grid minimum** is a third
measurement. In 9ZYW it is −2.24σ at 1.50 Å from E20 P. It does not
determine the atom's rank. The broad negative distribution in 7U3O
also makes one red ring weak evidence for a particular cut. Neither
map establishes the physical strand order. See the full ranked list
in `review/phosphate-screen.json` or the [phosphate scanner](nick-catcher.md).

## Check a written model and a refusal

Write the 0° seed for each structure. Keep the full comparison, including
all unused assignments, beside each seed. Inspect the written atoms.

```bash
(
  for entry in 7u3o 9zyw
  do
    cd "$LAB/$entry" &&
    nasolve-register-seed model.cif slots.json order.fa --centre-start 1 --rod-shift 0 \
      --comparison comparison.json --out identity &&
    nasolve-register-seed model.cif slots.json order.fa --centre-start 1 --rod-shift 0 \
      --comparison comparison.json --inspect identity || exit "$?"
  done
)
```

With these mmCIF inputs the written model is `identity/seed.cif`.
Both seeds preserve 126 C1′ positions and 119 directed links. They are
geometry trials with B40 and unit occupancy. Continue to read the
deposited map at the original model. An inspection exit of 0 means the
measurements completed. It does not approve a model.

* **7U3O** has three interfaces in the distance window. A/D has 5 of 5,
  B/F 4 of 4 and C/E 5 of 5. Inspect the edge directions, sugar angles
  and density separately. The centre O3′–O5′ opening is 3.426 Å.
* **9ZYW** returns `REVIEW_CRYSTAL_CONTACTS`. Only B/E has all five
  intended distances in range. The centre opening is 5.720 Å. Open
  **9zyw/arms.html** and select 120°. Four target positions lack matching
  slots. Both nonidentity assignments are unavailable.

Try the 120° choice on the unequal arms. **Expect exit 2** and
`UNAVAILABLE_FIXED_SLOTS`. Check that no `shift` folder was written.
Keep the valid comparison and 0° result. A new partition of the physical
tracks would require separate construction and review.

```bash
(cd "$LAB/9zyw" && nasolve-register-seed model.cif slots.json order.fa \
  --centre-start 1 --rod-shift 1 --comparison comparison.json --out shift)
```

## Reopen after moving the case

Move the complete 7U3O folder. Leave the virtual environment in place.
Reopen the original seed, then write and inspect the viable 120° **slot
assignment** in a separate directory.

```bash
mv "$LAB/7u3o" "$LAB/relocated-7u3o"
(
  cd "$LAB/relocated-7u3o" &&
  nasolve-register-seed model.cif slots.json order.fa --centre-start 1 --rod-shift 0 \
    --comparison comparison.json --inspect identity &&
  nasolve-register-seed model.cif slots.json order.fa --centre-start 1 --rod-shift 1 \
    --comparison comparison.json --out shift &&
  nasolve-register-seed model.cif slots.json order.fa --centre-start 1 --rod-shift 1 \
    --comparison comparison.json --inspect shift
)
```

In `shift/seed.cif`, the new 5′ end is physical M115. It keeps a
phosphate, but the rebuilt P moves 0.227 Å. The −9.42σ reading belongs
to the original deposited position. The rejoined M121→M101 step now
appears as M7→M8 in the resequenced writer. Check the carbon–oxygen
attachments on both sides, about 1.509 and 1.284 Å. The shifted model
still needs chemical review. Reopen `relocated-7u3o/review/index.html`
and confirm that the same site and source readings remain available.

## Inspect the paired faces

For a final control, check the three actual partner translations printed
by the identity inspection. Apply each translation to the entire second
strand. Use the original deposited model with its own map.

```bash
(cd "$LAB/relocated-7u3o" && nasolve-topostitch-chi model.cif \
  --edge A:101,102 D:102,101 'x,y-1,z' --edge B:101,102 F:102,101 'x,y,z-1' \
  --edge C:101,102 E:102,101 'x-1,y,z' --mtz maps.mtz \
  --main FWT PHWT --difference DELFWT PHDELWT --out edges)
```

All six pairs return `ANTI_ANTI_REVIEW`. B101/F102 and C101/E102
also flag competing contacts. The earlier distance window checks one
aspect of pairing. [Inspect the edge and sugar evidence](sticky-end-chi.md)
in `edges/review.json` before interpreting it. No flip, nick, new fit
or preferred assignment follows from this exercise.

The [a2T7 scientific result](a2t7-centre-register.md) follows M115 into
matched refinement. It uses deposited observations with the original
test flags. Each assignment gets its own written model and map.

For a fresh dataset, return to [the drawing and placement guide](drawing-to-coot.md).
Only a matched experiment with its own observations, chemistry checks
and original Free assignments can test the proposed rebuild.
