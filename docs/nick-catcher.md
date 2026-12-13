# Find possible phosphate nicks in a difference map

Use `nasolve-nick-catcher` when a negative difference contour covers a
modeled phosphate. It checks every nucleotide in the supplied coordinate
model. Periodic sampling also covers positions written beyond the unit cell.
The input model must use the coordinate frame of the supplied map. The
coefficient labels, phases, weighting and reflection membership come from the
map producer.

```bash
python -m pip install -e ".[topology]"
nasolve-nick-catcher model.pdb refined.mtz --amplitude FOFCWT --phase PHFOFCWT
```

For a complete machine-readable report, add `--json`. The model can also be
coordinate mmCIF. Supply `--model-number` for an ensemble, `--dataset-id` for
ambiguous MTZ labels and `--threshold 2.5` to inspect a different contour.
The default threshold is 3 whole-cell map standard deviations.

![Model-phased difference-map samples at an absent, displaced and intact synthetic phosphate](figures/nick-catcher-controls.svg)

In this synthetic control at 6.4 Å, both a superfluous phosphate and a
phosphate displaced by 4 Å have negative density at the modeled P. A nearby
positive lobe identifies the displacement in this example. In a measured
map, neighbouring atoms, occupancy, displacement parameters and phase bias
also contribute. A negative patch extending along several sugars can indicate
that a stretch of backbone needs adjustment. A true strand end gains support
when the linear sequence, the other end of the proposed cut and the sticky
contacts across crystal symmetry all agree.

## Reading the measurements

The table ranks occupied phosphorus atoms from most negative to most positive.
The PO mean averages P and the modeled, occupied OP1/OP2 positions, with
O1P/O2P accepted as aliases. Each conformer-specific P gets its own rank.
A shared P gets one rank. Its per-atom context averages alternate oxygen or
sugar values by occupancy, with each contributing reading retained in JSON.
The table and JSON give the count at or below the requested contour and the minimum,
quartiles, median and maximum over all ranked P atoms. Each occupied
conformer contributes one sample. The JSON also records the fraction crossing
the contour. A negative median can reveal a phosphate residual shared across
the model. A site’s biochemical assignment requires independent evidence of
strand order or terminal chemistry.

Unscored residues are listed with their modeled O5′ and occupancy status.
A missing P coordinate alone leaves the terminal chemistry unresolved.

Gemmi transforms complete amplitude/phase pairs from the named dataset at
four samples per high-resolution spacing. The screen checks the crystal cell
and space-group operators, subtracts the full-cell mean and divides by the
full-cell population standard deviation. It uses periodic trilinear
interpolation and respects an explicit coordinate-file fractional transform.
The JSON records the minimum within 1.5 Å of P and the maximum from 2 to
5 Å away, sampled on a 0.5 Å Cartesian mesh, with the position of each
extremum. Nearby sugar values include the preceding modeled O3′ when present.
The O3′ distance is measured in the written coordinate frame. Reported σ
levels measure map height. The searched neighbourhood, resolution and
correlated map samples affect how often a peak appears by chance.

The `phosphate-nick-screen` schema-1 report includes the source SHA-256
digests, coefficient and missing-row counts, cell, grid, normalization and
every measured residue identity. The scanner samples the supplied
coefficients directly. For evidence restricted to working reflections, use
coefficients with that provenance. Follow any proposed change through
chemical recutting, a fresh symmetry-contact check and a matched refinement
with the original Free-R assignment. The [fixed-track register
preview](fixed-track-register.md) can trace the proposed cut over explicitly
assigned duplexes before an edited coordinate file exists.

The controlled map uses the amplitudes of a synthetic structure, the phases
of the model being tested, and the signed difference `(|Fo|−|Fc|) exp(iφc)`.
The fixture retains all shared background atoms in both calculations and
changes two phosphate groups. [Executable controls](../tests/test_nick_catcher.py).
