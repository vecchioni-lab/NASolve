# NASolve development handoff

Six of the eight Q07 substitutions completed five ordinary Phenix diffraction
cycles together in Cedar’s recorded trial. SJO and the carbon-bridged uridine
URX remain open.
Q06 keeps the PDU B:4 site under review. The aim is for a scientist to use a supported modified nucleotide without hand-editing a CIF. Coot builds the
residue, NARestraints supplies the intended pairs and stacks, and Cedar checks what
ReadySet and Phenix actually use. The [completion queue](cif-doctor-completion-queue.md#pipeline-position) owns the work order. The [capability table](cif-doctor.md#current-capability-boundary) owns the support
claims.

Queued 4 December for the FANA paper. Start the mixed FANA/DNA repairs from the existing placements and true experimental flags, with the known DNA metal-pair context protected. The drawing benchmark and unsolved all-FANA search can proceed independently on Birch. [Experimental FANA/DNA crystals](cif-doctor-completion-queue.md#experimental-fanadna-crystals)

Measured 3T17 reached both locked crystals through MR, Coot rethreading, protected recutting and matched refinement. In 5LNA, tighter hydrogen-bond distance widths explained most of the A6 O4–F28 N6 opening from 2.02 to 2.40 Å. NARestraints 1.2.0 now defaults to native contacts on eligible pairs. On the six-site W scaffold, ordinary AutoRefine inherited all 50 pair distances, 92 adjoining angles and 57 pair/stack planes. The native default and explicit opt-out gave Rfree 0.2252 and 0.2247. Both left the locked A4 sugar–base angle near 125° against 108.95°. Stronger geometry weighting improved B5 and left A4 at 122.95°. Next carry one chosen pair recipe through checked PostMR with registered crystal-image phosphate links. [Six-site restart and matched models](cif-doctor-completion-queue.md#restarting-the-six-site-pair-restraints). [Measured 3T17 to locked DNA](cif-doctor-completion-queue.md#mutate-the-measured-3t17-parent-to-locked-dna)

## C666 — DU-like restraint recovery and two fixed cohorts, 9 December

The repaired first fifty retain **44 isolated qualifications, five review cases
and PDU held**. The second fifty are now fully accounted for across explicit
checkpoints: **34 qualified and 16 review**. No third cohort was opened.
These are dictionary qualifications; the six earlier W construction/ReadySet
checks remain six, and linked refinement/OneDep acceptance is still separate.

31M's literal backtick atom name now passes the bounded control writer without
renaming. Two fresh Phenix reads retained all 75 atoms and passed every existing
native check. The old blocked attempt is unchanged. The other 37 second-cohort
entries ran once in a frozen continuation with the same sources/workbook.
Four new regressions failed before the repair; **212 focused tests passed**.
No full suite or main integration.

Completed evidence occupies **41.5 MiB compressed**
(8,397 verified members); completed expanded work is pruned.
The old blocked 31M evidence stays intact. Source/policy families needing repair
are in the [current problem list](cif-catalogue-gauntlet.md#open-problem-list).
PDU stays Q06. Hazel owns C666, Rowan coordinates Cedar. Read the saved failure
before another attempt; do not repeat the completed panels.
Report: `ScienceCheckouts:Hazel/2026-12-09_du-recovery/cycles-002.html`.

Fresh ordinary Cedar construction now initializes a verified replacement DNA
base from the complete host nucleotide's median B, preserving exact scaffold B,
XYZ, Q and chemical targets. The automatic DU five-cycle return has **0/17
base/sugar bond and 0/24 angle findings**, with all sugar hands and flanks intact.
The separate protonated-phosphate discrepancy and actual OneDep acceptance remain.

The original fixed panel is now **14/20 completed plus DU**, six unrun. Six of
those fourteen use a separately labelled wider local placement assay; ordinary
construction refusals are retained. All fifteen returns satisfy their active
bond/angle screen and preserve 58 source-hand triples. Independent references
still flag UFT's ring bond and ATL/TLN's locked-ring angle definitions; five
completed entries lack an exact installed comparison. Both neighbours remain
clean across 660 bonds/945 angles. Read the saved numerical disagreements before
changing targets. UCL/TAF stay Q13, URX/T49/125 Q07, PDU Q06.

**131 focused tests pass.** The chemistry profile has six pre-existing furanose
fixture failures after eleven sandbox process failures clear with permission;
no full pass or main integration. Exact source hashes, commands, test logs and
native plans are saved with the panel. [Method, original denominator and next
acceptance](cif-catalogue-gauntlet.md#automatic-starting-b-and-the-original-twenty-member-local-panel).
Report: `ScienceCheckouts:Hazel/2026-12-09_du-recovery/automatic-b-panel/report.html`.

## Where to resume

**3T18 crossover placement, 9 December.** Keep the measured crossover as the anchor and put the artificial cut in the duplex. The 17-pair donor and the fully sequenced 18-pair target X placed within 1.44° of one another. Phenix closed both strands of the donor seam with the bases held fixed. Resume on the target at D20–25 and its paired centre strand. Keep the real G54/G1 nick open. Linden’s 899 work supplies the later sticky-end test. [Models, measurements and next experiment](campaign-model-roadmap.md#place-the-intact-3t17-crossover-in-3t18)

**Birch, 9 December.** The shared Birch Design Library contains 39 motif cards and 100 public structures, with symmetric and asymmetric forms grouped by design. The straight duplex placed 3T13 and a 3T17-derived duplex placed 3T16. At 3T18 the first prejoined long duplex placed 168 sugars at 2.82 Å RMS and adding twist gave 2.79 Å. The 3T13 full-model comparison favoured the untwisted, initially gapped start on the 67 free reflections. At base 2T8 (8DAG), the untreated measured 2T7 duplex outperformed the positive-twist, prejoined model. Preserve the untreated donor and the straight duplex alongside repaired alternatives. [Matched data and the two independent joins](pre-mr-models.md#join-and-recut-a-measured-donor-before-mr). The library marks the open 2T5 and 3T15 assemblies. [Variant coverage and next donor checks](campaign-model-roadmap.md#curate-variants-under-each-parent-design). [Local cards and source limits](pre-mr-models.md#look-up-a-local-triangle-template) · [Transfer measurements and fallbacks](campaign-model-roadmap.md#select-measured-mr-templates-from-a-drawing) · [Fixed-coordinate phasing](pre-mr-models.md#phase-a-triangle-that-is-already-placed).

Birch, 8 December. Moving a 3T18 crossover by one base now traces all seven physical strands, reassigns their duplex sites and rebuilds the six affected bases. The earlier stitch reversed three phosphate oxygen arrangements during local recovery. After three matched diffraction cycles the original and later registers both reached Rwork 0.3726, with Rfree 0.3968 and 0.3850. The later crossover lengths were 1.625 and 1.646 Å. Its C10 O5′–C5′ attachment remained long at 1.588 Å and its local reference outlier count was higher. Both models remain in review. The deposited strand trace supports the original pairing at this junction. For a blind target, retain the alternative stitches and compare their base planes, stacking, covalent chemistry and matched diffraction. [Models, sequence diagrams and matched refinement](pre-mr-models.md#resequence-a-moved-crossover) · [Search and bridge results](pre-mr-models.md#try-a-bend-before-searching).

Birch, 4 December. An ordinary AutoMR search of the independent 5LNA data placed a 62-nucleotide crossover slice built from the drawing and canonical duplexes. Refining two registered symmetry phosphodiesters together for three further cycles reached Rwork/Rfree 0.3731/0.3412. The two representative bonds measure 1.619 and 1.651 Å. A cut with greater clearance from the locks missed the placement. A matched three-cycle native mmCIF run with the five specified locks reached 0.3856/0.3577, retaining all 20 monitored cage configurations per asymmetric unit. Both symmetry bonds remained at 1.63–1.64 Å. Five-residue omit maps support the nucleotide positions at 4.91 Å. Two short base contacts remain. A separate installed canonical run passed from the generated cut through ordinary AutoMR, PostMR and a grouped refinement cycle. The remaining routine-workflow gap is carrying the five-character residue ID and its dictionaries through ordinary mixed-model preparation. The ordinary importer now refuses a bare restraint dictionary and verifies historical manual coordinate entries before reuse. Birch runtime `f9217cb9` passed the unfiltered suite (13,735 passed, 2 skipped and 321 subtests passed). After relocation its installed package passed 374 focused tests and reproduced both measured placements. The isolated Birch, Willow and Cedar tree `8c3aff88` passed 15,487 tests with the topology-fit dependencies, 18 skips and 330 passing subtests. Its installed reader distinguished two real refinement siblings with identical coordinate bytes and preserved all 137 run files. The local evidence index retains the Git bundle, its three branch parents and both full transcripts for release review. Cedar Q11 remains the separate coordinate-start benchmark. [Protected cuts and ordinary placement](pre-mr-models.md#use-a-duplex-or-a-protected-crossover-slice-in-ordinary-automr) · [Earlier physical-molecule experiments](pre-mr-models.md#can-the-registered-arm-transfer-to-the-independent-5lna-crystal) · [FANA and prospective design campaign](campaign-model-roadmap.md#asymmetric-drawing-campaign-and-fana-controls)

The six-site W model contains LCC–2MG, UY1–AS, 5MC and 6MZ. The returned coordinates retained all 23 monitored modified-sugar configurations, all 108 checks on the ordinary sugars, the requested sulfur side, 38 strand bonds and the 125 original free reflections. One LCC–2MG contact still measured 3.60 Å. Preserving the original checkpoint, we tested two starts through the same 27-atom local fit and five cycles apiece on the host data. Rebuilding five atoms of the following phosphate opened its contact with LCC C6′ from 2.85 to 4.82 Å. All three pair contacts finished between 2.80 and 2.99 Å in the rebuilt arm. Rfree was 0.2360 for the usual start and 0.2376 for the rebuilt start. Keep both for inspection. The crystal used for diffraction contains unmodified DNA. [Six-site measurements and scope](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

NASolve 0.2.0 is tagged at `c9127dda`. C651 carried 2MG, 5MC, 6MZ, UY1 and the D:4 phosphorothioate through molecular replacement, checked preparation and five Phenix cycles. The five-site trial has its own selected checkpoint. The earlier four-site control remains available for comparison. Both use the diffraction from the original unmodified DNA crystal.

The sulfur retained its requested side and both strand bonds. All 19 monitored sugar configurations, 38 backbone links and 125 Free-R assignments survived. The D:4 sugar still crowds the next phosphate. ReadySet stopped while combining dictionaries with different component-list columns. The independently checked fallback supplied all 19 refinement files. C652 preserved the source’s DNA linking classification. ReadySet then wrote every component and Phenix accepted its combined output. The corrected and fallback routes returned byte-identical 860-atom models after fitting and again after five diffraction cycles. A separate ordinary run on released NARestraints 1.1.4 took D:4 alone from molecular replacement through one diffraction cycle with both links and the sulfur hand intact. The mixed test used the NARestraints 1.1.5 candidate for UY1. NARestraints 1.1.4 used the earlier UY1 pairing assignment. SJO on the original eight-site card still has two short methyl contacts. Correct phosphate-oxygen names restored the restraints on both flanks, but moving the flanking sugars and then the paired base retained both methyl clashes. Preserve the distinct source, host-position and Phenix oxygen names before another fit. [Q07 measurements and limits](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

The earlier LCC–2MG two-site control also favored the rebuilt phosphate for clearance. Blind forecasts on other locked sugars gave mixed results. The existing `cif-doctor build-phosphate-arm` command offers the measured five-atom alternative. [Independent structures and two-site controls](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C665 showed why rotating URX and the two phosphate arms cannot close both sides of A:11. With the A:11 base and the flanking sugar frames fixed, the incoming and outgoing backbone links require different sugar rotations for all three tested URX conformations. The original W thymidine and both native 3OZ4 URX sites have a shared rotation range. Next test movement of the paired bases or adjoining sugar frames and check both strands. The optional carbon-bridge inspection distinguishes URX from its exomethylene control. [URX controls and remaining test](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

The six-entry public archive pilot found one short methyl bond that ordinary Phenix repaired and one fluorinated sugar whose density supported restraint review. Neither case established a diffraction advantage for adding a bespoke restraint. [Q14 pilot and proposed follow-up](cif-doctor-completion-queue.md#q14--recover-missing-challenges-and-calibrate-scientific-findings).

C629 carried the cold-acquired UY1 dictionary into the actual 42-residue model. At A:19 Phenix used the 2′-endo table with the internal O3′–P connection. All 37 active geometry checks passed. In that protected input the general bundle check stopped on the six inherited D:1 phosphate angle replacements. The two native reads verified their actual targets and weights. Formal-charge readback remains unavailable. C637–C640 subsequently covered ordinary selection of the fourth site and four-site refinement from a fresh molecular-replacement solution. [Whole-model evidence](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C628 closed the isolated-dictionary step for two differently attached methyl ethers. The ordinary dictionary builder recovered UY1’s false C1′–N1 bond in a new attempt. Phenix chose 3′-endo from source coordinates and 2′-endo from generated coordinates. For the independent N-linked control OMU, both starts selected 2′-endo. All four reads per component qualified. Both six-file snapshots reopened offline. The regenerated UY1 numerical file differed from the fitted dictionary only in its writing-time comment. SJO’s source says DNA linking and marks O1P as leaving, so it remains under review. [Q07 evidence and next step](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C627 tested what happens when the fourth residue receives its full internal-strand dictionary. Phenix stopped expecting a terminal OP3, read O3′ as a bridging oxygen and kept the methyl ether. The other 41 residues and all applied geometry targets were identical. After five matched diffraction cycles, all 860 returned coordinates, occupancies and B factors matched the earlier fit at output precision. This establishes that Cedar can describe the actual backbone chemistry without moving the model in this test. The OP2 protonation question remains with Q13. [Linked chemistry comparison](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

Fresh whole-sugar construction now writes the phosphate where Phenix looks for it in the PDB atom-name field. In a two-residue calibration, moving only two spaces in that label changed the sugar restraint choice from 2′-endo to 3′-endo at identical coordinates. None of the 450 eligible site/conformer observations we screened changed choice. Those include related models and repeated conformers. On the four-site seed, all 860 coordinates were identical after the correction. The older construction still reopens byte for byte. [Phosphate and sugar evidence](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C624 placed the fourth substitution, 2′-O-methylpseudouridine (UY1), at A:19 opposite adenine D:4. Cedar matched the two pairing atoms and the measured sugar–base twist. Phenix moved only the 21 atoms of UY1, clearing five contacts shorter than 2.2 Å while leaving 839 neighbors fixed. The two base-pair contacts ended at 3.00 and 2.88 Å. Both phosphate links remained 1.60–1.61 Å. Transferring the source sugar pose without matching the host twist left a 2.08 Å clash after the same minimization. This was the geometry-only control. Five diffraction cycles then retained all 22 UY1 bonds and its four sugar hands. The N3–N1 and O2–N6 pair contacts finished at 2.93 and 2.83 Å, and both phosphate links stayed near 1.61 Å. All 125 test reflections kept their assignments. Phenix chose the 2′-endo numerical table with the next phosphate present. In this direct four-site experiment we supplied the repaired dictionary and the host residue’s median starting B. Ordinary four-site PostMR still needs to make those choices and clear the initial sugar clash. [Fourth-site evidence and limits](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C623 checked the pairing edge for the C-linked UY1 site. The older NARestraints
recipe asked adenine to bind the oxygen on the sugar-facing side. On the same
84 deposited atoms from 6I1V, Phenix installed the old distance at 5.33 Å and
the corrected one at 2.94 Å. Ordinary U:A stayed at 2.90 Å. An offline source
graph check now detects that mistake even when every atom is renamed.
The assignment for UY1 transfers from measured PSU and B8H duplexes. [Upstream correction](https://github.com/vecchioni-lab/NARestraints/pull/8).

C620 examined the next two sites, SJO and UY1. The same source-order repair
caught two different false native bonds. Phenix then chose the same sugar pucker
from both SJO starting geometries, but different puckers from the two UY1 starts.
C621 verified both native choices and both literal coordinate starts. UY1’s
ring pseudorotation was 58.7° in the source and 63.2° in the generated seed.
These are isolated dictionaries. The linked model still needs the correct
attachment at the base and both real phosphate connections.

C618–C619 took 2MG, 5MC and 6MZ through ordinary checked PostMR. Starting
with no 6MZ dictionary, Phenix added an O4′–C2 bond absent from the source.
Cedar recorded the failed attempt and recovered in one fresh attempt using the
same source atoms in a different order. The prepared coordinates, observations,
five parameter files and four dictionaries matched the warm-cache run byte for
byte. In that run, five ordinary Phenix cycles kept the 26 ring bonds within
1.98 restraint widths, all twelve sugar hands and all 38 backbone links.
Rwork/Rfree were 0.2292/0.2338. Three of 50 pairing distances exceeded three
widths. The unmodified host supplied the diffraction data. Next examine the
2′-O-methyl sugars on this same eight-site design. Leave the OP2-state question
with Q13.

C617 moved the starting-B correction into ordinary Coot construction. It checks the
two base graphs for one methyl in place of a hydrogen, on carbon or nitrogen.
For 5MC, 2MG and 6MZ the returned atoms reproduced all 32 independently predicted
starting B values. A fresh two-site Phaser → Coot → ReadySet → AutoRefine run
gave 1.427 Å for 2MG N9–C4 and 1.366 Å for 5MC N3–C4 after five cycles.
All 16 ring bonds were within 1.26 restraint widths. The 38 backbone links and
eight sugar hands survived. Three of 50 pair contacts still require review.
Rwork/Rfree were 0.2287/0.2356 (earlier two-site run 0.2213/0.2360).
Fresh checked construction now saves its base-B decisions and rechecks them
from the raw Coot model, parent and dictionaries when the run is reopened.
The three-site run above extends that result to the third methylated base.

C614–C616 traced the stretched RNA rings to a construction choice. Coot set all
32 transported base atoms to B = 20 Å². The three original host bases had median
B values of 223–270 Å². With the original dictionaries and five ordinary Phenix
cycles, starting shared heavy atoms from the host B fields and each added methyl
carbon from its attachment atom kept all 26 ring bonds within two printed widths.
Rfree changed from 0.2652 to 0.2423. All twelve sugar hands and 38 backbone links
survived. Three of 50 pair contacts still exceed three widths. These are hypothetical
substitutions on the host crystal. The exact-component ring dictionary comparisons
are controls. C617 applied the proven starting-value rule in ordinary construction.
The independent OP2-state and remaining Q07 substitutions stay on the queue.

C590 isolated why the PDU at B:4 can leave its base plane during refinement.
On the same coordinates, diffraction observations, displacement and solvent state,
least squares pulled its methyl tip toward the ring plane and maximum likelihood
pulled it away. Both five-cycle controls and a direct scattering calculation agreed.
The chemical plane was active. These 4.19 Å data leave the individual carbon
unresolved. Keep the qualified parent and mark B:4 for review.
[Measurements and scope](backbone-chemistry.md#two-diffraction-scores-on-the-same-pdu-model).

C591 identified both neighboring partners at A:11 in the first ordinary mixed
round. One contact reaches the preceding sugar, the other the following O5′.
The second round retains the two ATL-atom overlap values. Its compact record
omits their opposite endpoints. The new optional printed-contact screen preserves
every qualifying pair. Use the prior observations when planning the independent
eight-residue challenge and retain explicit review where sugar or phosphorus
stereochemistry is unresolved. [Mixed-scaffold evidence and transfer criteria](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

The independent eight-substitution W-frame challenge is fixed. Its first three
sites are C:12 2MG, A:7 5MC and B:5 6MZ. Coot placed all three on correctly handed
ribose sugars. The six flanking bonds and original displacement values survived
construction. Removing internal OP3 required proof of both backbone links.
NARestraints 1.1.4 also corrects the C1′–C5 attachment for four pseudouridines.
[Pair design and earlier controls](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

ReadySet placed four handed sugar carbons under a tight plane in conventional 6MZ.
A matched one-cycle experiment reduced base rotation from 38.6° to 8.9° when only
its dictionary changed. Cedar now screens both recipes for this contradiction with
the source graph. The source-preserving eLBOW route needed a separate atom-order
recovery after it introduced a 5.779 Å bond. All 42 declared bonds survived recovery.

Using all three source-derived dictionaries, five cycles preserved all twelve sugar
hands and six neighboring links. Eight of 50 pair contacts lay beyond three restraint
widths after one cycle and one after five. The 2MG–C and 6MZ–T contacts reached
2.46 and 3.37 Å. The diffraction was measured on the original W-frame crystal.
[Native measurements](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

C611 carried the four independent isolated RNA reads (two with the ordinary Phenix
sugar pucker and two against the literal dictionary) into the linked model.
The native site-specific modification and pucker matched at all three sites. All
148 available checks passed. Phenix exposed no formal charges for the three sites.
The saved result reopened after relocation with the original run, installed workbook,
Phenix and local cache inaccessible.

C612–C613 took the actual ReadySet delivery through five native cycles. All three
sugars retained their hand. Two substitutions also completed the ordinary Phaser,
Coot, ReadySet and AutoRefine commands from a fresh run with qualified dictionaries.
Read the ring bonds before advancing the panel. The two-site fit stretched 2MG
N9–C4 and 5MC N3–C4 to 1.496 and 1.439 Å. The three-site coordinate-only fit
stretched them further to 1.611 and 1.573 Å. The targets were 1.388 and 1.352 Å.
6MZ N9–C4 reached 1.530 Å against 1.393 Å. One-cycle controls localized the large
stretch to the balance with diffraction. Dropping all external pair and stack terms
left it, while zero coordinate diffraction weight restored all three bonds to within
two restraint widths with the complete geometry. With the same full restraint set,
a lower positive weight reduced the three ring discrepancies to 0.9–2.9 widths in
five stock cycles. Rfree rose from 0.2652 to 0.2767. Test local chemical restraint
widths and neighboring geometry before recommending a global weight. The printed
widths were 0.024–0.031 Å for the three modified bonds and 0.006–0.008 Å for their
ordinary-base comparisons. The source
OP2 proton also reaches each linked phosphate dictionary. Reuse the Q13 state
check before changing it. A fresh three-site run still needs to select the
proven 6MZ recovery through ordinary preparation.
The C-linked base, distinct sugar bridges and specified sulfur side remain in Q07.
The catalogue-wide construction sweep follows in Q12. [Queue and scientific boundaries](cif-doctor-completion-queue.md#pipeline-position).

## What already works

- **Preparing and handing off a model.** Q04/Q05 closed on the explicit checked route. A
  normal campaign on the recorded control completed preparation, phasing and five
  refinement cycles, then reopened the chosen result after relocation. A separately
  qualified fallback can survive failed optional chemistry. Unknown or failed attempts
  retain their files and identity. [Acceptance and limits](cif-doctor-completion-queue.md#q04q05-acceptance-and-supported-boundary-at-c285).
- **Delivering modified chemistry.** Source-backed PDU and 5PC bond targets and neutral
  DF–adenine chemistry reached native refinement. Two five-cycle rounds used the known
  13-change scaffold, including ATL alongside the eight original pairs. Two close ATL
  contacts and site-dependent PDU/5PC geometry remain. The independent G:5PC C474
  measurements survive, but its final geometry/report no longer resolve at the original
  temporary location for a fresh C587 reading. Reuse its recorded evidence with that limit.
  [Mixed-scaffold requirements](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).
- **Crystal links and deposition.** On the tested 5W6W-derived PDU scaffold, both
  crossovers survived native restart with the original Free-R set. B:1 has P, OP1 and OP2
  and connects to B:7 through a crystal copy. D:1 terminal protection is a separate intent.
  A recut must carry the declared atoms and image into its new numbering. Independent sugar
  class, torsions and local density still matter even when the O3′–P length recovers. The
  deposition guide records what the wwPDB actually returned for the locked-DNA models and
  how to remeasure a reported outlier. [Backbone chemistry](backbone-chemistry.md#the-central-strand-in-the-5w6w-scaffold) · [OneDep checks](pdb-deposition.md).
- **Transfer beyond the original ligands.** Carry the FANA and mirror-sugar stereochemistry
  checks, locked-sugar junctions and connected PNA attachment rules into the ordinary
  route. Census coverage (599 distinct codes in 618 NARestraints rows) identifies the
  remaining work. Geometric survival on one member qualifies only the tested context. [Coverage and chemical-family gates](cif-doctor-completion-queue.md#chemistry-transfer-and-coverage-packages).

## Boundaries with Willow/Pine and Alder

Willow/Pine identifies the logical strand, the crystallographic copy and what changes when
the model is recut. Cedar verifies the component graph, the intended covalent versus
pairing interactions, and the forces and geometry at those endpoints. Alder declares the
metal site, its donors and protected atoms and the occupancy, displacement and
anomalous-scattering policy. When a site crosses those boundaries, carry the same chosen
parent, atom identities, image, dictionaries and Free-R assignments through ordinary
refinement and its returned model. Reuse the shared map sampling, checkpoint and Phenix
readers. Linden found that a newer base-restraint reader had stopped the older
phosphate workers from starting. C622 restored their exact bytes. A relocated
Cedar wheel emitted all ten worker bundles identically to the original source,
and 142 focused checks passed. Willow owns the resulting two-link trial. The
transferable handoff still needs an installed combined-source check. [Integration checks](cif-doctor-completion-queue.md#q16--final-integration-portability-and-retained-artifact-closure).

## Validation and release

The 7 December unfiltered regression at `70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6` passed 13,565 tests and 321 subtests against the NARestraints review wheel. Two opt-in native modules skipped. The [5LNA controls and validation](cif-doctor-completion-queue.md#native-hydrogen-bonds-angles-and-planes-in-5lna) record the exact builds and separate Phenix runs. With released NARestraints 1.1.4, the six-site runtime at `199f49d8` passed 13,551 tests and 321 subtests on 1 December. The six-site diffraction experiment used the reviewed 1.1.5 candidate for the UY1 pairing assignment. Independent integration trials ran the ordered sugar handoff on Pine and Willow and three registered-source checks on Alder. The branch overlaps identified on those trials were confined to documentation and one shared function docstring. [Six-site scientific evidence](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

For NASolve 0.2.0, the current release interfaces are indexed in the
[workflow guide](current-behavior.json). A retained metal-site checkpoint exposed
a distinction between an update to dictionary comparison and a change in
the NARestraints compiler. Keep the recorded assessor identity and the
compiler's workbook and software pins when reopening old work.
[Historical replay requirements](cif-doctor.md#reopening-older-checked-preparations).


C623 passed 223 focused checks with each of NARestraints 1.1.4 and the 1.1.5
candidate. Both new package distributions passed 57 tests after relocation.
Native Phenix read both restraint sets on identical deposited coordinates.

C620 passed 209 focused tests covering the native sugar checks and acquisition.
C621 passed 264 focused checks, ran four literal Phenix controls and replayed
both pairs after moving the evidence and blocking access to the original SDK.

C619 passed 172 focused outer-request, cache and ordinary-PostMR checks, followed
by 124 acquisition, retention and source-order checks. The two pytest selections
overlap. Native Phenix 2.2.1-6174 and Coot 1.3.3 completed cold preparation. Its
compact record reopened after relocation with the original inputs inaccessible.

C587's plane inspection passed 123 focused tests plus seven subtests. C589's AutoRefine
reporting passed 61 plus 52 subtests. Each set passed from source and from a relocated
installation. Four PDU logs and a separate FT–Hg log support the target reader. C588's
relocated full five-cycle replay reproduced the written coordinates, final geometry and all
140 recorded gradient evaluations for the combined case. These are distinct software and
native checks. C605 passed 323 focused tests covering qualification execution,
RNA pucker replay, acquisition, dictionary storage, binding and native usability.
The 6MZ pair of jobs also reopened identically after both directories moved and
their previous paths became inaccessible. Phenix 2.2.1-6174 executed the native
checks. C606 passed 149 focused tests plus seven subtests and ran a fresh
five-cycle linked Phenix comparison with the same input and Free-R assignments.

The post-release sulfur-link code at `10caadc7` passed the unfiltered Cedar suite
on Python 3.12.14 with 13,186 tests, 319 subtests and two optional native modules
skipped. The installed reader reproduced seven deposited-model reports after relocation.
C611 passed 419 focused acquisition and linked-chemistry tests and another 108
focused preparation and sugar tests. C612–C613 used native Phenix 2.2.1-6174,
Coot 1.3.3 and NARestraints 1.1.4. The trial used the original scaffold observations
and Free-R flags.

The 0.2.0 release brought the full Cedar history through Pine to main. Its two
ordinary Phenix restarts retained both crystal junctions. The next small
integration adds read-only sulfur-link inspection. Cedar's Q07 work continues
with the unselected D:4 trial and the four-site parent.
[Archived commands and receipts](history/README.md#november-26-cedar-roadmap-audit) ·
[CIF Doctor evidence ledger](cif-linked-native-registration-evidence.json).
