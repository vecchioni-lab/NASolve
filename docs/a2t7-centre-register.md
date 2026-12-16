# a2T7 · one phosphorus stays lowest across three registers

**NASolve scientific finding, 14 December 2026.** In [7U3O](https://www.rcsb.org/structure/7U3O),
the most negative occupied phosphorus in the deposited map is on the
centre strand at M115. The same physical site ranks first among 120
phosphorus atoms after each of three matched refinements. Moving the
5′ end to M115 reduces the discrepancy but leaves a strong negative
peak. The register remains unresolved by this comparison.

![M115 is the lowest P in three matched fits. The fit measures favour different starts and both paired intervals include zero.](figures/a2t7-density.svg)

## What moved

The three duplexes stayed in the same crystal frame. NASolve assigned
the same seven ordered DNA sequences to each of three cyclic arrangements
on those tracks. All 126 C1′ sites were fixed during reconstruction. Each
alternative changed 56 bases and retained 118 of the 119 original directed
backbone links. The three junctions kept both strand crossings each.

The column headings below are **physical source sites**. The entries
give the residue numbers to use in each written model.

| Assignment | Centre 5′ site | M101 | M108 | M115 | Base and group at physical M115 |
| --- | --- | --- | --- | --- | --- |
| 0° | M101 | M1 | M8 | M15 | C, internal P |
| 120° | M115 | M8 | M15 | M1 | A, terminal P |
| 240° | M108 | M15 | M1 | M8 | T, internal P |

The 120° construction breaks M114→M115 and closes M121→M101.
The corresponding O3′–P separations before rebuilding were 1.611 and
3.188 Å. The centre starts with P, OP1 and OP2, with no OP3 in the input
inventory. All trials keep these three atoms on the written M1 terminus
and six exterior 5′ hydroxyls. A cut here tests **where a bond ends**.
Absence or partial occupancy of the phosphorus is a separate hypothesis.

## Results on the original measurements

| Start | Rwork | Rfree | Weighted I error, work / test | M115 P in own map | P motion | M115 P on common working coefficients |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Deposited coordinates | .2294 | .2561 | — | −9.42σ | — | −8.99σ |
| 0° · M101 | .2589 | .2825 | .5016 / .5067 | −9.35σ | 0.091 Å | −9.00σ |
| 120° · M115 | .2542 | .2742 | .4952 / .5211 | −8.33σ | 1.344 Å | −8.05σ |
| 240° · M108 | .2605 | .2812 | .5254 / .5480 | −9.46σ | 0.100 Å | −9.09σ |

**The matched control is the 0° refit.** The first row quotes the
deposited model's R factors on 8,340 working and 443 test reflections.
The three new fits used exactly the same 8,341 working and 443 test
indices as each other. None improved the published Rfree. The 120° result
is worth inspecting alongside the 0° control. Their Rfree difference is
−0.00833. Their weighted intensity error difference on the same test rows
is +0.01446. The two criteria rank the assignments differently.

Direct Fourier sums follow each P. At the **original M115 coordinate**
the 120° map reads −7.37σ, compared with −8.33σ at its moved P. The
corresponding grid value at that atom is −7.77σ. The initial rebuilt
seed moved P by 0.227 Å. Local geometry and eight cycles gave the final
1.344 Å displacement. Most P sites are negative in these maps. The counts
at or below −3σ are 75 in the deposit and 89, 98 and 91 in the three
refits. M115 still ranks first using only the 8,339 working coefficients
shared by all four maps. Each subset keeps its own model-derived phases
and weights. This diagnostic does not remove phase bias.

## Chemical checks

All three returns contain 2,565 atoms and 119 executed O3′–P links
(1.604–1.615 Å). The phosphate cages preserved their named oxygen order,
all 378 sugar signs survived, and no eligible internal or periodic
heavy-atom contacts fell below 2.2 Å. Each final geometry table had
2,873 bonds and 4,421 angles. No covalent term exceeded 5σ.
The O3′–C3′–C2′ angles above 4σ were E3 in the 0° return, F3 and F5
at 120°, and D3 at 240°. The largest excursion was 4.15σ.

The intended mate ranked first for each two-base interface in all three
assignments. Of the 14 named distances, 12, 13 and 13 respectively
were within 2.8 ± 0.8 Å. The expected partner alone cannot select
the assignment. The C1′ RMS movements during diffraction refinement
were 0.013, 0.025 and 0.021 Å. The comparison explores the neighbourhood
of the supplied duplexes.

## Methods and limits

1. Use the [public walkthrough](p1-register-walkthrough.md) to bind the
   sequence, deposited coordinates, 57 interior pairs, 113 stacking
   relationships and original signed map. The source is the primary
   `r7u3osf` block. Of 8,803 measured intensities, 8,360 are working,
   443 have original test flag zero and 757 are negative. Keep the flags
   and negative measurements. Phenix selected the same 8,784 rows in
   all three jobs, including 747 negative observations.
2. Start every model at B40 and occupancy one. Relax 2,439 atoms against
   the same native geometry targets with all C1′ held, a positional
   spring of 3 and up to 750 iterations. Verify the written chemistry,
   then check the restraints in a zero-cycle Phenix run. Use Phenix
   2.2.1-6174 at 3.31 Å with eight macrocycles of up to 50 coordinate
   iterations, data and geometry coefficients both one, residue ADP
   groups and one TLS group. Global anisotropic scaling and simulated
   annealing are off. Retain every final writer before reading any new
   scores. This is a matched experimental protocol. The report command
   itself runs no refinement.
3. Compare final native R on each job's processed amplitudes. The
   observed amplitudes and their uncertainties differ between jobs.
   Also fit a positive scalar `k` on working data for each exported
   full model. Report `Σ[(I − k|Fmodel|²)/σI]² / Σ[I/σI]²` on working
   and historical test data separately, using that working scalar.
   A paired bootstrap draws 443 common P1 Friedel-unique test indices
   with replacement 50,000 times, retaining the fits and scales. The
   120° minus 0° central 95% ranges are [−.01805, +.00144] in Rfree
   and [−.04198, +.08147] in weighted intensity error. Both span zero.
4. Inspect the deposited and returned maps with the [density companion](nick-register.md#compare-density-at-one-physical-site).
   Each full map contains the 443 historical test coefficients. Treat
   the comparisons as descriptive. The deposit, diagnosis, earlier
   four-cycle controls and test set were already visible. This study
   supplies no independent validation of a replacement model.

**Next discriminator.** Test the local phosphorus and sugar trace against
the original working data with the ordered end chemistry established
independently. Keep all three comparisons. The blind intact-body
orientation experiment in [B08](topostitch-roadmap.md) remains open.
