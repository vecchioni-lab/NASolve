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

A P atom between grid nodes can sit deeper in a negative trough than its
trilinear reading suggests. Add `--p-sampling fourier` to evaluate the signed
Fourier series at every occupied P position. For each P the JSON retains
`p_sigma_grid` and `p_sigma_fourier` together with the contour decision under
each method. The primary reading, rank, PO mean and model-wide distribution
then use the direct P value. The sugar, OP1/OP2, local trough and positive
shell use the same periodic trilinear samples under both options. The
default `--p-sampling grid` keeps the existing fourfold-grid report.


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
Start at the top even if the flag count is zero. Compare the first reading
with the median and quartiles before treating it as an isolated trough.
In the [register viewer](nick-register.md), **Lowest at P** follows that
atom through the available assignments. The grid trough near P and the
positive shell are separate measurements.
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
In Fourier mode Gemmi places those same signed coefficients and phases on
the symmetry-expanded reciprocal grid. The direct sum at each P takes both
Friedel contributions exactly once, preserves the supplied
amplitudes and phases, and counts any supplied nonzero coefficients indexed
at systematic absences. It uses the same full-cell mean and
standard deviation as the grid reading. It processes small blocks of
reflections and sites. The cost grows with the number of occupied phosphates
times the number of represented reciprocal indices. At a contour boundary
the two methods may flag different phosphates on the same measured map.
An unmodeled or zero-occupancy P has no centre sample under either option.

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
