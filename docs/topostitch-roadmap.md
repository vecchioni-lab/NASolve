# TopoStitch and Pine completion roadmap

**Current audited work queue: 2026-12-21.** Generated from
[the machine-readable ledger](topostitch-roadmap.json); edit that ledger and run
`python scripts/audit_topostitch_roadmap.py --write`, then `--check`.
This is one queue with two linked tracks, not two competing implementations.
The [design](topostitch.md) owns semantics, the [handoff](development-handoff.md)
owns the current code/validation edge, and cited evidence owns scientific claims.
A recut changes representation; a bend changes the physical structure. Neither
operation authorizes a chemical nick or chemistry change.

**Current update: W614 — Inspect predicted sugar spans and gaps in the placed phosphorus markers before rebuilding.** Next: W615.

Use these numbers in human updates. Exact commits remain in the machine ledger;
earlier history is not renumbered. An update number does not close a scientific gate.

## Recent Willow updates

| Update | Work | Record |
| --- | --- | --- |
| W605 | Separate the placement and prediction checks on a second drawing | RECORDED |
| W606 | Distinguish time to first placement from time to checked chemistry | RECORDED |
| W607 | Check an L-DNA duplex built from ideal strands and inspect its released geometry | RECORDED |
| W608 | Check crossover paths separately from the sites they connect | RECORDED |
| W609 | Distinguish a screw repeat from a closed triangle by its lattice translation | RECORDED |
| W610 | Verify the installed cut comparison, teaching cases and open milestones | RECORDED |
| W611 | Measure working correlations by register and compare the next repair at equal cost | RECORDED |
| W612 | Carry Birch source reviews and family exclusions into explicit borrowing and campaign replay | RECORDED |
| W613 | Distinguish exact returns from paths through further crystal copies on a complete duplex rank | RECORDED |
| W614 | Inspect predicted sugar spans and gaps in the placed phosphorus markers before rebuilding | RECORDED |

## Finish lines

- **First explicit stitch:** One explicitly chosen canonical connection can be placed, locally qualified, compared against a matched refinement control and inspected as an immutable unselected child (S01, S03-S07). Final altered-arm end-to-end demonstration: pass the frozen geotest panel (B09), including X11_18 in P4_3 and X11_22, after the general geometry/refinement gates.
- **Campaign stitching:** Add qualified end inference and bounded campaign-local transfer/review (S02, S08), without repeated member prompts or silent promotion.
- **Pine ASU slicing:** A scientist can choose, preview and materialize a faithful ASU cut, prove physical/scattering invariance, preserve seam chemistry and complete the persistent graphical review/refine loop (P01-P06).

## Current order and audit discipline

**Immediate focus:** F02, S03, S04, S05, S06, S07, P01, P03, P04, P05.
The two tracks share F01/F02. Intact-duplex repair does not require finishing
the whole ASU editor; ASU slicing cannot be used to disguise a physical gap.
Prototype work may precede a dependency, but scientific closure cannot.

- **Stitch:** F01 → S01 → F02 → S03 → S04 → S05 → S06 → S07 → S02 → S08.
- **Pine:** F01 → F02 → P01 → P02 → P03 → P04 → P05 → P06.

Audit at every substantial checkpoint, not only at the end of a session:

1. Read this queue and the current handoff at session start; identify the job and its exact missing acceptance gate before coding.
2. At each substantial tested/pushed slice, native result, changed assumption, blocker or handoff, update delivered scope, evidence, status and next action together; rerun the roadmap audit.
3. A job closes only when every criterion is supported in the declared scope and dependencies are qualified for that same scope. Unit tests, optimizer convergence, native interpretation and scientific/human acceptance are distinct.
4. Keep partial/negative results and original caveats. Reopen a closed scope when new evidence contradicts it; record why rather than silently rewriting a pass.
5. Before a new helper or subsystem, check existing Pine, NARestraints, Cedar and campaign owners. Missing shared interfaces are a coordination task, not a reason to fork their machinery.
6. Do not advance sideways into deferred chemistry, providers or elaborate UI polish to avoid a failed physical gate. Keep failed/ambiguous/no-op outcomes legitimate.
7. Validate focused behavior and installation during development; complete integration/full regression, native/platform/relocation and human checks before a supported release or merge. Pushing experimental work does not authorize merging.
8. Keep scientific inputs/results local unless explicitly authorized for publication. Runtime artifacts use declared anchors and checksums; this roadmap grants no runtime permission.
9. Build an input-driven general method, not a fit to named benchmark structures or datasets. Keep fixture-specific identifiers/transforms in requests, and require independent structure/symmetry and forward/reverse controls before widening supported claims.
10. For an explicitly intended phosphate continuation, retaining atoms and activating a symmetry restraint are separate decisions. Investigator-reviewed unrestrained-edge fallback is legitimate when symmetry oxygen geometry fails; never silently remove atoms, invent another construct connection or treat an averaged ASU boundary as a chemical nick.
11. Keep current handoff/index concise: update the present decision and link existing exact evidence instead of appending another chronology. W289 baseline preserves prior text in Git. Availability on Willow is not a merged Pine/Cedar/Alder release.

**Status meanings:** SCOPED_COMPLETE closes only its stated supported scope;
PARTIAL records delivered work with open acceptance; OPEN has not met its gate;
DEFERRED is outside the current finish line. COMPLETE requires the full declared
gate. The audit script checks consistency and references, not scientific truth.

## Shared foundations

| Job | Laboratory outcome | Status | Depends on |
| --- | --- | --- | --- |
| [F01](#f01) | Bind the intended construct to exact model inputs | SCOPED_COMPLETE | — |
| [F02](#f02) | Prove which symmetry images are physically distinct | PARTIAL | F01 |

<a id="f01"></a>
### F01 — Bind the intended construct to exact model inputs

Keep logical sites, coordinate copies, chemistry intent and immutable source identity distinct.

**Delivered:** Existing Pine registration resolves explicit copies and logical sites; TopoStitch verifies model/manifest bytes and actual residue identities.

**Closure audit:**

- Explicit mapping survives renamed/split chains, numbering changes, partial copies and relocation without guessing missing sites.
- This closure covers backend identity plumbing only; authoritative live Scout wiring, symmetry cuts and automatic chemistry are excluded.

**Next action:** Reuse the existing registration and anchored-artifact APIs; reopen only for a demonstrated missing interface.
**Evidence:** [E_SOFTWARE](#e_software), [E_REGISTRATION](#e_registration).
**Last audit:** 2026-11-13, Linden, [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69); Backend implementation and documented evidence; no new scientific approval.

<a id="f02"></a>
### F02 — Prove which symmetry images are physically distinct

Give both tools exact atom/site image identity, including stabilizers, reciprocal operators and lattice translations.

**Delivered:** Metric-bounded periodic enumeration and exact reciprocal image records exist; physical orbit distinctness is still explicitly unvalidated. Optional selected present-atom orbit/overlap audit reports stabilizer observations, coincident source labels and uncertainty without merging identities; public 8D93 selected coordinates are distinct within that scope. Improving serialized fits repeat the exact selected-image coincidence audit; ambiguous moved candidates are withheld without re-searching partner indices. W47 binds exact forward/reciprocal incidence to fresh selected source/transformed atom audits. Periodic fitting requires one partner in that scope; screw/centering/translation and ambiguity controls pass. Complete molecular/global identity remains open. W50 extends the same bounded orbit engine to all present ATOM/HETATM records, retaining unregistered content and occupancy/identity ambiguity. Two exact public-derived sources have no coordinate-orbit coincidences; physical molecular identity remains open. W321 combines selected-end atom-orbit evidence and reciprocal incidence across one explicit multi-edge proposal. It detects cross-edge aliases without merging identities or accepting a connection; the no-connection alternative and uncertainty remain explicit. W536/W538 apply existing whole-image, reciprocal and complete-tip readers to all corrected-model P65/P61 returns; close label matchings remain distinct from usable physical interfaces. W539/W540 reuse whole rigid transport and actual P65 neighbour enumeration; manual/current nick differences and severe AF/carry overlaps remain explicit, without per-end fitting or physical adoption.

**Closure audit:**

- Qualify selected atom/site orbits and coincident/special-position cases; do not infer identity from endpoint centers or duplicate labels.
- Check nonorthogonal cells, screw/centering operations, self images, coordinates outside the cell and bounded failure; preserve uncertainty instead of merging ambiguous sites.

**Next action:** Bind any physical-equivalence claim to declared complete strand/atom identities and a reviewed mapping; selected coordinate coincidence alone cannot establish a molecular identity. Reuse the existing orbit engine and W321 joint incidence; do not add another symmetry implementation.
**Evidence:** [E_SOFTWARE](#e_software), [E_IMAGE_AUDIT](#e_image_audit), [E_POST_IMAGE](#e_post_image), [E_SINGLE_EDGE_CAPACITY](#e_single_edge_capacity), [E_PRESENT_MODEL_ORBITS](#e_present_model_orbits), [E_EXPLICIT_SCHEME_CAPACITY](#e_explicit_scheme_capacity), [E_899_CORRECTED_REMR](#e_899_corrected_remr), [E_899_MATCHED_SCREW_HANDS](#e_899_matched_screw_hands), [E_899_REFERENCE_DONOR_CARRY](#e_899_reference_donor_carry), [E_899_ARCHIVED_AF_MR](#e_899_archived_af_mr).
**Last audit:** 2026-12-11, Linden; independent geometry Hazel, [W540](https://github.com/vecchioni-lab/NASolve/commit/36394f0a63755a839ab010b4777a39ff891251fa); Exact donor/carry/AF source and target-image checks; no new symmetry implementation or global-capacity acceptance..

## Roadmap A — working sticky-end repair

| Job | Laboratory outcome | Status | Depends on |
| --- | --- | --- | --- |
| [S01](#s01) | Inspect explicitly declared duplex ends | SCOPED_COMPLETE | F01 |
| [S02](#s02) | Find eligible ends from design and damaged-model evidence | PARTIAL | F01, S01 |
| [S03](#s03) | Choose a defensible periodic connection scheme | PARTIAL | S01, F02 |
| [S04](#s04) | Place an intact duplex by bounded bending or straightening | PARTIAL | S03 |
| [S05](#s05) | Close and qualify the local atomic geometry | PARTIAL | S04 |
| [S06](#s06) | Demonstrate improvement against diffraction data | PARTIAL | S05 |
| [S07](#s07) | Expose one ordinary, inspectable repair trial | PARTIAL | S06 |
| [S08](#s08) | Run bounded opt-in campaigns and transfer schemes | OPEN | S02, S07 |

<a id="s01"></a>
### S01 — Inspect explicitly declared duplex ends

Describe existing ends and canonical pairing geometry without moving atoms or selecting a partner.

**Delivered:** Verified end frames, canonical NARestraints contact observations, strict manifests and explicit incomplete outcomes are implemented. W491: Pure signed frame-offset observer and24end benchmark readback; canonical-origin axes, plane tilt and raw phase remain distinct. W559 inspected χ, contacts and density at the same assigned crystal mates in 004 and both end trials.

**Closure audit:**

- Known explicit ends produce source-bound observations; missing atoms, free ends and unsupported chemistry remain visible.
- Closure is limited to the declared canonical PDB scope, not automatic end discovery or valid stereochemistry.

**Next action:** Reuse this inspector as the observation layer for all later trials.
**Evidence:** [E_SOFTWARE](#e_software), [E_END_MOTION_NETWORK_LIBRARY](#e_end_motion_network_library), [E_899_ANTI_EDGE](#e_899_anti_edge).
**Last audit:** 2026-12-14, Linden with Rowan and Hazel evidence, [W559](https://github.com/vecchioni-lab/NASolve/commit/0fcded27e86873715fc525e2501216b2adc9e785); W559 inspected χ, contacts and density at the same assigned crystal mates in 004 and both end trials..

<a id="s02"></a>
### S02 — Find eligible ends from design and damaged-model evidence

Reduce manual end declarations while retaining true nicks, protected junctions, uncertainty and user intent.

**Delivered:** Declared chemical routes/core pairs can produce logical ends and windows. NARestraints run-based recovery was reviewed but is not integrated. W556 tested map visibility at known changes. Both missed sites and unrelated peaks occurred. W566 ranks occupied P in two deposited maps, including a case with no −3σ flags. A 5′ OH supplies no P reading. W567 tracked the physical M115 phosphorus in 7U3O. It had the lowest signed signal in the deposit and in each of three full-band refits.

**Closure audit:**

- Reuse NARestraints geometric seeds and weak-pair run rescue through logical routes; preserve alternatives, gaps, missing coverage and explicit do-not-connect declarations.
- Validate intact and mangled models, repeated/single-base overhangs and false neighbors; a guessed pair list cannot silently become complete topology.
- Classify designed blunts from construct intent and observed coverage; allow one supported stacking pair and same-polarity contact without inferring covalent continuation.
- Opt-in Find and repair sticky ends starts from MR/initial-refinement and bounded design/sequence evidence, not deposited target endpoints; keep candidate registers, physical nicks, noncovalent association and explicit opt-out distinct.

**Next action:** Build a bounded evidence adapter after the explicit-placement physics is qualified; do not reimplement the guesser.
**Evidence:** [E_SOFTWARE](#e_software), [E_NAR_REVIEW](#e_nar_review), [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_899_CUT_DECISION](#e_899_cut_decision), [E_P1_REGISTER_EXERCISE](#e_p1_register_exercise), [E_A2T7_CENTRE_REGISTER](#e_a2t7_centre_register).
**Last audit:** 2026-12-14, Linden with independent arithmetic and Coot readback, [W567](https://github.com/vecchioni-lab/NASolve/commit/5d19f1b96ac3d0c81a4fd87acb7936f81c2e5d25); tracked the physical M115 phosphorus in 7U3O. It had the lowest signed signal in the deposit and in each of three full-band refits..

<a id="s03"></a>
### S03 — Choose a defensible periodic connection scheme

Identify which duplex ends should meet and in which image/register, with a no-connection alternative.

**Delivered:** Exact nearby images and factorized one-partner alternatives exist; no physical/global assignment is approved. Periodic fitting now returns IMAGE_IDENTITY_REVIEW_REQUIRED with zero solver calls for selected-coordinate coincidences or occupancy uncertainty; no connection is automatically selected. W47 binds exact forward/reciprocal incidence to fresh selected source/transformed atom audits. Periodic fitting requires one partner in that scope; screw/centering/translation and ambiguity controls pass. Complete molecular/global identity remains open. W177 records newly explicit investigator intent for FT B7 O3-prime to B1 P symmetry continuation. The current directed target-P operator is coordinate-derived -x+y,-x,z, reciprocal to the P-fixed view; C/D crossover remains tentative. No geometry, native angle/exclusion or molecular assignment qualification; D1 terminal intent is unchanged. W178 records investigator confirmation of FT C/D crossover conditional on A21, verified by Hazel in the exact current/PostMR/MR models. Both B7-to-B1 and C/D topology are now declared; residue/image realization remains source-derived and native-unqualified. New v2 intent supersedes prior tentativeness without rewriting historical receipts. W321 combines selected-end atom-orbit evidence and reciprocal incidence across one explicit multi-edge proposal. It detects cross-edge aliases without merging identities or accepting a connection; the no-connection alternative and uncertainty remain explicit. W420 binds a source-declared outer continuation to four paired residues and six exterior boundaries in the reference-guided target orbit; retains the central ring/all-open/three nick-phase hypotheses without chemical adoption. W488: Source-bound asymmetric sticky-end and symmetric finite-orbit comparison separates local repair, sampled rigid-cap reach failure and unresolved placement, without bending. W489: Six selectable physical ends per W488 case, native transparent figures and actual full-neighbour rotatable views; no inference of solved routing. W490: Independently verified nonduplicate measured/drawing stem-wing cuts, donor image and target-register gaps; no new search or chemical acceptance. W491: Existing self-image/matching/orbit owners exercised on4end cases; complete label coverage is not physical scheme acceptance. W560 reports complete external tip images or the reason a partner cannot be measured on the proposed track. W563 locates both physical endpoints of each strand crossing and preserves separate tests for junction movement and end contacts. W566 replayed the 7U3O centre assignments. 9ZYW needs repartition before either cyclic alternative can be built. W567 compared all three a2T7 strand assignments with 119 bonds in each writer. Changing the centre link retains a terminal phosphorus. W601 and W603 preserve distinct directed duplex labels, alternatives from each placement and a rotatable inspection of the two reciprocal steps. W611 adds an optional limit on working correlations, counts competing chemical labels and reports the extra cost of reaching a different register. W613 adds opt-in path inspection for three complete placed duplexes. Keep direct and later returns, translations and screws separate. Inspect both directions at each junction and the remaining steps before considering any repair. W614 lets a scientist project opposing sugars from a straight guide on each complete path. Keep the six predicted distances, phosphorus fit, missing markers, observed flanking chords and placed oxygen steps separate. Path order stays fixed. W614 lets an operator step both rails of each named drawing duplex and follow the returning copy. Check the two neighbouring views against the original and count repeated paths once. The ordinary order and cut writer are unchanged.

**Closure audit:**

- A selected edge has verified physical image identity, sequence/register/orientation and capacity; wrong, ambiguous, self-orbit and impossible cases stay distinct.
- Standalone use binds a concrete choice; opt-in inference freezes its scope and alternatives without creating undeclared covalent links.
- Freeze ranked scheme alternatives and an unconnected hypothesis. If a supported first guess fails after matched recovery, test lower-ranked eligible schemes within the declared budget; retain wrong-first, ambiguous and no-solution controls.
- Account for all design-required ends in one periodic scheme, including permitted self-image partners. A local connection cannot strand another required end; intended free/blunt ends remain explicit.

**Next action:** Confirm independent occupancy and joint origins before combining partial placements. Freeze an unseen family, linked spacings, direct and advancing images and an open control. Compare oxygen starts including ties with the full menu. Before seeing the answer, specify which duplexes may step together. Compare complete four- and six-phosphorus windows to reach on identical support. Track aliases and unassigned sites separately. Retain alternatives without usable markers. At equal actual repair counts and recorded time compare reach alone, two by reach plus a third by backbone direction, and a third revisiting occupied sites. Count distinct footprints, directed paths, intact three-corner matches and intervening duplexes separately. Keep the mixed DJ aliases and broken marker rails as controls. Check every intended step, chemical identity, packing and common working data after releasing temporary terms. Preserve original test flags and keep them outside selection. Use the W519 complete geometry-only assignment as one control, retaining alternatives and no connection. Generalize physical orbit capacity, including self-image incidence; the private W519 matching script assumes distinct end IDs. Require reviewed source/image/register before preparation; no automated scientific network selection is qualified.
**Evidence:** [E_SOFTWARE](#e_software), [E_IMAGE_AUDIT](#e_image_audit), [E_SINGLE_EDGE_CAPACITY](#e_single_edge_capacity), [E_FT_USER_CONTINUATION_INTENT](#e_ft_user_continuation_intent), [E_FT_CONFIRMED_CROSSOVER_INTENT](#e_ft_confirmed_crossover_intent), [E_PROCESSED_3LNA_V51_OBSERVATION](#e_processed_3lna_v51_observation), [E_EXPLICIT_SCHEME_CAPACITY](#e_explicit_scheme_capacity), [E_PERIODIC_BEND_CONTEXT](#e_periodic_bend_context), [E_3T18_FRAGMENT_OVERLAP](#e_3t18_fragment_overlap), [E_UNBENT_MR_END_ALIGNMENT](#e_unbent_mr_end_alignment), [E_END_NEIGHBOUR_VIEWS](#e_end_neighbour_views), [E_MEASURED_STEM_WING_SOURCE](#e_measured_stem_wing_source), [E_END_MOTION_NETWORK_LIBRARY](#e_end_motion_network_library), [E_DONOR_REGISTER_REPAIR_STICKY_SCOPE](#e_donor_register_repair_sticky_scope), [E_ORDINARY_DONOR_X_SEARCH](#e_ordinary_donor_x_search), [E_LITERAL_TARGET_X_SEARCH](#e_literal_target_x_search), [E_TARGET_END_NETWORK](#e_target_end_network), [E_PAIRED_PREPARATION_REPLAY](#e_paired_preparation_replay), [E_FIXED_SLOTS_CYCLIC_REPLAY](#e_fixed_slots_cyclic_replay), [E_CHECKED_SEED_JUNCTIONS](#e_checked_seed_junctions), [E_P1_REGISTER_EXERCISE](#e_p1_register_exercise), [E_A2T7_CENTRE_REGISTER](#e_a2t7_centre_register), [E_REGISTER_QUEUE](#e_register_queue), [E_REGISTER_TEACHING](#e_register_teaching), [E_REGISTER_BUDGET](#e_register_budget), [E_JUNCTION_PATH_INSPECTION](#e_junction_path_inspection), [E_PROJECTED_SUGAR_REACH](#e_projected_sugar_reach), [E_SELECTED_JUNCTION_AXES](#e_selected_junction_axes).
**Last audit:** 2026-12-21, Rowan, [W614](https://github.com/vecchioni-lab/NASolve/commit/8c4f968cd3a51d1fc1ae8688a0271ecef799d57e); Extended the W614 inspection to chosen drawing axes. Both 899 examples and legacy reports reopened from a moved installation test. The earlier equal-arm comparison retains Linden’s independent checks. Unequal-arm comparisons remain separate research evidence..

<a id="s04"></a>
### S04 — Place an intact duplex by bounded bending or straightening

Construct a chemically consistent usable duplex placement toward the chosen connection, retaining source identity and fixed boundaries, then hand strained geometry to existing anchored recovery tools.

**Delivered:** Source-bound six-parameter bend previews and explicit canonical paired windows exist. They preserve declared fixed atoms, identity/order and bounded output. Motion metrics distinguish centroid displacement, moving-region RMS and maximum atom motion; these are different measurements. Native controls demonstrate recovery in scoped canonical models, with separate noiseless and experimental-data evidence. Geometry, packing and diffraction outcomes remain mixed. Larger-displacement and collective warm-start diagnostics do not establish a general accepted end repair. Local receiving supports separately qualified six-atom, coupled-sugar and endpoint-base scopes. W297 released endpoint bases while holding their partners, improving pair tilt but leaving stacking/map tradeoffs. This is not qualification of whole paired-junction motion. W229 prevents automatic expansion of the current interior window; W231 distinguishes crossover connectivity from ordinary stacking. W291 already exposes declared window scope. Do not invent chemical overhangs, relax protected/route guards or add another window inspector. W325–W335 bind two paired duplex contexts and both crystal joins, then qualify a 73-mobile/789-fixed partition with rigid paired-base/C1 cores and 31 flexible backbone atoms. Exact native forces and local constraint analyses distinguish torsion progress from sugar strain; these are retained in the linked evidence, not repeated experiments. W334 constructs a +5-degree local epsilon seed but worsens donor sugar geometry. W336 supplies one feasible constrained return: epsilon gain survives and the donor angle recovers to 115.7 degrees, with lower total geometry target and all 12 sugar signs retained. It stops at 80 iterations, so no convergence, ordinary refinement or acceptance is claimed. The detailed earlier progression and numeric controls remain in the evidence entries below and the [preceding S04 ledger](https://github.com/vecchioni-lab/NASolve/blob/0c46c864a47f64eda785862060c3bddeeafa6753/docs/topostitch-roadmap.json). This summary changes navigation, not those scientific results or acceptance gates. W338 receives the exact finite return through existing manual REVIEW import; one fresh native interpretation retains all numerical proxy targets and both original image declarations. Original source/history and current selection stay unchanged; no recovery or adoption claim. W339 compares the finite return with an unchanged-parent control after equal ordinary three-cycle recovery. Both retain chemistry inventory and crystal connections; local geometry/R-value tradeoffs remain, with no demonstrated seed advantage or adoption. W340 fixes comparison regions before reading saved maps, then inspects both endpoint positions in each map. Direct Fourier controls distinguish tiny coordinate effects from interpolation and changed model-assisted maps; no new physical repair or automatic acceptance follows. W341 saved-state audit identifies conservative axis-box restrictions inside the existing Cartesian cap; exact-radius local-driver controls are the next arithmetic gate, not larger movement or chemical acceptance. W342 qualifies exact-radius arithmetic; W344 demonstrates one radius-feasible restored step with a fake objective while preserving rigid cores and the original physical cap after stage re-anchoring. No native recovery or chemical acceptance follows. W343 separately assesses the pinned Cedar merge without changing branches. W345 qualifies repeated fixed-direction fake steps and last-accepted retention after later failure, with actual final sugar/radius checks; it remains a numerical control, not a native optimizer. W349–W353 install explicit disjoint and carried-anchor attachment corrections with analytic pullbacks, stage/original movement caps and strict refusals. Source/installed289-test panels pass. W351/W352 distinguish numerically equivalent requests from fresh native scored receipts; no ordinary admission. W354–W358 qualify the carried map under both crystal connections, expose and repair changed-map sugar infeasibility, and derive one rank91 native-gradient-informed feasible step. Exact evidence entries retain all native/geometry counts, failed prior assumptions and no-acceptance limits. W359–W362 demonstrate one actual native descent step, preserve the last accepted native pose after the next restoration exhausts its budget, and diagnose/qualify checked-feasible return without relaxing physical gates. Exact native/requested representation and no-convergence limits remain in the evidence ledger. W363 completes5 bounded native recovery steps with fresh forces/replay:6174.5984→6173.0977, max extra movement0.004999 A. Original radius0.09899 A,epsilon/sugar,14 lengths,rigid/held sites and12 signs retained.21 gradients,162 cold checks,299 chemical-readback checks; no ordinary or diffraction acceptance. 31 new guards; source/relocated installed283 each; smoke165+8. W360 retains exact last state after recorded failure; W363 replays5 accepted steps in original Python3.11. Host-runtime mismatch remains explicit. No fresh native calls. One fresh installed-driver step exactly reproduces W363 first accepted parameters/points/native evaluation:6174.5984 to6174.2546.14 full gradients under20 cap;4 driver calls;76 cold checks. Both registered connections and original state restored. 10 new guards; source/installed293 each, smoke165+8,410 files match. W360/W363 saved moves fit0.001 A cap;0.0005 A refuses before trial score and retains exact prior state. No new native forces. 53 read-only checks reuse pinned A1310/A1320/W348/W351 and W362/W363/W365 evidence. Shared physical-metric algebra confirmed in existing records; 19/20 Alder request/scored arrays differ and its Cartesian gradient is mobile-only. Retain existing native/proposal owners; no runtime patch or new native/optimizer calls. One predeclared 0.005 A proposal passes unchanged geometry/source constraints and installed finite-step cap. Fresh native target 6174.5984 to 6173.1523 versus saved five-step 6173.0977; 96.4% of gain, 2 versus 10 candidate score/replay calls. 14 gradients, 81 cold and 299 chemical checks; original state restored, control not rerun. Saved W368 target decrease is dominated by bonds/chirality while angle cost rises 0.01113. Three inherited flexible sugar angles retain rank-three local response after preserving epsilon and donor sugar angle to first order; original per-atom reserve slack remains. 53 arithmetic and 54 cold checks, zero native/optimizer calls; finite repair untested. W370–W373 distinguish improved sugar angles from increased internal bond strain, qualify native refusal/restoration, and measure remaining angle freedom with all local bond lengths fixed to first order. Exact numeric evidence and private setup refusals remain in the numbered ledger; no accepted repair or ordinary refinement change. W374 retains about0.100-degree progress in each selected sugar angle with all99 local bond lengths fixed. W375 reduces the earlier cost tradeoff to+0.005922 native target units but still refuses; W368 remains exact. Native/chemical/restoration evidence is scoped, not ordinary acceptance. W376–W378 qualify one native-guided step that retains local bond lengths and selected-angle progress while lowering full native target1.54839. Actual accepted-state audit regression and complete restoration are separate from W377 partial evidence. No ordinary or diffraction acceptance. W379–W380 qualify a private current-state proposal and its live native caller on a second accepted input. Two accepted steps retain99 local lengths and~0.20-degree selected angle progress,total native target−2.78939. Longer trajectory parked; no ordinary or diffraction acceptance. W384 privately captures packing at the actual refused W375 trial: all8,069 directed kernels, exact full scored-gradient/coordinate binding,16 native gradients within cap20 and complete retained/original-state restoration. No runtime promotion or packing threshold. W385 private callable reproduces three saved local-chemistry reports exactly:99 bonds,160 angles,16 chiralities,eight planes;119 checks,including a deliberate local-bond refusal and cumulative/per-step distinction. No live composition or new native calls. W386 invokes W385 local chemistry before initial/trial scoring and W384 packing at the actual trial on the unchanged W380 control.16 full native gradients,101 cold checks,exact prior scores/coordinates and complete local replay;explicit REVIEW_REQUIRED stop,no automatic resume. W390 separately recovers a complete canonical nine-pair backbone while holding all base cores and the first pair. All16 links,54 sugar signs and the27.29degree end-normal turn survive; an inherited held glycosidic outlier remains. No periodic/diffraction or mobile-base qualification. W391 installs opt-in endpoint/summed pair-normal and origin-chord turn measurements in the existing helical reader. Continuous-step and orientation checks refuse unsupported summaries; default reports are unchanged. This measures retained bending rather than constructing or approving it. W392 releases interior bases in a matched complete canonical nine-pair control:40 held atoms fix the first pair and distal C1prime positions,323 move. Both arms recover all16 joins; the pair/stack bundle retains a28.42degree end-normal bend with31.49degree summed turning, against ordinary27.85/52.90degrees. Pair/stack and packing tradeoffs remain; no diffraction or general acceptance. W394 infers a private frame-bend proposal from explicit distal sugar targets; W395 recovers one second-plane canonical duplex with16joins and54sugar hands retained. This is a restricted, artificial-endpoint geometry control, not general junction closure or density-supported motion. W396 independently binds physical strand edges to three complete crystal-image copies, distinguishing six missing intended crossings from six wrong short partners and the real central nick. This defines missing junction-request authority; it does not implement closure or qualify native bonds. W398 qualifies one local recovery inside the W395 retained bend: six connector atoms repair a deliberately opened known A8→A9 link from2.607 to1.606A while all357 context atoms stay fixed. Both sugar attachments and local phosphate angles recover. This is not new partner inference or coupled-junction closure. W399 binds a complete reference-supplied distal pair, not only two C1prime targets, and recovers the287-atom interior while76end atoms stay fixed. Both distal joins reach1.607A with adjoining native-angle readback; full source, partner, chemistry and movement-cap checks remain explicit. This is an isolated canonical geometry control, not design-derived or periodic assembly. W400 binds the real drawing-declared G10→G11 crossover in the current P1 model without reapplying historical C3 images. Both paired contexts and all six exterior physical/stack obligations are retained; correct backbone length coexists with separated/compressed base-pair contacts. This is read-only identity/geometry intake, not an ordinary duplex step or movement permission. W401 tests the actual four-residue crossover context under all compiled pair/stack forces. The bounded native trial retains the backbone and all sugar signs but worsens both pairs and an adjoining sugar bond. The lower total target cannot qualify recovery; the original and refused coordinates remain immutable. W402 finds first-order directions that improve all five intended contacts under the unchanged W401 mask and bond-length tangent, including a predicted downhill direction. A minimum-motion distance correction alone incurs opposing angle costs. This is a saved-force diagnostic, not finite chemical recovery or proof that the original scope is sufficient. W403 binds four separate rigid base/C1 cores and34 flexible atoms through existing owners. First-order pair improvement remains available with angle/plane controls. Finite probes reveal two-sided interval overshoot at near-ideal angles; small deviations are not alarming chemistry. Native finite acceptance is not yet qualified. W404 maps existing canonical outer references onto saved finite probes and records separate technical-entry, anchored geometry-recovery and post-diffraction acceptance stages. Temporary strain is not itself failed construction; no new refinement gate or runtime integration is implemented. W405 moves a finite constructed pair placement into one existing-native geometry cycle with42 temporary base+C1 anchors and34 flexible atoms. Physical links, source sugar signs and original cap survive; local strain increases as nonbonded contacts improve. Technical handoff is observed, not clean recovery or an end-to-end AutoRefine feature. W407 releases16 neighbouring C8/B26 sugar/phosphate atoms under the same starting state, native forces, cap and budget. Some G10 strain decreases but C8 strain rises. This isolates a receiving-mask effect with bases held; no clean chemical or diffraction adoption. W408 isolates C1-only anchoring under matched recovery: the stretched pair responds, but sugar strain persists. Eight declared local stacks are typed separately from two crossovers, whose large frame turns are not stacking failures. Native work parks without an automatic mask/cap/recovery sweep. W409 binds the frozen locked assembly and installed motion owners; no finite motion authority. Corrected GUI boundary retains delivered child/history inspection and the open human interaction gate. W418 maps 3GBI→7R96 and retains an approximate 31.6 degree reference-guided full-ASU bend, its original exact-endpoint refusal, all 855 atoms/126 sugar hands, fixed image-contact measurements and a checked viewer. Chemistry/diffraction and central-nick phase remain open. W420 binds a source-declared outer continuation to four paired residues and six exterior boundaries in the reference-guided target orbit; retains the central ring/all-open/three nick-phase hypotheses without chemical adoption. W421–W423 bind the outer periodic context to four agreeing native links and compare six-atom versus22-atom endpoint recovery with every base held. Sugar breathing improves the two exterior links; remaining local strain and finite-iteration limitations stay explicit. W424/W425 show available saved-force descent and finite recovery after a same-mask restart: one donor angle and both attachments improve, neighbouring donor angle worsens. Original movement references, all held bases and native state remain protected; not converged chemistry. W426 uses one declared longer same-mask recovery. It reaches an unscored 2.033 Å OP2 proposal against the unchanged 2 Å cap after 61 accepted steps. The retained state brings one donor angle to 109.8 degrees but leaves the neighbouring angle and attachments strained. This is a guard-limited refusal with a checked last accepted state, not convergence or adoption. W427 finds a small unscored negative-gradient move feasible within both original caps, but does not reconstruct the unavailable W426 rejected vector. The prior mixed rigid/flexible step helper refuses the pure Cartesian mask; a native atomic feasible-step adapter is a real integration gap. No native score, coordinate export or cap relaxation. W428 qualifies a private explicit atomic receiving helper on eight controls and one native observation. The feasible 0.01 Å probe increases the actual target by 2.15 despite a predicted decrease of 9.06; it is refused, no model exported, and both original caps/prior states survive. This is not a line search or installed optimizer. W429 accepts the first predeclared half-step under unchanged caps: actual target decreases 1.72, all three derivative audits pass and written target also improves. The remainder scales approximately quadratically against W428. Only one local step is established; chemistry remains strained and the review PDB is unselected. W430 qualifies repeated atomic accepted-state retention with eight controls and three actual native advances under original caps. Target decreases 3.05, but small net movement and reversing gradients expose slow zigzagging; chemical strain and ordinary adoption remain open. W431 observes the complete first native request from W430 saved forces and distinguishes it from an externally shortened point. Both fit original caps, but native line-search history cannot silently follow substituted coordinates; no candidate was scored. W432 closes malformed-return retention in the versioned private atomic consumer. Ten tests/14 malformed subcases pass; old/new results exactly reproduce twelve saved W430 callbacks. No native rerun or change to scientific results. W433 binds a complete actual native failed request to its receipt and qualifies a separate shorter analytic step after native return. W434 then uses the unchanged native caller for five molecular advances: target−7.66, all original caps/derivative checks intact, but residual donor/sugar strain and iteration limitation remain. W435–W437 establish one finite local chemical repair route under original bounds. A0.94-degree donor-angle improvement lowers full/written native targets; the larger uphill point remains refused. Current-length tangency is diagnostic only; residual strain and ordinary diffraction/adoption gates remain. W438 qualifies one captured-target finite direction without freezing strained bond lengths. Both local defects improve slightly and actual native decrease matches prediction. This is not material recovery or an adopted repeated-step strategy. W439-W440 compare seven interior profiles and recover the zero/late siblings with100 backbone atoms mobile. Small work-data preference survives matched recovery; bases, C1 sites and junction endpoints held. This is a search result, not independent validation or a density-aware solution. W441/W442 qualify fresh combined native chemistry and release205interior atoms in two matched100iteration recoveries. Endpoint frame relation and12local joins survive; local turning smooths but working CC drops in both. Some contacts/stack spacing remain strained, so further geometry alone is not the selected next gate. W443 identifies the exact next receiver/context boundary from existing owners; no native run or public scope expansion. Registered endpoint masks and existing Free-inclusive display maps cannot silently qualify the205-atom interior data search. W444 qualifies the actual work-only native gradient on both saved models; W445 verifies a late-profile common-descent direction and retains the finite strain and PDB-rounding refusal. No infinitesimal gain is promoted as material repair. W446 compares one identical staged bend under geometry-only and fixed work-coupled flexible recovery. Component scores before/after writing, local chemistry, held identities, original limits and stopping are retained. This is a private diagnostic, not ordinary admission. W447 gives the other W442 sibling the identical W446 work-coupled treatment, retains both source identities and reports the score/chemical comparison without repeating the earlier trajectory. W448 qualifies three work-only unweighted residual maps and a fixed-source all14phosphate readback. Signed coefficients, native scale, original Free exclusion and independent Fourier sampling pass; no calibrated density trigger or movement is implied. W449 holds every atom fixed and fits only native overall scaling:11/14phosphate signs change. This establishes conditioning as a necessary map-context check for the present model, without selecting a bend or calibrating a trigger. W450 compares both saved recovery siblings under the same frozen source tensor and scalar. Both molecular gains persist, but their return scores are nearly tied; this does not select a bend profile. W451 qualifies the existing installed schema-3 owner as a relocatable scientist replay: exact seven-proposal control plus seven proposals from a recovered source, with original movement limits and unknown physical ends retained. No new automatic choice or refinement. W452 adds optional fixed-width interior enumeration with explicit movable/fixed pairs, preserving route/protection boundaries. Three real alternatives pass the existing installed preview and inherited caps; no automatic density choice. W453 receives all three installed located proposals plus the unchanged parent on one frozen full work scale. Raw alternatives score slightly worse; none is selected or rejected before matched recovery. W454–W457 severe ideal31→3T18 pilot retains a30deg bend and work gain after matched fixed-base backbone recovery, but retrospective crystal-frame readback refuses the tested labelled placement; no scientific milestone closure. W462–W463 demonstrate terminal reach with held junctions, then retain all five bend fractions and show why neighbour packing and base orientation must enter receiving before isolated recovery. W475-W476 preserve a within-cap two-phosphate construction and one over-cap native recovery. The separate matched ordinary return retains enclosures/all179 links and improves local exceptions, without resolving placement or all sugar/pair geometry. W477-W479 qualify complementary physical coverage and preserve a disconnected joint MR return, installed chain-label refusal and native search-order boundary; no new assembly or bend accepted. W480 qualifies the known-partial coordinate route with a synthetic control, then retains eight disconnected experimental cores and the separate atomic-B limitation. No core is adopted. W481: Four source-measured local paired-step controls from refine018 preserve original typed sequences/pairs and fixed exterior; all fail packing/closure/enclosure.183-309 internal contacts, maximum links6.24-8.65A. Best squared work residual improves.21865->.20665 while absolute residual worsens.46253->.47211.13689 independent checks; no native recovery/model selection. W482: Held-terminal interior candidate improves squared work score only; exact zero, all179 enclosures and no screened contacts retained. Net terminal turn invariant.10699 checks. W483: Fixed-crossing terminal candidate improves both work residuals, all179 enclosures/orders and zero screened contacts retained. Net chord+0.726deg, pair-normal-3.664deg; separate descriptors.11363 checks. W484: Twenty sequence-exact measured pairs versus matched drawing,820atoms each;four actual work-only ranks each; measuredrank2 agrees withW459rank3 at2.45A sugar RMS.120/186sites,all six crossovers incomplete;source3.956A gap retained.10696checks. W485: Target-sequenced measured arm:14Coot base rebuilds,1265matched atoms,676backbone atoms held. One actual search,4ranks; leading5.23/2.41A crossings but63between-arm clashes and15stretched physical links.28076checks; no adoption. W486: Nine held-sugar grafts fail a necessary span bound. Actual native default admits334/358 links; private graph-audited6.08A recognition admits358 bonds,1432angles,1074torsions with no extra covalence. Zero optimization. W487: One full-periodic fixed-base200-iteration cycle closes358 bonds and clears132 screened contacts; written4.448A exceeds declared3.83A allowance. All558 single-molecule sugar signs survive, but3P enclosures and6named orders fail. No adoption. W488: Source-bound asymmetric sticky-end and symmetric finite-orbit comparison separates local repair, sampled rigid-cap reach failure and unresolved placement, without bending. W492: Full119-link889 periodic local native receiving and capped decluttering; closure/stacking not accepted. W493: Four source-bound relative stack terms and exact common-image graph/coordinate round trip; no new native optimization. W494/495: Source-cap/core and independent-pair fits retain all12refused alternatives; no eligible seed inside original movement scope. W496: One matched four-stack native recovery retains slight stack/packing improvement and the original movement-cap refusal; no closure or selected model. W497: A separately scoped paired-cap construction and54-atom fixed-base cleanup retain paired geometry, partial attachment repair and complete periodic chemical readback; original and stage bounds both survive with a preserved refusal. W498: Actual captured direction admits a shorter finite point under both old bounds, but retains a donor sugar tradeoff; no native score or adopted step. W499: Matched mobile-base cap cleanup preserves pairing, enclosure and hands but retains donor sugar strain and a movement-cap stop. All original controls remain; no diffraction/adoption. W500 records native donor targets and local force tradeoffs under unchanged envelopes; no further trajectory or arm-motion claim. W501: Damping yields finite donor-angle motion but fails the joint attachment criterion; no new native score or cap change. W502: One actually scored constrained local step improves angle/attachments and119link range with preserved caps/neighbours; exact accepted-variable authority and original replay refusal recorded. W503: Matched saved889 models preserve fixed-parent-scale work agreement; final local chemical step ties cleanup, with all original test observations excluded. W504: Seven899 paired-cap fits preserve other ends but collide with held paired context; a distinct original-end flexible control remains possible. W505: Original899 end accommodation improves planes and packing but remains open at its unchanged source cap; finite retained and refused states are separate. W529: explicit canonical paired-template preparation and frozen inspectable alternatives; saved899/3T18 replay and semantic refusal controls, not general native recovery. W541 closes the explicit input-authoring gap: installed example/request commands freeze caller-reviewed source, template, crystal images, real ends and bounds for the unchanged paired constructor. Independent command-only relocation and refusal checks pass; scientific acceptance remains separate. W555 placed three drawing-derived arms. Reassigning fixed sites did not recover a continuous triangle. W561 measures 31 positional pairs but only 12 complete sugar-frame matches on the bent 899 control.

**Closure audit:**

- Known-answer straight-to-curved, bent-to-straight and changed-direction cases recover within predeclared scope; healthy controls do not receive unjustified changes.
- Qualify whole-pair window expansion, nonuniform curvature and finite failure without crossing protected junctions. A fixed taper is initialization, not measured conformation.
- Qualify coupled bending/elongation, step twist/rise and strand-specific sugar-phosphate relaxation, including fixed-window boundaries; rigid-base preview motion alone is insufficient.
- Internal helix recovery explicitly compares neighbouring base-plane orientation, spacing, lateral offset/overlap and twist before deformation, after placement and after restrained recovery, including fixed-flank transitions. Within-pair coplanarity and between-pair stacking remain distinct; allow supported curvature/nonuniform twist rather than enforcing universal parallelism. Connectivity, sugar-sign retention and R factors alone do not close this gate. Investigator emphasis2026-11-22; planning only, reuse existing frame/geometry owners.
- Distinguish construction success, technical refinement readiness and post-recovery scientific acceptance. A consistent strained proposal may enter existing NASolve/Phenix recovery with explicit bend-preserving anchors; no requirement to improve every pair or angle before refinement. Preserve hard identity/chemistry/cap/native-binding guards and evaluate final recovery separately.

**Next action:** Test weak C1′ and glycosidic direction guides derived independently of the reference. Rebuild sugars and bridges. Keep the paired cores and test new junction boundaries against all intended links and neighbouring copies. Use a straight sibling for each prespecified shape. Review W525 private prepare→inspect receiver for eventual installed integration. Preserve explicit source/chemistry/image/window authority, global held/write exclusion and the 899/3T18 positive/negative replays. Broader self-image incidence, arbitrary modified chemistry and real variable-size windows need their own controls; native recovery and density-driven choice are separate.
**Evidence:** [E_SOFTWARE](#e_software), [E_NATIVE_8D93](#e_native_8d93), [E_TIGHTER_NATIVE](#e_tighter_native), [E_EXTENDED_BACKBONE](#e_extended_backbone), [E_COARSE_NATIVE_DERIVATIVES](#e_coarse_native_derivatives), [E_BOUNDED_NATIVE_MOTION](#e_bounded_native_motion), [E_MATCHED_COARSE_TRIALS](#e_matched_coarse_trials), [E_SAVED_BEND_MOTION](#e_saved_bend_motion), [E_COARSE_RESOLUTION](#e_coarse_resolution), [E_ATOMIC_DIAGNOSTIC_START](#e_atomic_diagnostic_start), [E_MATCHED_ATOMIC_STARTS](#e_matched_atomic_starts), [E_LIVE_NONBONDED_CONTRACT](#e_live_nonbonded_contract), [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_PIVOT_ROTATION](#e_pivot_rotation), [E_GUARD_INTEGRATION_PREP](#e_guard_integration_prep), [E_LIVE_POLICY_CONSUMER](#e_live_policy_consumer), [E_GUARDED_CAPTURED_WORKER](#e_guarded_captured_worker), [E_CAPTURED_DIAGNOSTIC_START](#e_captured_diagnostic_start), [E_FULL_WINDOW_NATIVE_CONTROL](#e_full_window_native_control), [E_C338_INSTALLED_COMPOSITION](#e_c338_installed_composition), [E_SOURCE_DISPLACED_NATIVE](#e_source_displaced_native), [E_SEPARATE_SCREENING_NORMALIZATION](#e_separate_screening_normalization), [E_MATCHING_BACKBONE_RECOVERY](#e_matching_backbone_recovery), [E_REFERENCE_SEQUENCE_ADJACENCY](#e_reference_sequence_adjacency), [E_INDEPENDENT_OPPOSITE_RECOVERY](#e_independent_opposite_recovery), [E_EXPERIMENTAL_BACKBONE_TRADEOFF](#e_experimental_backbone_tradeoff), [E_LARGER_DECLARED_LINKS](#e_larger_declared_links), [E_LARGER_RECOVERY_WINDOW](#e_larger_recovery_window), [E_PARENT_GEOMETRY_TRANSPORT](#e_parent_geometry_transport), [E_CLUSTER_ACCOMMODATION_PLAN](#e_cluster_accommodation_plan), [E_PARENT_PREPARATION_RECOVERY](#e_parent_preparation_recovery), [E_EXISTING_COORDINATE_ADMISSION](#e_existing_coordinate_admission), [E_SAVED_PARENT_BINDING](#e_saved_parent_binding), [E_LIVE_PARENT_TOPOLOGY](#e_live_parent_topology), [E_CHECKPOINT_MOTION_BINDING](#e_checkpoint_motion_binding), [E_EXECUTION_MOTION_BINDING](#e_execution_motion_binding), [E_PRIVATE_WHOLE_CONTEXT_JOIN](#e_private_whole_context_join), [E_MAINTAINED_FIXED_PARENT_CAPTURE](#e_maintained_fixed_parent_capture), [E_ORDINARY_PREPARATION_AVAILABILITY](#e_ordinary_preparation_availability), [E_SOURCE_LITERAL_PRODUCER_BOUNDARY](#e_source_literal_producer_boundary), [E_ORIGINAL_LITERAL_NATIVE_PRODUCER](#e_original_literal_native_producer), [E_TYPED_NATIVE_READER_CONTROLS](#e_typed_native_reader_controls), [E_READYSET_NAMED_REQUEST_COMPARISON](#e_readyset_named_request_comparison), [E_ORDINARY_CONTROL_OWNER_BOUNDARY](#e_ordinary_control_owner_boundary), [E_SIBLING_PLANE_NEIGHBORHOOD](#e_sibling_plane_neighborhood), [E_CAPTURED_CONTROL_ORDINARY_HANDOFF](#e_captured_control_ordinary_handoff), [E_CANONICAL_ORDINARY_ROOT_REPLAY](#e_canonical_ordinary_root_replay), [E_ORDINARY_NATIVE_WINDOW_SUPPORT](#e_ordinary_native_window_support), [E_CANONICAL_WINDOW_GEOMETRY_BASELINE](#e_canonical_window_geometry_baseline), [ordinary_source_context_w190](#ordinary_source_context_w190), [E_PAIRED_PHOSPHATE_SPANS](#e_paired_phosphate_spans), [E_SIMPLE_TWIST_REFERENCE](#e_simple_twist_reference), [E_CANONICAL_SIMPLE_TWIST](#e_canonical_simple_twist), [E_NAMED_HELIX_STATE_COMPARISON](#e_named_helix_state_comparison), [E_DECLARED_REGIONAL_TWIST_SUMMARY](#e_declared_regional_twist_summary), [E_INTERIOR_PAIRED_PREVIEW](#e_interior_paired_preview), [E_FIXED_FRAME_NATIVE_RECOVERY](#e_fixed_frame_native_recovery), [E_NATIVE_ENDPOINT_HANDOFF](#e_native_endpoint_handoff), [E_LIVE_PREPARATION_HANDOFF](#e_live_preparation_handoff), [E_MAINTAINED_NATIVE_PREPARATION](#e_maintained_native_preparation), [E_PARENT_EXECUTION_CONTRACT](#e_parent_execution_contract), [E_TYPED_LIVE_COLLECTOR](#e_typed_live_collector), [E_TYPED_PREPARATION_INPUT_BINDING](#e_typed_preparation_input_binding), [E_NATIVE_PARENT_SERVICE_COMPOSITION](#e_native_parent_service_composition), [E_SOURCE_CHEMISTRY_TRANSFER](#e_source_chemistry_transfer), [E_ORIGINAL_NATIVE_OBSERVATION_BINDING](#e_original_native_observation_binding), [E_LARGE_FIXED_FLANK_RECOVERY](#e_large_fixed_flank_recovery), [E_MAINTAINED_PARENT_BUILDER](#e_maintained_parent_builder), [E_LOCAL_TORSIONAL_DIAGNOSIS](#e_local_torsional_diagnosis), [E_INTRINSIC_LOCAL_ALTERNATIVES](#e_intrinsic_local_alternatives), [E_LOCAL_SEEDED_RECOVERY](#e_local_seeded_recovery), [E_ORDINARY_BINDING_TRACE](#e_ordinary_binding_trace), [E_REAL_CANONICAL_PARENT](#e_real_canonical_parent), [E_DICTIONARY_PARENT_BINDING](#e_dictionary_parent_binding), [E_LOCAL_PROPOSAL_CONSUMER](#e_local_proposal_consumer), [E_MAINTAINED_LOCAL_RECOVERY](#e_maintained_local_recovery), [E_EXPLICIT_DISPLACEMENT_METRICS](#e_explicit_displacement_metrics), [E_CENTROID_STRESS_FAILURE](#e_centroid_stress_failure), [E_COLLECTIVE_PATH](#e_collective_path), [E_CORRECTED_FORCE_READBACK](#e_corrected_force_readback), [E_LIVE_COLLECTIVE_FORCES](#e_live_collective_forces), [E_COLLECTIVE_WARMSTART](#e_collective_warmstart), [E_STAGED_RECOVERY](#e_staged_recovery), [E_CENTROID_PATH_BOUND](#e_centroid_path_bound), [E_NATIVE_COLLECTIVE_TRIAL](#e_native_collective_trial), [E_CORE_DISPLACEMENT_SUBSET](#e_core_displacement_subset), [E_WIDER_WINDOW_SCOPE](#e_wider_window_scope), [E_INTERNAL_STACKING_PLACEMENT](#e_internal_stacking_placement), [E_CROSSOVER_WINDOW_CONTEXT](#e_crossover_window_context), [E_NARROW_BACKBONE_SCOPE](#e_narrow_backbone_scope), [E_STACKING_COMPARISON](#e_stacking_comparison), [E_NARROW_BACKBONE_DONOR_GRAFT](#e_narrow_backbone_donor_graft), [E_NARROW_BACKBONE_NATIVE_CLOSURE](#e_narrow_backbone_native_closure), [E_REGISTERED_PHOSPHATE_ENTRY](#e_registered_phosphate_entry), [E_SEEDED_RECEIVING_WEIGHT_AUDIT](#e_seeded_receiving_weight_audit), [E_MATCHED_COORDINATE_WEIGHT_RECOVERY](#e_matched_coordinate_weight_recovery), [E_ENDPOINT_DENSITY_BOUNDARY](#e_endpoint_density_boundary), [E_WINDOW_SCOPE_INSPECTION](#e_window_scope_inspection), [E_COUPLED_SUGAR_SCOPE](#e_coupled_sugar_scope), [E_COUPLED_NATIVE_RUNTIME](#e_coupled_native_runtime), [E_EXPLICIT_NATIVE_FRAME](#e_explicit_native_frame), [E_COUPLED_SUGAR_INSTALLED_RECOVERY](#e_coupled_sugar_installed_recovery), [E_ENDPOINT_BASE_INSTALLED_RECOVERY](#e_endpoint_base_installed_recovery), [E_CROSSOVER_DUPLEX_CONTEXT](#e_crossover_duplex_context), [E_PAIRED_JUNCTION_OWNERSHIP](#e_paired_junction_ownership), [E_PAIRED_CHILD_NATIVE_CONTEXT](#e_paired_child_native_context), [E_PAIRED_AXIS_RESPONSE](#e_paired_axis_response), [E_SAVED_PAIRED_GRADIENT](#e_saved_paired_gradient), [E_COUPLED_PAIR_DERIVATIVES](#e_coupled_pair_derivatives), [E_FOUR_RESIDUE_ACCOMMODATION](#e_four_residue_accommodation), [E_PARTITIONED_MOTION_ARITHMETIC](#e_partitioned_motion_arithmetic), [E_PARTITIONED_NATIVE_DERIVATIVES](#e_partitioned_native_derivatives), [E_LOCAL_ACCOMMODATION_TANGENT](#e_local_accommodation_tangent), [E_FINITE_TORSION_CONTINUATION](#e_finite_torsion_continuation), [E_FIXED_EPSILON_RECOVERY_DIRECTION](#e_fixed_epsilon_recovery_direction), [E_CONSTRAINED_LOCAL_RECOVERY](#e_constrained_local_recovery), [E_MANUAL_RECOVERY_RECEIVING](#e_manual_recovery_receiving), [E_MATCHED_ORDINARY_LOCAL_RETURN](#e_matched_ordinary_local_return), [E_MATCHED_ENDPOINT_FIXED_MAPS](#e_matched_endpoint_fixed_maps), [E_SAVED_PARAMETER_BOUND_AUDIT](#e_saved_parameter_bound_audit), [E_LOCAL_EXACT_RADIUS_CONTROLS](#e_local_exact_radius_controls), [E_ISOLATED_CEDAR_MERGE_ASSESSMENT](#e_isolated_cedar_merge_assessment), [E_LOCAL_MIXED_FEASIBLE_STEP](#e_local_mixed_feasible_step), [E_REPEATED_FEASIBLE_STEP_RETENTION](#e_repeated_feasible_step_retention), [E_NATIVE_WITNESS_CONSUMER](#e_native_witness_consumer), [E_PRIVATE_MOTION_PACKAGE_SEAM](#e_private_motion_package_seam), [E_BOUNDED_ITERATIVE_NATIVE_CONSUMER](#e_bounded_iterative_native_consumer), [E_INSTALLED_DISJOINT_JOIN_RETRACTION](#e_installed_disjoint_join_retraction), [E_ORIGINAL_BOUND_JOIN_COMPOSITION](#e_original_bound_join_composition), [E_SHARED_CALLER_SCORED_POSE_TRACE](#e_shared_caller_scored_pose_trace), [E_SHARED_COMPOSITION_FRESH_NATIVE](#e_shared_composition_fresh_native), [E_CARRIED_SUGAR_ANCHOR_ARITHMETIC](#e_carried_sugar_anchor_arithmetic), [E_CARRIED_ANCHOR_NATIVE_DERIVATIVES](#e_carried_anchor_native_derivatives), [E_CARRIED_RECOVERY_FEASIBILITY](#e_carried_recovery_feasibility), [E_CARRIED_GEOMETRIC_RESTORATION](#e_carried_geometric_restoration), [E_CARRIED_RECOVERED_NATIVE_OBSERVATION](#e_carried_recovered_native_observation), [E_CARRIED_FEASIBLE_NATIVE_DIRECTION](#e_carried_feasible_native_direction), [E_CARRIED_ONE_NATIVE_DESCENT_STEP](#e_carried_one_native_descent_step), [E_CARRIED_NATIVE_LOOP_LAST_VALID](#e_carried_native_loop_last_valid), [E_NATIVE_RESTORATION_STOP_TRACE](#e_native_restoration_stop_trace), [E_CHECKED_FEASIBLE_RETURN](#e_checked_feasible_return), [E_CHECKED_FEASIBLE_NATIVE_LOOP](#e_checked_feasible_native_loop), [E_INSTALLED_JOINED_RECOVERY](#e_installed_joined_recovery), [E_INSTALLED_RECOVERY_NATIVE_STEP](#e_installed_recovery_native_step), [E_RECOVERY_FINITE_STEP_LIMIT](#e_recovery_finite_step_limit), [E_TWO_CONSUMER_CONTRACT_DECISION](#e_two_consumer_contract_decision), [E_LARGER_LOCAL_RECOVERY_STEP](#e_larger_local_recovery_step), [E_REMAINING_SUGAR_ANGLE_ROOM](#e_remaining_sugar_angle_room), [E_ANGLE_DIRECTED_LOCAL_PROPOSAL](#e_angle_directed_local_proposal), [E_ANGLE_NATIVE_REFUSAL](#e_angle_native_refusal), [E_NATIVE_REFUSAL_CONSUMER](#e_native_refusal_consumer), [E_BOND_PRESERVING_ANGLE_ROOM](#e_bond_preserving_angle_room), [E_FINITE_BOND_PRESERVING_ANGLES](#e_finite_bond_preserving_angles), [E_NATIVE_BOND_PRESERVING_REFUSAL](#e_native_bond_preserving_refusal), [E_NATIVE_GUIDED_BOND_DIRECTION](#e_native_guided_bond_direction), [E_ACCEPTED_SCORE_OBSERVER_FAILURE](#e_accepted_score_observer_failure), [E_COMPLETE_NATIVE_GUIDED_ACCEPTANCE](#e_complete_native_guided_acceptance), [E_CURRENT_STATE_GEOMETRIC_CALLABLE](#e_current_state_geometric_callable), [E_LIVE_CURRENT_STATE_NATIVE_RECOVERY](#e_live_current_state_native_recovery), [E_SUSTAINED_RECOVERY_SAVED_STATE_PLAN](#e_sustained_recovery_saved_state_plan), [E_SAVED_ACCEPTED_REFUSED_STOP_REVIEW](#e_saved_accepted_refused_stop_review), [E_ACTUAL_REFUSED_TRIAL_PACKING](#e_actual_refused_trial_packing), [E_CALLABLE_TRIAL_LOCAL_CHEMISTRY](#e_callable_trial_local_chemistry), [E_LIVE_LOCAL_CHEMISTRY_PACKING](#e_live_local_chemistry_packing), [E_NINE_PAIR_RETAINED_BEND_RECOVERY](#e_nine_pair_retained_bend_recovery), [E_CONTINUOUS_FRAME_TURN_READER](#e_continuous_frame_turn_reader), [E_MOBILE_BASE_RETAINED_BEND_COMPARISON](#e_mobile_base_retained_bend_comparison), [E_INVERSE_ENDPOINT_FRAME_FIT](#e_inverse_endpoint_frame_fit), [E_SECOND_PLANE_BEND_RECOVERY](#e_second_plane_bend_recovery), [E_PHYSICAL_JUNCTION_AUTHORITY](#e_physical_junction_authority), [E_JUNCTION_PRESERVATION_BOUNDARY](#e_junction_preservation_boundary), [E_BENT_DUPLEX_LOCAL_JUNCTION_RECOVERY](#e_bent_duplex_local_junction_recovery), [E_FULL_END_CONTEXT_BEND_RECOVERY](#e_full_end_context_bend_recovery), [E_DRAWING_CROSSOVER_CONTEXT_INTAKE](#e_drawing_crossover_context_intake), [E_PAIRED_CROSSOVER_RECOVERY_REFUSAL](#e_paired_crossover_recovery_refusal), [E_PAIRED_CROSSOVER_SAVED_FORCE_DIAGNOSTIC](#e_paired_crossover_saved_force_diagnostic), [E_RIGID_BASE_CROSSOVER_SCOPE](#e_rigid_base_crossover_scope), [E_REFERENCE_GUIDED_REFINEMENT_READINESS](#e_reference_guided_refinement_readiness), [E_ANCHORED_PAIR_REFINEMENT_HANDOFF](#e_anchored_pair_refinement_handoff), [E_FIXED_CONTEXT_PACKING_READBACK](#e_fixed_context_packing_readback), [E_NEIGHBOUR_BACKBONE_ACCOMMODATION](#e_neighbour_backbone_accommodation), [E_C1_ANCHOR_RELEASE_COMPARISON](#e_c1_anchor_release_comparison), [E_LOCKED_ASSEMBLY_MOTION_INTAKE](#e_locked_assembly_motion_intake), [E_3GBI_7R96_REFERENCE_BEND](#e_3gbi_7r96_reference_bend), [E_PERIODIC_BEND_CONTEXT](#e_periodic_bend_context), [E_OUTER_NATIVE_INPUT](#e_outer_native_input), [E_OUTER_SIX_ATOM_RECOVERY](#e_outer_six_atom_recovery), [E_OUTER_SUGAR_RELEASE](#e_outer_sugar_release), [E_OUTER_SAVED_FORCE_READBACK](#e_outer_saved_force_readback), [E_OUTER_SAME_MASK_RESTART](#e_outer_same_mask_restart), [E_OUTER_BOUNDED_RECOVERY_STOP](#e_outer_bounded_recovery_stop), [E_OUTER_FEASIBLE_DIRECTION_BOUNDARY](#e_outer_feasible_direction_boundary), [E_OUTER_EXPLICIT_NATIVE_STEP](#e_outer_explicit_native_step), [E_OUTER_BACKTRACKED_NATIVE_STEP](#e_outer_backtracked_native_step), [E_OUTER_BOUNDED_ATOMIC_RECOVERY](#e_outer_bounded_atomic_recovery), [E_NATIVE_ATOMIC_REQUEST_BOUNDARY](#e_native_atomic_request_boundary), [E_ATOMIC_INCOMPLETE_SCORE_RETENTION](#e_atomic_incomplete_score_retention), [E_NATIVE_FAILED_REQUEST_CAPTURE](#e_native_failed_request_capture), [E_OUTER_NATIVE_RECOVERY_OBSERVER](#e_outer_native_recovery_observer), [E_OUTER_CHEMICAL_TANGENT](#e_outer_chemical_tangent), [E_OUTER_DIRECTED_STEP_REFUSAL](#e_outer_directed_step_refusal), [E_OUTER_DIRECTED_STEP_ACCEPTED](#e_outer_directed_step_accepted), [E_OUTER_NATIVE_CHEMICAL_TARGET](#e_outer_native_chemical_target), [E_WORK_BEND_PROFILE](#e_work_bend_profile), [E_MATCHED_PROFILE_RECOVERY](#e_matched_profile_recovery), [E_MOBILE_PROFILE_CONTEXT](#e_mobile_profile_context), [E_MOBILE_PROFILE_RECOVERY](#e_mobile_profile_recovery), [E_DATA_RECOVERY_RECEIVER_BOUNDARY](#e_data_recovery_receiver_boundary), [E_WORK_TARGET_CARTESIAN](#e_work_target_cartesian), [E_WORK_GEOMETRY_PROFILE](#e_work_geometry_profile), [E_MATCHED_WORK_RECOVERY](#e_matched_work_recovery), [E_WORK_RECOVERED_PROFILE_COMPARISON](#e_work_recovered_profile_comparison), [E_WORK_ONLY_FIXED_MAP](#e_work_only_fixed_map), [E_FIXED_POSE_SCALE_CONTROL](#e_fixed_pose_scale_control), [E_SHARED_SCALE_POSE_COMPARISON](#e_shared_scale_pose_comparison), [E_INSTALLED_PROFILE_REPLAY](#e_installed_profile_replay), [E_INTERIOR_WINDOW_ENUMERATION](#e_interior_window_enumeration), [E_LOCATED_WINDOW_WORK_INTAKE](#e_located_window_work_intake), [E_STRAIGHT31_PILOT](#e_straight31_pilot), [E_BIRCH_3T18_MATCHED_SEARCH](#e_birch_3t18_matched_search), [E_3T18_TERMINAL_REACH_PACKING](#e_3t18_terminal_reach_packing), [E_3T18_LOCAL_PACKING_DIRECTION](#e_3t18_local_packing_direction), [E_3T18_SAFEGUARDED_PATH](#e_3t18_safeguarded_path), [E_3T18_BEND_LOCATION_DESCRIPTOR](#e_3t18_bend_location_descriptor), [E_3T18_PLACED_PERIODIC_BRIDGE](#e_3t18_placed_periodic_bridge), [E_3T18_LOCAL_BOUNDED_BRIDGE](#e_3t18_local_bounded_bridge), [E_3T18_JOINT_PHOSPHATE_CONSTRUCTION](#e_3t18_joint_phosphate_construction), [E_3T18_JOINT_PHOSPHATE_RECOVERY](#e_3t18_joint_phosphate_recovery), [E_3T18_CONDITIONAL_FRAGMENTS](#e_3t18_conditional_fragments), [E_3T18_INITIAL_ORDER](#e_3t18_initial_order), [E_3T18_EXCLUSIVE_ORDER_BOUNDARY](#e_3t18_exclusive_order_boundary), [E_3T18_FIXED_FLANK_CORE](#e_3t18_fixed_flank_core), [E_3T18_LOCAL_PAIRED_STEP](#e_3t18_local_paired_step), [E_3T18_INTERIOR_REDISTRIBUTION](#e_3t18_interior_redistribution), [E_3T18_FIXED_CROSSING_TERMINALS](#e_3t18_fixed_crossing_terminals), [E_3T18_MEASURED_CONSERVED_PARTIAL](#e_3t18_measured_conserved_partial), [E_3T18_MEASURED_TARGET_DUPLEX](#e_3t18_measured_target_duplex), [E_3T18_MEASURED_GRAPH_ADMISSION](#e_3t18_measured_graph_admission), [E_3T18_MEASURED_FIXED_BASE_RECOVERY](#e_3t18_measured_fixed_base_recovery), [E_UNBENT_MR_END_ALIGNMENT](#e_unbent_mr_end_alignment), [E_889_LOCAL_END_ACCOMMODATION](#e_889_local_end_accommodation), [E_LOCAL_STACK_COMMON_IMAGE_INTAKE](#e_local_stack_common_image_intake), [E_SOURCE_CAP_CORE_AND_INDEPENDENT_PAIR_LIMITS](#e_source_cap_core_and_independent_pair_limits), [E_MATCHED_END_STACK_RECOVERY](#e_matched_end_stack_recovery), [E_PAIRED_END_CAP_BACKBONE_RECOVERY](#e_paired_end_cap_backbone_recovery), [E_SAVED_CAP_FAILED_DIRECTION](#e_saved_cap_failed_direction), [E_MATCHED_MOBILE_BASE_CAP_RECOVERY](#e_matched_mobile_base_cap_recovery), [E_END_FORCE_CONTEXT_889](#e_end_force_context_889), [E_DAMPED_END_CHEMISTRY_REFUSAL](#e_damped_end_chemistry_refusal), [E_JOINT_SUGAR_ATTACHMENT_STEP](#e_joint_sugar_attachment_step), [E_END_REPAIR_FIXED_WORK](#e_end_repair_fixed_work), [E_899_TWO_SIDED_END_FRAMES](#e_899_two_sided_end_frames), [E_899_ORIGINAL_FLEXIBLE_END](#e_899_original_flexible_end), [E_899_CONNECTED_TEMPLATE_REOPENED](#e_899_connected_template_reopened), [E_PAIRED_END_METHOD_AUTOMATIC_BOUNDARY](#e_paired_end_method_automatic_boundary), [E_3T18_PAIRED_JUNCTION_TEMPLATE_FINITE](#e_3t18_paired_junction_template_finite), [E_INTACT_DONOR_WING_SEAM](#e_intact_donor_wing_seam), [E_DONOR_REGISTER_REPAIR_STICKY_SCOPE](#e_donor_register_repair_sticky_scope), [E_ORDINARY_DONOR_X_SEARCH](#e_ordinary_donor_x_search), [E_DONOR_MID_DUPLEX_FINITE](#e_donor_mid_duplex_finite), [E_DONOR_NATIVE_CONTEXT_BOUNDARY](#e_donor_native_context_boundary), [E_DONOR_P1_NATIVE_ADMISSION](#e_donor_p1_native_admission), [E_DONOR_SEAM_FIXED_BASE_RECOVERY](#e_donor_seam_fixed_base_recovery), [E_LITERAL_TARGET_X_SEARCH](#e_literal_target_x_search), [E_TARGET_PAIRED_ENDS](#e_target_paired_ends), [E_TARGET_COMBINED_CONTEXT](#e_target_combined_context), [E_TARGET_COMBINED_NATIVE](#e_target_combined_native), [E_PAIRED_PREPARATION_REPLAY](#e_paired_preparation_replay), [E_INSTALLED_PAIRED_PREPARATION](#e_installed_paired_preparation), [E_PAIRED_INPUT_CLI](#e_paired_input_cli), [E_899_REGISTERED_BEND](#e_899_registered_bend), [E_899_BENT_PAIRED_INTERIORS](#e_899_bent_paired_interiors).
**Last audit:** 2026-12-14, Linden with Rowan and Hazel evidence, [W561](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708); W561 measures 31 positional pairs but only 12 complete sugar-frame matches on the bent 899 control..

<a id="s05"></a>
### S05 — Close and qualify the local atomic geometry

Turn a plausible placement into a chemically usable candidate before refinement is trusted.

**Delivered:** Canonical recipe/image/gradient, masked native/pair/tether composition and captured-job owners are qualified for explicit movement scopes. Exact source binding, full/rounded derivative checks, native geometry/packing observers and failed endpoint evidence remain available. W51–W61 and W85–W100 establish numerical-resolution, coarse/atomic and source-tether boundaries. Matched failures are preserved; repeat closed controls only for a declared new question. W104–W118 bind requested canonical terms to exact actual native coverage, evaluate only missing forces and explicitly rebind compatible parent bytes without changing original chemistry/images. Covalent/terminal ownership is not inferred from origin IDs. Cedar integration through W125–W134 owns durable admission, actual prepared state, registered same-intent continuation, original writer identity and final pair capture. Historical payloads retain narrower proof. Ordinary chemistry observation can coexist; broad chemistry repair remains separate. W138/Cedar4f7aeb84 qualifies the explicit v8 100-cap ordinary coordinate route with complete source/installed/native gates. The earlier short route retains its original scope; neither cap proves convergence. W139 closes the matched native/core-only-zero/full matrix: exact zero/native output/history, passive full equivalence and common14-pair local benefit. Both line-search stops and repeated-coordinate normalization discontinuity remain separate limitations; no numerical policy is adopted. W140 measures1268 recorded native sugar/phosphate/glycosidic supports,38existingO3P links and126preserved ordered sugar signs. Independent3804printed-geometry+342torsion checks pass; local backbone deviations remain similar while end bases move. No complete pucker/packing/closure acceptance. W122 explicit sticky-end enforcement is planning-only. General seam closure, mismatch/blunt qualification, larger bending and density-supported repair remain open. W148 reuses the exact W100 +5-degree canonical displacement with matching noiseless diffraction and fixed native refinement. Selected 204-atom RMS error falls 0.917427 to 0.029167 Å; endpoint-to-endpoint RMS is 0.026449 Å. Local covalent bonds recover, 126 sugar-volume signs survive, and Rowan independently reproduces the controls. Existing reference-link distortion remains explicit. W151 deposited 8D93 polymer positions3/4 map to PDB B107/B111: the numbering jump is not three missing residues. The existing phosphate-angle distortion is already deposited. W115 unvalidated-preview lineage remains explicit; recovery is distinct from a healthy-reference qualification. W152 independent deposited5W6W opposite displacements recover from0.7641A RMS to0.05152/0.04653A; relaxed-reference drift0.01436A. Local232 bonds/363 angles,38 links,126 sugar signs and2569 common targets independently audited. Identical58 parallelity groups retain explicit source/boundary residuals; idealized matching data only. W153 deposited5W6W experimental comparison preserves5137 raw observations/507originalFree, but positive native filtering drops one work reflection. Endpoints approach relaxed control0.21485/0.14566A; reference itself moves0.52152A and Rfree rises~0.019. Geometry improves, strong B2P negative density remains. Common4629work/507Free endpoint arithmetic reuses saved F-model without refit; mixed outcome, not accepted repair. W159 completes one five-cycle ordinary-recipe diagnostic on the same undeformed5W6W source. Exact859atoms,2569initial bond/angle definitions,58pair/stack groups and5137effective observations/507originalFree survive;38links and126sugar signs remain. Selected drift0.591A versus0.522A; common Rwork/Rfree0.2264/0.2677 versus0.2392/0.2600. B2P B90.39→112.52 while own residual remains−8.38σ versus−8.09σ. This does not resolve the reference baseline; no opposite-start matrix or accepted repair. W161 cold review covers42residues,459backbone atoms at3states in4held maps (5508samples),41P versus38existingO3-P links, and unchanged4bond/angle families. A10C5-prime moves2.543A into higher ordinary density in both held sources; D2OP1 moves2.520A into lower density. All76printed weight trials fail the.015A first bond screen, requiring native fallback; final51pair distances contribute99.11% of pooled squared bond deviations, not energy/force. Reuses C395/C396 diagnosis; one posthoc A9-11 viewer added. No refinement or selector change. W162: Passive LS/ML observation reproduces all859 final atom records, both saved MTZ arrays and printed trials. Replay matches73returned states and the selected cycle5 weight7 frame. Geometry/combined local derivatives pass; data-only checks miss their prospective bound, so no finite profile runs. Both direct and FFT target/gradient restorations are exact. 194passive and120profile cold checks pass. Private diagnostic, not ordinary PostMR ancestry, a complete generic state serializer or accepted motion. Historical dihedral limit/top_out/slack are omitted; no complete six-family state claim. No tolerance retuning or new numerical-policy sweep follows. W163: Signed15degree tapered starts move205atoms2.288A RMS, up to4.79A. Default3A interpretation drops one3.836A O3P bond and4angles; that first attempt is held without fitting. Matched private4A interpretation retains38links,58complete planes, captured proxy definitions and fixed nonbonded exclusions. Five-cycle recovery reaches.758/.279A RMS; unchanged reference reproduces W152 atoms/maps exactly. Known canonical same-ASU links and noiseless matching diffraction only; no production cutoff change, automatic bond inference or symmetry-seam qualification. Original inherited torsion inventory is incomplete and explicitly qualified. W164: One matched further5cycle restart reaches.25257/.03972A RMS from the generator; no-op remains.01436A. Final Rwork/Rfree .0211/.0259 and.0086/.0100. All859atoms,38links,126sugar signs and7554raw/effective endpoint F/SIGF/Free tuples survive. Positive B2O3-prime remains1.41A away and a local angle deviates31.32degrees. Nine reconstructed managers have identical explicit443torsion/62plane policies through the existing live owner. 601cold checks;51offline view checks and6-model ChimeraX1.12 headless load pass. Five plus five cycles with a rounded-PDB restart, not uninterrupted10cycles or convergence proof. Low R values do not accept the positive distortion. Noiseless synthetic data and one target shape; reconstructed manager policy does not retroactively fill omitted optimizer fields. Browser/GPU/human review and broad repair remain open. W166 retains 38 known same-ASU backbone links, the 3.8359 A bond and four flank angles using the default-cutoff parent manager with identity-mapped displaced sites. Complete geometry/planes/torsion policies and fixed exclusions agree with independent 4 A controls; raw energy/gradient comparisons pass and parent restoration is exact. Three qualified dry-runs, seven energy calls, 77 cold checks; no refinement. Geometry-only returned-manager scope, not pre-fmodel integration, optimizer execution, automatic topology or accepted repair. Five setup refusals are preserved; native OP3 reordering requires exact atom mapping. No production source/schema/default change. W167 records user/Hazel/Rowan coordination: intact cluster rigid pose, then bounded coupled DNA opening/closing when needed, source chemical geometry/exclusions, neighboring-step/donor/width measurements and Alder A03/A07 recovery/assessment. Bridge linearity, cluster shape/local coordination/oxidation and count hypotheses remain distinct. Planning only. No dedicated width mode, cluster experiment, new target/default or combined-runtime qualification; W166 signed-bend geometry transport and FT_Hg descriptive evidence cannot qualify cluster accommodation. W168 carries parent-derived same-ASU chemistry through child-native diffraction preparation at the default 3 A cutoff. Two dry-runs pass 102 checks with exact initial Fcalc/Fmodel/masks and 7554 original tuples/389 Free; 38 links, the stretched bond/four angles and complete fixed geometry/policies remain. One admitted five-cycle native fit passes 39 cold checks and improves selected RMS 2.287991 to 0.271141 A (prior 4 A control 0.279044);RW/RF .0467/.0589. Local covalent RMS .007954 A/1.965877 deg, largest angle deviation 10.54 deg; all 126 sugar signs remain. Endpoints differ .008788 A RMS, not exact replay. One canonical signed synthetic control, private process-local wrappers, not an installed/ordinary workflow, new link inference, modified chemistry, cluster widening, symmetry-seam qualification or accepted repair. Native diffraction is constructed before chemical interpretation, so the former pre-fmodel description is superseded for this entry. Complete source topology and input-admission/execution integration remain separate gates; no further fit queued. W169 reuses audit_masked_endpoint and rebind_pair_recipe on actual W168 source/candidate bytes. Real displacement and no-op pass; eight altered children are refused by the endpoint owner, while generic rebinding keeps its intended B-change and unrestricted-coordinate scope. Source 27 / existing installed C407 29 checks pass with exact scientific readback; five owner modules are byte-identical. No missing fixed-B/Q helper was found, no product code changed and no native call or fit ran. Cold byte/mask binding only. Supplied coordinates are saved three-decimal PDB points; the 5 A audit bound is declared posthoc and does not authenticate the original unrounded proposal or prospective admission. A fresh seven-pair recipe exercises binding only and does not replace executed native restraints. Existing installed-package replay is not a fresh installation qualification. Source chemistry/site symmetry, native topology/exclusions, fresh diffraction, callback lifetime and ordinary ancestry still require supported integration. W170 saved-map review locates signed residuals at both remaining distorted sites; A13 C5-prime has higher ordinary density at the misplaced point. Geometry and signed context remain necessary in this noiseless example. Repair and causal diagnosis remain open; see E_SAVED_RESIDUAL_MAP_REVIEW. W172 reproduces saved declared/unintended-bond controls and holds legacy W168 soft-policy ambiguity. The separate explicit-policy live control retains38 backbone links,51 soft distances,all213 supplied terms and phosphate identities;35 cold checks. Chemistry and symmetry seams remain separate. W173 binds a saved canonical preview to an exact selected/current checkpoint and its anchored model, observations, ordered restraints and declared phases. It rechecks inputs around strict endpoint replay and supports a context pin for a fresh dispatch read. 138 focused plus 6 subtests and the same relocated/source-free installed suite pass; 25 added cases include selection drift, input races and old-path-gone relocation. Read-only admission only; no native hook, run lock, schema migration or scientific acceptance. W174 joins W173 to Cedar-owned frozen execution requests, distinguishing parent/candidate model roles and ordered inherited/adapted/extra restraints, phases and generated round parameters.159 focused+6 subtests and relocated installed tests pass;21 new cases,223 cold checks on real C412 v3/v7 requests and17 synthetic supported-reader checks in both source and installed contexts. No native call, chemical admission, lock or ordinary motion qualification. W175 reuses W172 source/candidate, original genuine v3 request and actual saved manager views.64 cold binding checks plus28 maintained named-proxy checks preserve60 moving/799 fixed atoms and all captured definitions across moving/boundary/fixed partitions; boundary2 bonds/8 angles/6 dihedrals/2 parallelities. A separate diagnostic request only tests standard round-parameter naming with all4 input hashes unchanged. No native call, new motion/refinement or fabricated ordinary history; C128 chemical qualification remains NOT_ESTABLISHED. W176 completes one maintained Phenix2.2.1-6174 fixed-coordinate capture:859 atoms,42 complete effective monomer mappings,38 independently declared backbone links,51 explicit soft distances and213 custom requests. All8 named proxy families equal the W172 parent;17 cold checks pass. Explicit full-model mapping disables NCS restraint copying for this capture. No fit, motion, ordinary ancestry or chemical acceptance; C128 remains NOT_ESTABLISHED. W177 adds a read-only exact-parent preparation-availability adapter, consuming Cedar authenticated registry/publication results once.20 cases (18 fail-before),179 focused+6 subtests and the same relocated installed suite pass;95 packaged modules,6 helps/pip check. Real C412 owner read preserves14 inputs and reports model/restraint/source-literal fields available, native-index policy absent; source and selected prepared model hashes differ explicitly. No native call, descendant/motion admission or chemical approval. W178 reuses canonical source selection and the maintained source-literal producer for20 declared pairs/38 stacks and20 retained planes.17 selection/relocation/drift checks plus5 native-readback checks pass: compiled PHIL equalsW172,all213 supplied requests match W176. Source policy remains source-indexed and is correctly refused as C128 native authority. No ordinary PostMR context/history invented, product code changed, native call or refinement. W179 completes one maintained Phenix2.2.1-6174 original-literal fixed capture (1.71s;859atoms/42fullmonomers). Full literal artifact producer refuses captured flat interpreter controls. An explicit diagnostic literal/plane input partition reproduces W172 C21 PHIL and all213 W176 requests;15 binding/compiler checks and14 native mechanics checks pass,38links+51softMATCH. All settings remain bound; no native policy relabelling, supported artifact publication, ordinary ancestry, fit or motion admission. W180: Cedar integrates typed capture roles and four reviewed reader controls with unchanged compilation of 213 terms. 30 new/310 focused/89 relocated installed candidate checks pass; Rowan reports 219 integration checks. Ordinary execution remains refused. W181: Cedar integrates the opt-in atom-identity-bound PDB padding comparison. 247 focused source and247 relocated installed checks pass; saved C464/C467 replays preserve legacy outcomes. Rowan separately reports fresh13-component C471 publication and cold relocation selecting actual ReadySet output. W182: Three saved-W180 probes plus30 existing typed tests pass (33 total). Public PostMR intake refuses before acquisition/request/process; exact compiled restraint context reproduces; controls cannot enter its grammar; existing synthetic dispatch freezes all4 ordered PHIL files and deliberately returns97 without native execution. W184 compares saved C466/C470 siblings in the same frame with867 identical atoms. Tips shift0.05187/0.02914 A; target-ring RMS0.01491/0.01264 A. Nearby sugar/backbone RMS0.00515 versus distant0.00561 A, phosphate0.00535 versus0.00511 A. Four arithmetic controls and independent Gemmi parsing pass; no preferential nearby backbone displacement is demonstrated. W190 binds derived original canonical source connectivity separately from checked preparation;121 links match saved native capture,128 source and128 installed checks pass. W191 adds the shared Q15 exact paired-phosphate report with local missing-site results; it does not qualify helix opening or choose a bend target. W192 establishes the source-defined simple-twist orientation convention with independent public reference controls; no runtime promotion or motion acceptance. W193 supplies shared canonical simple-step twist with exact atom/fit provenance, independent missing quantities and current-reference public readback; this is measurement, not bend acceptance. W194 supplies explicit named-state span/twist deltas with unmatched/changed sites and directed adjacency retained; saved signed 5W6W recovery illustrates span insensitivity and residual local twist. W195 adds declared regional step summaries with missing coverage and near-zero/wrap limits; regional cancellation reinforces the next local repair/admission gate. W196 extends the existing replayable initializer to an explicit registered interior whole-pair window with two fixed flanks and declared nonuniform weights; native retention/recovery remains separate. W197 strongly recovers four crossing-boundary bonds while retaining complete topology and phosphate inventory. A12 phosphate-angle and B2 sugar/backbone bond costs persist; local repair remains partial. W198 couples exact admitted source/candidate coordinates and movable/fixed scope through the existing strict native identity owner; nine saved-stage handoffs pass. Actual native application and lifetime integration remain separate. W199 uses installed W198 in the live earlier interpretation boundary: exact prior preparation/diffraction parity and deliberate-failure binding cleanup pass. No refinement or maintained hook yet. W200 maintains the one-shot preparation stage owner with W198 mapping and explicit native builder; installed live success/failure and160/160 tests pass. No ordinary execution-policy integration or scientific acceptance. W201 records a named, unimplemented versioned execution/input contract and five actual cold controls showing the current ordinary geometry-parent role gap while preserving old v3 readers/defaults. W202 qualifies installed Cedar C507 live collectors and current topology reader with authenticated four-control source inputs. A fresh dry-run and failure retain W200 prepared state and candidate diffraction; 84 cold checks. Private builder and ordinary integration remain open. W203 binds the complete typed report, exact parent and ordered separate restraint/control bytes into a detached immutable object through existing Cedar readers. All four controls and repeated source checks are explicit; source/installed/native-Python readback agrees. No interpretation or chemical permission is added. W204 composes installed Cedar C509 with W203 binding and W200 transfer. One actual Phenix 2.2.1-6174 dry-run and deliberate pre-transfer failure pass 99 cold checks. All three atom maps, final model/geometry/fixed inputs/native selection and full candidate diffraction reproduce W202 exactly; all four controls False, five outer hooks and Cedar service binding restored. Zero refinements. Initial import-only failure preserved. W205 joins C510 source chemistry to W204 transfer in one actual Phenix 2.2.1-6174 interpretation: 42 original per-site definitions, eight families and 3451 retained terms MATCH before candidate movement; exact prior final geometry/model/scattering/fixed inputs and all candidate diffraction snapshots survive. One completed dry-run and one source-byte rejection before interpretation/transfer pass 72 cold checks. Profile/server/outer hooks restored, children stopped, zero refinements. All 42 sites retain the explicit missing full formal-charge-readback limitation. W206 adds opt-in original native-observation bytes to the existing immutable input bundle. Unique declared source role/anchor/path, non-aliasing, exact size/hash and repeated reads are checked; default None preserves earlier behavior. 191 source/191 fresh relocated installed tests and 16 actual-source checks each in source/installed Python3.12 and Phenix3.11 pass with identical outputs. C510 consumes detached bytes after temporary input removal and still refuses substitution. No new native call or runtime authority. W207 tests one predeclared +25-degree Cartesian-Y interior profile with both flanks fixed: maximum initial atom displacement4.96184 A;205 movable/654 fixed. One Phenix2.2.1-6174 preflight and five-cycle/100-cap XYZ fit pass39/41 cold checks. Interior RMS1.76560->0.12238 A;boundary bond RMS0.55659->0.01657 A. All859 atoms,124 phosphate atoms,126 sugar signs,38links,213explicit terms,source chemistry and original7554/389 observations/Free retained. A11 OP2-P-O5 angle77.42 vs108deg and A14 O5-C5 bond1.303 vs1.418A remain;synthetic RW/RF0.008515/0.009151 does not establish accepted geometry. W208 maintains SourceBoundParentBuilder beside W200: explicit C512 service and trusted native observers/writer, original source MATCH before transfer, unchanged protected state/topology/proxies/candidate diffraction, first-error invalidation.217 source/217 relocated installed tests and54 actual-native cold checks pass. Actual dry-run exactly reproduces W207; intentional post-parent failure performs zero transfer and exposes no builder result. Earlier last-bit cell-representation refusal is preserved; raw metric changes are bounded below1e-10 with10-decimal canonical cell representation only. No ordinary dispatch or new refinement. W209/W210 separate local torsional alternatives from a straight interpolation path. Frozen chemistry/work-only scoring gives A11 joint improvement and an unresolved A14 tradeoff; no automatic selection or general repair claim. W211/W212 four matched five-cycle arms show both intrinsic shoulder seeds survive together; residual geometry remains explicit. W213 separates genuine construct/motion/source identity from absent ordinary checkpoint ancestry. No new product runtime or ordinary authority. W214 binds a genuine canonical PostMR root but finds no independently declared motion. W215 explicitly binds dictionary-only native source with225/225focused tests and19real-source checks; no dummy restraint or ordinary execution authority. W216 maintains explicit intrinsic O5/C5 proposals about fixed P/C4 anchors, exact endpoint serialization and relative sugar-hand checks;247/247 tests and48-state saved-PDB replay. Ordinary motion/admission remains separate. W217 completes one matched installed-seed receiving fit. Both local corrections survive saved-PDB rounding with original chemistry/data/fixed context retained; full local P-centered bond/angle readback within1.77native sigmas. Global scientific closure remains open. W219 performs the requested true10Acentroid stress once. Source/content/data survive but five-cycle recovery fails sugar handedness and large local geometry/R gates. Preserve the rejected endpoint; shorter link distances alone are not closure. W220 preserves sugar signs on five fixed whole-residue poses. W221 resolves all24 raw derivative discrepancies through the existing Cedar plane correction; actual refinement already uses it. No new optimizer, accepted large repair or ordinary activation. W222qualifies live corrected forces; W223capped6Dgeometry warm-start plus W224matched5cycle receiving retains126sugarsigns and recovers synthetic data, with explicit remaining moving outliers. W225necessary fixed-flank path bound motivates window feasibility before larger targets. W226 maintains the bounded6Ddriver with exact points/units, accepted-step history, hard callback budgets, derivative/restoration gates and installed-native parity. It does not write/qualify rounded coordinates or grant ordinary/scientific permission. W228independently reviews CedarC539 consuming the shared registered graph for a named source-frame phosphate continuation:36cold checks, exact mapped labels/operators and checkpoint evidence. Intended topology remains distinct from actually printed restraints; no force or recut qualification. W232 binds6connecting-backbone atoms/856held atoms to the real child and authenticated native support,23coldchecks. No coordinate change or new native experiment; full image-force receiving remains Cedar-owned. W234 records a six-atom donor graft: closed seam but 16.45-sigma fixed-sugar bond strain, with all rings/856 other atoms held. No fit or acceptance; local boundary forces must accompany seam closure. W235 closes the same original seam to1.61303A in one capped six-atom native geometry trial with all856other atoms/BQ held; local and image bond/angle targets recover, torsions remain explicit. Three derivative audits and34cold checks pass; no diffraction fit or acceptance. W236 binds the saved candidate to a fresh native capture and two matched complete-force receiving preflights;17coldchecks, exact six-atom mask/BQ and original data. No fit; replay existing passed preflights when coordinator clears execution. W238 aligns atomic trial completion with collective admission: returned native errors/count mismatches/unaccepted final coordinates remain failures, with accepted diagnostics separate.398source/398installed; full-suite permission failures resolved by exact5-case replay. W240 provides an installed opt-in native-phosphate route through existing Cedar image chemistry. Complete preflight/one-cycle fit preserves fixed source-frame context and data;261 source/261 installed checks. Chemical recovery remains unaccepted. W241 completes the paired original-vs-W235 seed receiving question under the same requested native recipe: local seed geometry survives five cycles with all fixed context/data preserved. Effective native weights differ strongly; this is not an isolated basin test or scientific acceptance. W242 makes W241 adaptive-weight evidence reproducible through a read-only source-pinned observer:278 source/278 installed tests and exact10-cycle saved-log parity. Existing Cedar fixed-unit ownership and its narrower counted-cycle limits remain explicit. W243 removes reciprocal U* round-off false failures with a six-component Cartesian comparison, unchanged native frame/modes/Uiso and exact source ANISOU/BQ export.293 source/293 installed; both real anisotropic failures and12 real-change refusals replay cold. No whole-ASU or new live-fit qualification. W244 audits four Cedar-coordinated real-data fits on initially healthy cuts: all eight seam terms within 1.82 sigma, complete anisotropic return and reopened source-byte-preserving export, 84 frozen-input hashes. This closes the W243 fresh local return gate; general damaged-seam repair and whole-ASU scattering remain open. W250 optionally binds dedicated phases and complete atom-keyed fixed scattering to the initialized native MLHL state and actual coordinate-target objects.213 source/213 relocated installed tests and source/installed preflights pass;859atoms/1151original reflections andHL/59Free exact, source PDB unchanged. One preflight-only stop is available; no phased fit at W250 and no scientific acceptance; W251/W252 are later evidence. W251/W252: actual phased six-role refinement and output guards qualified after an output-only compatibility fix; all raw atom records reproduce the failed original. The gap shortens but phosphate/sugar strain remains, so technical completion is separate from chemical repair. Exact phases, Free-R, fixed scattering and fixed context survive; no accepted candidate. W253: one original-parent geometry+tether trial reaches a near-target O3-P distance but significant boundary/oxygen-angle strain persists. A proposed unconstrained step exceeds the1.5A guard after12accepted steps; failed-last-step derivatives and1789independent checks pass. No convergence, candidate, feasible-bridge claim or automatic bound expansion. Three-state headless view preserves failed origin and exact source bindings. W254 records compact evidence when an atomic objective call fails: exact proposed-vector/mask digests, optional source hash and first exceeding source atom index/norm/bound.274source/274relocated installed checks; no extra evaluation, new optimizer policy, full coordinate array or retrospective recovery of W253. W255 records the completed coordinated2A cap comparison and separately bounded projected search/basis audit. Geometry improves but projected residual5.1565 and infeasible PDB rounding prevent a candidate. Alder pure helpers are independently reviewed at7c2e1c41; no Willow default/integration change or duplicate native run. Coordinated Alder follow-up reported at W258: a separately source-qualified constructed seed retains P-O3 1.615A and C3-O3 1.448A after the exact W252 receiver; no scientific parent/fdp because density remains weak. Broader DNA XYZ/groupB has native zero-cycle initialization only; no Willow native repeat. W288: two complete five-cycle Phenix2.2.1-6174 local experiments at identical observed(1,1,1) coordinate coefficients. Original seam2.824291→1.615904A;seed1.614199A. Max endpoint difference0.061131A/six-atom RMS0.033591A. Original local bond/angle maxima0.509/1.830sigma;residual torsions2.97sigma. Rwork/free~0.312/0.369;not accepted. W290 own-map inspection retains W288 residual image/local torsions near3/2.3 restraint widths and weak fixed sugar boundaries. A closed phosphate is distinct from recovered sugar/duplex geometry. W292 maps the 19-atom two-sugar scope without moving coordinates. Both bases/outer phosphates held; six source sugar signs agree. Two monomer planes and four parallelity groups remain C1-dependent, requiring the complete existing Cedar owner. Ordinary receiver remains six-atom only. W293: 19-atom/57-variable complete-native finite differences pass at two points and two steps (460 evaluations); all six C1-dependent groups and original proxies retained, 843 atoms held, 1785 work/124 Free unchanged. Raw 7991-row packing capture repeats; full-capture reviewer correctly refuses the partial live envelope. Isolated runtime imports fix current Cedar/Willow composition. Final-source 3013 tests +234 subtests and175 relocated-installed focused checks pass; installed native dry-run reaches unchanged strict-frame refusal (~1e-14 arithmetic), not a completed product preflight. No fit. W294 exposes exact/native-roundoff as an optional frozen request policy; omitted ML/MLHL defaults unchanged. Installed ordinary ML preflight now completes0cycles with862 atoms,1909 reflections/124Free, byte-identical candidate and57 exact parallelity groups; hooks restored and worker stopped. 3025 tests+234subtests(no skips),187 relocated-installed checks. Native19-atom scope and refinement remain separate; no new tolerance or force. W296 adds explicit unphased 19-atom coupled-sugar admission while retaining the six-atom default. One installed five-cycle/100-iteration-cap Phenix 2.2.1-6174 fit closes the 5W6W-derived canonical endpoint gap from 2.82429 to 1.61293 Å; common-subset local angle maximum improves 1.82973 to 0.57094σ. All 862 atoms, six sugar hands, original proxies, 843 held coordinates/BQ and 1909 observations/124 Free-R survive. Rwork/Rfree 0.312951/0.366145, unselected. C1-to-held-base plane distances improve; four own-map FFTs/62 meshes retain weak sugar density. 3073 tests +238 subtests, no skips; 220 relocated-installed checks; installed preflight/fit, three-model ChimeraX1.12 headless and35 cold checks pass. W297: explicit canonical endpoint-base release through the existing installed receiver;37/825 local scope, preserved BQ/proxies/sugar hands, raw post-exit packing and matched own-map/plane review. Geometry gain does not close density or packing gates. W306 quantifies fixed-anchor radial reach from saved native targets before another fit. D7 exact epsilon is reachable radially; B7 exact target is not, though one-width alternatives exist. No candidate or refinement; full orientation/chemistry separate. W307/W308 distinguish radial reach from severe fixed-sugar orientation strain; W309 identifies the absent registered two-group masked-force boundary before any fit. Both native links remain required; no experimental outcome or scientific closure is inferred. W310 qualifies a read-only full-native baseline inside both registered image-force groups; raw versus order-corrected differences on fixed bases do not affect the proposed five/six backbone masks. Explicit PDB/MTZ frame distinction, unchanged native packing/state and hook restoration verified; no motion or optimizer admission. W311 checks every variable in both five/six masks at 1e-4 and 1e-5 Angstrom. Both pass; worst shared C8 C5-prime y errors 4.912e-5/4.529e-7. All142 full native calls visit both groups; state/packing and hooks preserved. No movement yet. W312 matched five/six-atom geometry trials shorten D7/C8 O3-P to1.6101/1.6098 Angstrom but both reach50 iterations without convergence and leave epsilon near its periodic maximum. Six sugar hands/fixed atoms/other junction survive; one existing OP2-image-C2-prime contact worsens. Native term read confirms retained-force opposition, not missing epsilon force. W313 binds existing19-atom coupled-sugar scope to actual W304 D7/C8 source:23 bonds,4 fixed boundaries,6 sugar hands,20 held base atoms,6 held outer-phosphate atoms and6 C1-dependent planes.36 scope/10 cold checks; no movement/admission. Prior B1/B7 scope not inherited. W314 qualifies all57 derivatives of the actual19-atom D7/C8 mask with both registered groups. Worst errors7.800e-5/7.447e-7 pass; selected raw/corrected gradient difference22.09996 at D7 C1-prime shows plane correction is necessary.236 full calls, source/packing restored;20 cold checks. No motion. W315 completes one19-atom coupled-sugar trial: bond1.60677 Angstrom, max motion0.46310 Angstrom, six hands/fixed bases/other seam preserved.50-iteration cap, no convergence; epsilon circular error improves0.03049 degrees, failing predeclared35-degree progress. Five directed contacts newly positive; no scientific acceptance.25 cold science checks plus manifest repair, three-model/eight-control ChimeraX check. W475-W476 preserve a within-cap two-phosphate construction and one over-cap native recovery. The separate matched ordinary return retains enclosures/all179 links and improves local exceptions, without resolving placement or all sugar/pair geometry. W477-W479 qualify complementary physical coverage and preserve a disconnected joint MR return, installed chain-label refusal and native search-order boundary; no new assembly or bend accepted. W480 qualifies the known-partial coordinate route with a synthetic control, then retains eight disconnected experimental cores and the separate atomic-B limitation. No core is adopted. W481: Four source-measured local paired-step controls from refine018 preserve original typed sequences/pairs and fixed exterior; all fail packing/closure/enclosure.183-309 internal contacts, maximum links6.24-8.65A. Best squared work residual improves.21865->.20665 while absolute residual worsens.46253->.47211.13689 independent checks; no native recovery/model selection. W482: Held-terminal interior candidate improves squared work score only; exact zero, all179 enclosures and no screened contacts retained. Net terminal turn invariant.10699 checks. W483: Fixed-crossing terminal candidate improves both work residuals, all179 enclosures/orders and zero screened contacts retained. Net chord+0.726deg, pair-normal-3.664deg; separate descriptors.11363 checks. W484: Twenty sequence-exact measured pairs versus matched drawing,820atoms each;four actual work-only ranks each; measuredrank2 agrees withW459rank3 at2.45A sugar RMS.120/186sites,all six crossovers incomplete;source3.956A gap retained.10696checks. W485: Target-sequenced measured arm:14Coot base rebuilds,1265matched atoms,676backbone atoms held. One actual search,4ranks; leading5.23/2.41A crossings but63between-arm clashes and15stretched physical links.28076checks; no adoption. W486: Nine held-sugar grafts fail a necessary span bound. Actual native default admits334/358 links; private graph-audited6.08A recognition admits358 bonds,1432angles,1074torsions with no extra covalence. Zero optimization. W487: One full-periodic fixed-base200-iteration cycle closes358 bonds and clears132 screened contacts; written4.448A exceeds declared3.83A allowance. All558 single-molecule sugar signs survive, but3P enclosures and6named orders fail. No adoption. W527/W528 demonstrate all-atom secondary-structure-preserving finishing and a source-qualified named-oxygen seed; zero severe covalent bond/angle outliers does not clear residual pairing/packing. W529: explicit canonical paired-template preparation and frozen inspectable alternatives; saved899/3T18 replay and semantic refusal controls, not general native recovery. W531–533: source-bound 899 paired-end native diffraction, 20-atom phosphate recovery and matched continuation verify the first interface and local covalent benefit on original 1,881/88 observations. Whole-model REVIEW and ordinary-root limits remain. W534/535 transfer the installed paired constructor to another 899 interface and retain the one-cycle refusal. The complete native audit identifies held glycosidic residuals missed by the narrower link/clash receiving screen. W557 checked 2,870 bonds and 4,417 angles in each continuation. A fitted plane missed the wrong-facing base edge. W559 found that A1 and F2 already have anti torsions. Turning F2 alone puts heavy atoms about 1.1 Å apart. W562 distinguishes the recovered A/F edge from the two outlying A1 valence angles. W564 keeps A1/F2 for local smoothing and holds the unconverged A1 and A1/A2 coordinates. W571 adds an optional repair radius to the repeat viewer. The outer sugar and phosphate path excludes a 2 Å local cleanup with C1′ held even when P can be replaced. W572 confirmed which 358 links the native program recognized. The central base and sugar anchors already lock in a bond error from the starting arm. W573 reproduced the native bond and angle sums for identity images on the joint edit. Releasing C1′ away from the central pairs would still leave six immutable outliers in the cell.

**Closure audit:**

- Audit and, where qualified, relax all affected backbone/sugar geometry, chirality, stacking, planes and periodic clashes; retain unchanged/protected regions and intended contacts.
- Prove native enforcement for the supported symmetry case. Bond-only constraints, source-relative change limits and successful interpretation cannot substitute for full local qualification.
- For advertised explicit sticky-end enforcement modes, qualify exact-image contact geometry and native/additive coverage; independently validate any plane-only mismatch recipe without inventing canonical H-bonds, stacking or covalent closure.
- Follow the S04 refinement_handoff_plan: temporary strained pairing/backbone geometry can be a usable construction result. Check technical entry and preserve the imposed bend with explicit anchors, then assess geometry and diffraction after a bounded existing NASolve/Phenix recovery. No guaranteed rescue, silent scientific promotion or weakening of hard source/chemistry guards.

**Next action:** Check the original and proposed phosphate and sugar positions against the same density before adopting any A1/A2 adjustment. Test the [coupled anti sugar and base proposal](topostitch.md#rebuild-an-oblique-sticky-end-with-both-bases-anti-queued) against the unchanged interface. Check G18 under both angle standards. Use C131 and native coverage to check a real nonidentity bond and angle against the active manager before generalizing W573. Separate native widths from population intervals. Do not repeat W535 or enlarge its cap silently. A new scope must justify attachment/base mobility and include full neighbour, pair and stack context while protecting the first interface. For 3T18 check the sugar attachment at every proposed anchor before freezing it. Include full packing and pair and stack planes in any subsequent motion test.
**Evidence:** [E_NATIVE_8D93](#e_native_8d93), [E_TIGHTER_NATIVE](#e_tighter_native), [E_EXTENDED_BACKBONE](#e_extended_backbone), [E_NATIVE_TRANSPORT_RELAX](#e_native_transport_relax), [E_NATIVE_PLANES](#e_native_planes), [E_TRANSPORT](#e_transport), [E_MASKED_NATIVE](#e_masked_native), [E_PACKING](#e_packing), [E_NATIVE_CALLBACK](#e_native_callback), [E_PAIR_RECIPE](#e_pair_recipe), [E_MASKED_COMPOSITION](#e_masked_composition), [E_CAPTURED_COMPOSITION](#e_captured_composition), [E_ENDPOINT_REVIEW](#e_endpoint_review), [E_BOUNDED_TRIAL](#e_bounded_trial), [E_CAPTURED_JOB_API](#e_captured_job_api), [E_ENDPOINT_OBSERVATIONS](#e_endpoint_observations), [E_PAIR_ATTRIBUTION](#e_pair_attribution), [E_CORE_CONTROL](#e_core_control), [E_NATIVE_TERMS](#e_native_terms), [E_NATIVE_STOPPING_LIMIT](#e_native_stopping_limit), [E_NATIVE_PRECISION](#e_native_precision), [E_FAILED_ENDPOINT_DIAGNOSTIC](#e_failed_endpoint_diagnostic), [E_FAILED_ENDPOINT_CHEMISTRY](#e_failed_endpoint_chemistry), [E_COARSE_NATIVE_DERIVATIVES](#e_coarse_native_derivatives), [E_BOUNDED_NATIVE_MOTION](#e_bounded_native_motion), [E_MATCHED_COARSE_TRIALS](#e_matched_coarse_trials), [E_SAVED_BEND_MOTION](#e_saved_bend_motion), [E_ATOMIC_DIAGNOSTIC_START](#e_atomic_diagnostic_start), [E_MATCHED_ATOMIC_STARTS](#e_matched_atomic_starts), [E_LIVE_NONBONDED_CONTRACT](#e_live_nonbonded_contract), [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_GUARD_INTEGRATION_PREP](#e_guard_integration_prep), [E_LIVE_POLICY_CONSUMER](#e_live_policy_consumer), [E_GUARDED_CAPTURED_WORKER](#e_guarded_captured_worker), [E_CAPTURED_DIAGNOSTIC_START](#e_captured_diagnostic_start), [E_FULL_WINDOW_NATIVE_CONTROL](#e_full_window_native_control), [E_C338_INSTALLED_COMPOSITION](#e_c338_installed_composition), [E_SOURCE_DISPLACED_NATIVE](#e_source_displaced_native), [E_DUAL_NATIVE_STATE](#e_dual_native_state), [E_FROZEN_PAIR_CONTRIBUTION](#e_frozen_pair_contribution), [E_COUNTED_OWNER_LIFETIME](#e_counted_owner_lifetime), [E_ACTUAL_PREPARED_STATE](#e_actual_prepared_state), [E_BOUNDED_ORDINARY_LIFECYCLE](#e_bounded_ordinary_lifecycle), [E_EXACT_IMAGE_FASTPATH](#e_exact_image_fastpath), [E_SAME_FRAME_PAIR_REBIND](#e_same_frame_pair_rebind), [E_C374_JOINED_PACKAGE](#e_c374_joined_package), [E_STRONG_PREPARED_PHASE](#e_strong_prepared_phase), [E_STRONG_COMPLETE_CYCLE](#e_strong_complete_cycle), [E_CURRENT_JOINED_INSTALLATION](#e_current_joined_installation), [E_C377_MAINTAINED_PHASE](#e_c377_maintained_phase), [E_FROZEN_PHASE_AND_FAILURE](#e_frozen_phase_and_failure), [E_EXPLICIT_STICKY_REFINEMENT_PLAN](#e_explicit_sticky_refinement_plan), [E_ORDINARY_PAIR_ATTRIBUTION](#e_ordinary_pair_attribution), [E_PACKAGE_OWNED_INTEGRATION](#e_package_owned_integration), [E_DURABLE_COUNTED_ADMISSION](#e_durable_counted_admission), [E_REGISTERED_COUNTED_CONTINUATION](#e_registered_counted_continuation), [E_SEPARATE_SCREENING_NORMALIZATION](#e_separate_screening_normalization), [E_ACTUAL_STATE_AND_LINEAGE](#e_actual_state_and_lineage), [E_LONGER_ORDINARY_CONTROL](#e_longer_ordinary_control), [E_MATCHED_CANONICAL_LONG_CONTROL](#e_matched_canonical_long_control), [E_BACKBONE_SAVED_DENSITY](#e_backbone_saved_density), [E_MATCHING_BACKBONE_RECOVERY](#e_matching_backbone_recovery), [E_REFERENCE_SEQUENCE_ADJACENCY](#e_reference_sequence_adjacency), [E_INDEPENDENT_OPPOSITE_RECOVERY](#e_independent_opposite_recovery), [E_EXPERIMENTAL_BACKBONE_TRADEOFF](#e_experimental_backbone_tradeoff), [E_DISCRIMINATING_RECOVERY_PLAN](#e_discriminating_recovery_plan), [E_ORDINARY_RECOVERY_DIAGNOSTIC](#e_ordinary_recovery_diagnostic), [E_SAVED_RECOVERY_CONTEXT](#e_saved_recovery_context), [E_CURRENT_BACKBONE_STATE](#e_current_backbone_state), [E_LARGER_DECLARED_LINKS](#e_larger_declared_links), [E_LARGER_RECOVERY_WINDOW](#e_larger_recovery_window), [E_PARENT_GEOMETRY_TRANSPORT](#e_parent_geometry_transport), [E_CLUSTER_ACCOMMODATION_PLAN](#e_cluster_accommodation_plan), [E_PARENT_PREPARATION_RECOVERY](#e_parent_preparation_recovery), [E_EXISTING_COORDINATE_ADMISSION](#e_existing_coordinate_admission), [E_SAVED_RESIDUAL_MAP_REVIEW](#e_saved_residual_map_review), [E_LIVE_PARENT_TOPOLOGY](#e_live_parent_topology), [E_CHECKPOINT_MOTION_BINDING](#e_checkpoint_motion_binding), [E_EXECUTION_MOTION_BINDING](#e_execution_motion_binding), [E_PRIVATE_WHOLE_CONTEXT_JOIN](#e_private_whole_context_join), [E_MAINTAINED_FIXED_PARENT_CAPTURE](#e_maintained_fixed_parent_capture), [E_ORDINARY_PREPARATION_AVAILABILITY](#e_ordinary_preparation_availability), [E_SOURCE_LITERAL_PRODUCER_BOUNDARY](#e_source_literal_producer_boundary), [E_ORIGINAL_LITERAL_NATIVE_PRODUCER](#e_original_literal_native_producer), [E_TYPED_NATIVE_READER_CONTROLS](#e_typed_native_reader_controls), [E_READYSET_NAMED_REQUEST_COMPARISON](#e_readyset_named_request_comparison), [E_ORDINARY_CONTROL_OWNER_BOUNDARY](#e_ordinary_control_owner_boundary), [E_SIBLING_PLANE_NEIGHBORHOOD](#e_sibling_plane_neighborhood), [E_CAPTURED_CONTROL_ORDINARY_HANDOFF](#e_captured_control_ordinary_handoff), [E_CANONICAL_ORDINARY_ROOT_REPLAY](#e_canonical_ordinary_root_replay), [E_ORDINARY_NATIVE_WINDOW_SUPPORT](#e_ordinary_native_window_support), [E_CANONICAL_WINDOW_GEOMETRY_BASELINE](#e_canonical_window_geometry_baseline), [ordinary_source_context_w190](#ordinary_source_context_w190), [E_PAIRED_PHOSPHATE_SPANS](#e_paired_phosphate_spans), [E_SIMPLE_TWIST_REFERENCE](#e_simple_twist_reference), [E_CANONICAL_SIMPLE_TWIST](#e_canonical_simple_twist), [E_NAMED_HELIX_STATE_COMPARISON](#e_named_helix_state_comparison), [E_DECLARED_REGIONAL_TWIST_SUMMARY](#e_declared_regional_twist_summary), [E_INTERIOR_PAIRED_PREVIEW](#e_interior_paired_preview), [E_FIXED_FRAME_NATIVE_RECOVERY](#e_fixed_frame_native_recovery), [E_NATIVE_ENDPOINT_HANDOFF](#e_native_endpoint_handoff), [E_LIVE_PREPARATION_HANDOFF](#e_live_preparation_handoff), [E_MAINTAINED_NATIVE_PREPARATION](#e_maintained_native_preparation), [E_PARENT_EXECUTION_CONTRACT](#e_parent_execution_contract), [E_TYPED_LIVE_COLLECTOR](#e_typed_live_collector), [E_TYPED_PREPARATION_INPUT_BINDING](#e_typed_preparation_input_binding), [E_NATIVE_PARENT_SERVICE_COMPOSITION](#e_native_parent_service_composition), [E_SOURCE_CHEMISTRY_TRANSFER](#e_source_chemistry_transfer), [E_ORIGINAL_NATIVE_OBSERVATION_BINDING](#e_original_native_observation_binding), [E_LARGE_FIXED_FLANK_RECOVERY](#e_large_fixed_flank_recovery), [E_MAINTAINED_PARENT_BUILDER](#e_maintained_parent_builder), [E_LOCAL_TORSIONAL_DIAGNOSIS](#e_local_torsional_diagnosis), [E_INTRINSIC_LOCAL_ALTERNATIVES](#e_intrinsic_local_alternatives), [E_LOCAL_SEEDED_RECOVERY](#e_local_seeded_recovery), [E_ORDINARY_BINDING_TRACE](#e_ordinary_binding_trace), [E_REAL_CANONICAL_PARENT](#e_real_canonical_parent), [E_DICTIONARY_PARENT_BINDING](#e_dictionary_parent_binding), [E_LOCAL_PROPOSAL_CONSUMER](#e_local_proposal_consumer), [E_MAINTAINED_LOCAL_RECOVERY](#e_maintained_local_recovery), [E_CENTROID_STRESS_FAILURE](#e_centroid_stress_failure), [E_COLLECTIVE_PATH](#e_collective_path), [E_CORRECTED_FORCE_READBACK](#e_corrected_force_readback), [E_LIVE_COLLECTIVE_FORCES](#e_live_collective_forces), [E_COLLECTIVE_WARMSTART](#e_collective_warmstart), [E_STAGED_RECOVERY](#e_staged_recovery), [E_CENTROID_PATH_BOUND](#e_centroid_path_bound), [E_NATIVE_COLLECTIVE_TRIAL](#e_native_collective_trial), [E_REGISTERED_PHOSPHATE_READER](#e_registered_phosphate_reader), [E_NARROW_BACKBONE_SCOPE](#e_narrow_backbone_scope), [E_NARROW_BACKBONE_DONOR_GRAFT](#e_narrow_backbone_donor_graft), [E_NARROW_BACKBONE_NATIVE_CLOSURE](#e_narrow_backbone_native_closure), [E_NARROW_BACKBONE_RECEIVING_PREFLIGHT](#e_narrow_backbone_receiving_preflight), [E_ATOMIC_ACCEPTED_ENDPOINT](#e_atomic_accepted_endpoint), [E_REGISTERED_PHOSPHATE_ENTRY](#e_registered_phosphate_entry), [E_SEEDED_RECEIVING_WEIGHT_AUDIT](#e_seeded_receiving_weight_audit), [E_NATIVE_WEIGHT_OBSERVATION](#e_native_weight_observation), [E_CARTESIAN_ADP_RETURN](#e_cartesian_adp_return), [E_LIVE_ANISOTROPIC_RETURN](#e_live_anisotropic_return), [E_PHASED_PHOSPHATE_ADMISSION](#e_phased_phosphate_admission), [E_PHASED_PHOSPHATE_OUTPUT](#e_phased_phosphate_output), [E_PHASED_GEOMETRY_BOUND](#e_phased_geometry_bound), [E_FAILED_PROPOSAL_OBSERVATION](#e_failed_proposal_observation), [E_FEASIBLE_CAP_DIAGNOSTICS](#e_feasible_cap_diagnostics), [E_ALDER_SEED_RECEIVING_COORDINATED](#e_alder_seed_receiving_coordinated), [E_MATCHED_COORDINATE_WEIGHT_RECOVERY](#e_matched_coordinate_weight_recovery), [E_ENDPOINT_DENSITY_BOUNDARY](#e_endpoint_density_boundary), [E_COUPLED_SUGAR_SCOPE](#e_coupled_sugar_scope), [E_COUPLED_NATIVE_RUNTIME](#e_coupled_native_runtime), [E_EXPLICIT_NATIVE_FRAME](#e_explicit_native_frame), [E_COUPLED_SUGAR_INSTALLED_RECOVERY](#e_coupled_sugar_installed_recovery), [E_ENDPOINT_BASE_INSTALLED_RECOVERY](#e_endpoint_base_installed_recovery), [E_FIXED_ANCHOR_PHOSPHATE_REACH](#e_fixed_anchor_phosphate_reach), [E_FIXED_SUGAR_AND_MASKED_BOUNDARY](#e_fixed_sugar_and_masked_boundary), [E_REGISTERED_ZERO_OBSERVATION](#e_registered_zero_observation), [E_REGISTERED_DERIVATIVES](#e_registered_derivatives), [E_HELD_FREE_NATIVE_MOVEMENT](#e_held_free_native_movement), [E_D7_C8_COUPLED_SCOPE](#e_d7_c8_coupled_scope), [E_D7_C8_COUPLED_DERIVATIVES](#e_d7_c8_coupled_derivatives), [E_D7_C8_COUPLED_MOVEMENT](#e_d7_c8_coupled_movement), [E_REFERENCE_GUIDED_REFINEMENT_READINESS](#e_reference_guided_refinement_readiness), [E_ANCHORED_PAIR_REFINEMENT_HANDOFF](#e_anchored_pair_refinement_handoff), [E_3T18_JOINT_PHOSPHATE_CONSTRUCTION](#e_3t18_joint_phosphate_construction), [E_3T18_JOINT_PHOSPHATE_RECOVERY](#e_3t18_joint_phosphate_recovery), [E_3T18_CONDITIONAL_FRAGMENTS](#e_3t18_conditional_fragments), [E_3T18_INITIAL_ORDER](#e_3t18_initial_order), [E_3T18_EXCLUSIVE_ORDER_BOUNDARY](#e_3t18_exclusive_order_boundary), [E_3T18_FIXED_FLANK_CORE](#e_3t18_fixed_flank_core), [E_3T18_LOCAL_PAIRED_STEP](#e_3t18_local_paired_step), [E_3T18_INTERIOR_REDISTRIBUTION](#e_3t18_interior_redistribution), [E_3T18_FIXED_CROSSING_TERMINALS](#e_3t18_fixed_crossing_terminals), [E_3T18_MEASURED_CONSERVED_PARTIAL](#e_3t18_measured_conserved_partial), [E_3T18_MEASURED_TARGET_DUPLEX](#e_3t18_measured_target_duplex), [E_3T18_MEASURED_GRAPH_ADMISSION](#e_3t18_measured_graph_admission), [E_3T18_MEASURED_FIXED_BASE_RECOVERY](#e_3t18_measured_fixed_base_recovery), [E_899_CONNECTED_TEMPLATE_REOPENED](#e_899_connected_template_reopened), [E_889_LOCAL_END_ACCOMMODATION](#e_889_local_end_accommodation), [E_LOCAL_STACK_COMMON_IMAGE_INTAKE](#e_local_stack_common_image_intake), [E_SOURCE_CAP_CORE_AND_INDEPENDENT_PAIR_LIMITS](#e_source_cap_core_and_independent_pair_limits), [E_MATCHED_END_STACK_RECOVERY](#e_matched_end_stack_recovery), [E_PAIRED_END_CAP_BACKBONE_RECOVERY](#e_paired_end_cap_backbone_recovery), [E_SAVED_CAP_FAILED_DIRECTION](#e_saved_cap_failed_direction), [E_MATCHED_MOBILE_BASE_CAP_RECOVERY](#e_matched_mobile_base_cap_recovery), [E_END_FORCE_CONTEXT_889](#e_end_force_context_889), [E_DAMPED_END_CHEMISTRY_REFUSAL](#e_damped_end_chemistry_refusal), [E_JOINT_SUGAR_ATTACHMENT_STEP](#e_joint_sugar_attachment_step), [E_899_TWO_SIDED_END_FRAMES](#e_899_two_sided_end_frames), [E_899_ORIGINAL_FLEXIBLE_END](#e_899_original_flexible_end), [E_PAIRED_END_METHOD_AUTOMATIC_BOUNDARY](#e_paired_end_method_automatic_boundary), [E_3T18_PAIRED_JUNCTION_TEMPLATE_FINITE](#e_3t18_paired_junction_template_finite), [E_DONOR_REGISTER_REPAIR_STICKY_SCOPE](#e_donor_register_repair_sticky_scope), [E_DONOR_MID_DUPLEX_FINITE](#e_donor_mid_duplex_finite), [E_DONOR_NATIVE_CONTEXT_BOUNDARY](#e_donor_native_context_boundary), [E_DONOR_P1_NATIVE_ADMISSION](#e_donor_p1_native_admission), [E_DONOR_SEAM_FIXED_BASE_RECOVERY](#e_donor_seam_fixed_base_recovery), [E_TARGET_END_RECEIVER](#e_target_end_receiver), [E_TARGET_END_SINGLE](#e_target_end_single), [E_TARGET_COMBINED_CONTEXT](#e_target_combined_context), [E_TARGET_COMBINED_NATIVE](#e_target_combined_native), [E_PAIRED_PREPARATION_REPLAY](#e_paired_preparation_replay), [E_COMBINED_WORK_ONLY](#e_combined_work_only), [E_FULL_MODEL_FINISH](#e_full_model_finish), [E_PHOSPHATE_FINISH](#e_phosphate_finish), [E_INSTALLED_PAIRED_PREPARATION](#e_installed_paired_preparation), [E_899_MATCHED_NATIVE](#e_899_matched_native), [E_899_PHOSPHATE_RECOVERY](#e_899_phosphate_recovery), [E_899_PHOSPHATE_DIFFRACTION](#e_899_phosphate_diffraction), [E_DEC11_3T18_COMPLETE_FORCE_LIMITS](#e_dec11_3t18_complete_force_limits), [E_899_SECOND_CONSTRUCTION](#e_899_second_construction), [E_899_SECOND_RECOVERY](#e_899_second_recovery), [E_899_STICKY_END_CHECK](#e_899_sticky_end_check), [E_899_ANTI_EDGE](#e_899_anti_edge), [E_899_HAND_VALENCE](#e_899_hand_valence), [E_899_A1_LINKER_LIMIT](#e_899_a1_linker_limit), [E_3T18_FIXED_C1_REACH](#e_3t18_fixed_c1_reach), [E_3T18_NATIVE_RECOGNITION](#e_3t18_native_recognition), [E_3T18_NATIVE_COVALENT](#e_3t18_native_covalent).
**Last audit:** 2026-12-15, Linden, [W573](https://github.com/vecchioni-lab/NASolve/commit/77e2c3e93926122bda3bd69505630562b3032eda); Compared all 21,594 identity-image terms to the stationary manager and independent Cartesian measurements. The W572 graph and fixed subset have separate checks by Rowan and Hazel. A positive crystal-image control is still needed..

<a id="s06"></a>
### S06 — Demonstrate improvement against diffraction data

Compare repaired and unmodified models fairly, then determine where data support curvature and strand-specific motion.

**Delivered:** W34 public-reference and supplied-data MR controls retain exact observations/Free-R and show local geometry/diffraction tradeoffs; these are not repaired-MR success cases. Actual pair/native coverage, provider complement, hierarchy/scattering state and counted ownership are qualified through existing compiler and Cedar lifecycle owners. Default/native/zero equality, failure retention, relocated installed proof and original writer lineage are separate checks. W129/W131/W133 expose provider-dependent pooled summaries while retaining complete physical pair metrics and actual final-state observations; unclassified native remainder is not a semantic weighting policy. W132/W135/W138 complete unfiltered shared regressions at their exact pins; installed compositions and native executions retain separate evidence. W142 closes C402 at12016+293 passes/two native opt-in skips; final C404 completes at 12032+293 passes/two existing native opt-in skips. W136/W137 retain ordinary-versus-standalone chemical lineage and FFT/direct/fixed-normalization boundaries. No private policy, derivative/restart matrix or chemical adoption is promoted. W138/Cedar4f7aeb84 qualifies the explicit v8 100-cap ordinary coordinate route with complete source/installed/native gates. The earlier short route retains its original scope; neither cap proves convergence. W139 closes the matched native/core-only-zero/full matrix: exact zero/native output/history, passive full equivalence and common14-pair local benefit. Both line-search stops and repeated-coordinate normalization discontinuity remain separate limitations; no numerical policy is adopted. W140 reuses A72 periodic sampling on four existing ordinary ML maps at456backbone atoms, binding generation policy and own/common coordinates. All176Free-R indices are included: inspection-only, distinct from maintained metal MLHL capture; no threshold or density-guided motion. W141 qualifies Alder shared periodic-grid arithmetic in exact191-file relocated wheel and native bare imports; both reproduce3648W140own/common samples exactly. W142 closes exact Alder full6406+276 passes/no skips and421independent review checks; no new coefficient/data/phase policy or detector. W142 cold owner audit separates artifact integrity, coefficient-generation evidence, reader/frame compatibility and permitted use. Existing checkpoints/views and shared sampler are the future adapter owners; no new reader, threshold or motion policy. W144 cold ordinary/diagnostic join and owned-copy inheritance/relocation controls pass. R3 image-space interpolation differs by up to 0.28 sigma; direct Fourier agrees. Existing complete 855-atom ReferenceFrame plus shared sampler preserves 16,416 source-frame comparisons within 6.75e-14 sigma. No new objective, policy or acceptance. W145 exposes structured map stage/checkpoint/consuming ancestry through existing view resolution; standalone full/installed and focused Cedar adaptation pass. Legacy viewing stays compatible; producer coordinates, generation policy and frame equivalence remain unproven. W146 adds a read-only measured inspection snapshot over existing view/reference owners; 2061 full+234 subtests and 120 relocated installed+53 subtests pass. Genuine W138 compatibility over the installed combined owner preserves all inputs. Producer/frame evidence stays unassessed; W146 remains outside the frozen combined gate. W147 extracts exact native complex-array selection and descriptive headers:2070 full+234 subtests,129 relocated installed+53 subtests, source/installed native reads and exact19054-segment preview parity. Worker-v2 candidate binds executed helper bytes and passes2stale/change controls; it remains outside frozen combined integration. W148 reuses the exact W100 +5-degree canonical displacement with matching noiseless diffraction and fixed native refinement. Selected 204-atom RMS error falls 0.917427 to 0.029167 Å; endpoint-to-endpoint RMS is 0.026449 Å. Local covalent bonds recover, 126 sugar-volume signs survive, and Rowan independently reproduces the controls. Existing reference-link distortion remains explicit. W150 exact shared-base composition passes192 focused+37 subtests and the same source-free installed profile.348 package files, genuine two-checkpoint reads, saved W143 HTML and19054 native preview segments remain exact. Candidate bundle is ready for receiving-owner review; no active merge or new full-pass claim. W152 independent deposited5W6W opposite displacements recover from0.7641A RMS to0.05152/0.04653A; relaxed-reference drift0.01436A. Local232 bonds/363 angles,38 links,126 sugar signs and2569 common targets independently audited. Identical58 parallelity groups retain explicit source/boundary residuals; idealized matching data only. W153 deposited5W6W experimental comparison preserves5137 raw observations/507originalFree, but positive native filtering drops one work reflection. Endpoints approach relaxed control0.21485/0.14566A; reference itself moves0.52152A and Rfree rises~0.019. Geometry improves, strong B2P negative density remains. Common4629work/507Free endpoint arithmetic reuses saved F-model without refit; mixed outcome, not accepted repair. W155 prescribed complex-F contrasts at identical7554HKLs/3.06A show negative modeledP from displacement, Q excess and B mismatch separately, with zero control. Only3scatterers vary; full/group additivity≤4.82e-12 and direct/FFT≤1.18e-14. Hazel cold review passes with explicit missing original version-API capture. Common reference normalization is not ML difference-map sigma; no detector or experimental attribution. W157 reads84 archived native stages,15 minimizer records and18 scaling counts with independent Hazel review. Initial unscaled Rfree0.3207/0.3437/0.3376 becomes0.2413/0.2637/0.2624 at first bulk/scaling before XYZ; final0.2600/0.2579/0.2611. Reference hits100iterations in all5cycles. Existing report gains a verified inline stage plot; no new refinement. W159 completes one five-cycle ordinary-recipe diagnostic on the same undeformed5W6W source. Exact859atoms,2569initial bond/angle definitions,58pair/stack groups and5137effective observations/507originalFree survive;38links and126sugar signs remain. Selected drift0.591A versus0.522A; common Rwork/Rfree0.2264/0.2677 versus0.2392/0.2600. B2P B90.39→112.52 while own residual remains−8.38σ versus−8.09σ. This does not resolve the reference baseline; no opposite-start matrix or accepted repair. W160 closes the planned noiseless model-assisted three-case panel: one higher-B truth, 7554 common HKLs, 389 synthetic Free and 859 unchanged atom identities. Known position and B errors both give negative modeled-P density. Common truth-map samples are −3.11e−15/−0.804/−1.524 for zero/position/B; zero own-map normalization gives −1.624σ from numerical-scale residuals. Native formula/readback/direct-FFT checks and Hazel80-check cold review pass. No refinement, scale fitting, detector or experimental attribution. W161 cold review covers42residues,459backbone atoms at3states in4held maps (5508samples),41P versus38existingO3-P links, and unchanged4bond/angle families. A10C5-prime moves2.543A into higher ordinary density in both held sources; D2OP1 moves2.520A into lower density. All76printed weight trials fail the.015A first bond screen, requiring native fallback; final51pair distances contribute99.11% of pooled squared bond deviations, not energy/force. Reuses C395/C396 diagnosis; one posthoc A9-11 viewer added. No refinement or selector change. W162: Passive LS/ML observation reproduces all859 final atom records, both saved MTZ arrays and printed trials. Replay matches73returned states and the selected cycle5 weight7 frame. Geometry/combined local derivatives pass; data-only checks miss their prospective bound, so no finite profile runs. Both direct and FFT target/gradient restorations are exact. 194passive and120profile cold checks pass. Private diagnostic, not ordinary PostMR ancestry, a complete generic state serializer or accepted motion. Historical dihedral limit/top_out/slack are omitted; no complete six-family state claim. No tolerance retuning or new numerical-policy sweep follows. W163: Signed15degree tapered starts move205atoms2.288A RMS, up to4.79A. Default3A interpretation drops one3.836A O3P bond and4angles; that first attempt is held without fitting. Matched private4A interpretation retains38links,58complete planes, captured proxy definitions and fixed nonbonded exclusions. Five-cycle recovery reaches.758/.279A RMS; unchanged reference reproduces W152 atoms/maps exactly. Known canonical same-ASU links and noiseless matching diffraction only; no production cutoff change, automatic bond inference or symmetry-seam qualification. Original inherited torsion inventory is incomplete and explicitly qualified. W164: One matched further5cycle restart reaches.25257/.03972A RMS from the generator; no-op remains.01436A. Final Rwork/Rfree .0211/.0259 and.0086/.0100. All859atoms,38links,126sugar signs and7554raw/effective endpoint F/SIGF/Free tuples survive. Positive B2O3-prime remains1.41A away and a local angle deviates31.32degrees. Nine reconstructed managers have identical explicit443torsion/62plane policies through the existing live owner. 601cold checks;51offline view checks and6-model ChimeraX1.12 headless load pass. Five plus five cycles with a rounded-PDB restart, not uninterrupted10cycles or convergence proof. Low R values do not accept the positive distortion. Noiseless synthetic data and one target shape; reconstructed manager policy does not retroactively fill omitted optimizer fields. Browser/GPU/human review and broad repair remain open. W165 plans an enabled-by-default read-only backbone-fit check after usable refinement: high Rfree plus coherent atom-associated negative phosphate density or significant coherent positive backbone density. Separate detection, permissioned bounded trial and adoption; matched recovery/control and geometry/map/content review remain required. Planning only: no detector, operational thresholds, CLI flag, automatic displacement or checkpoint replacement. Density ambiguity/noise calibration and source/frame binding remain gates; W164 synthetic recovery is not experimental acceptance. W166 retains 38 known same-ASU backbone links, the 3.8359 A bond and four flank angles using the default-cutoff parent manager with identity-mapped displaced sites. Complete geometry/planes/torsion policies and fixed exclusions agree with independent 4 A controls; raw energy/gradient comparisons pass and parent restoration is exact. Three qualified dry-runs, seven energy calls, 77 cold checks; no refinement. Geometry-only returned-manager scope, not pre-fmodel integration, optimizer execution, automatic topology or accepted repair. Five setup refusals are preserved; native OP3 reordering requires exact atom mapping. No production source/schema/default change. W167 records user/Hazel/Rowan coordination: intact cluster rigid pose, then bounded coupled DNA opening/closing when needed, source chemical geometry/exclusions, neighboring-step/donor/width measurements and Alder A03/A07 recovery/assessment. Bridge linearity, cluster shape/local coordination/oxidation and count hypotheses remain distinct. Planning only. No dedicated width mode, cluster experiment, new target/default or combined-runtime qualification; W166 signed-bend geometry transport and FT_Hg descriptive evidence cannot qualify cluster accommodation. W168 carries parent-derived same-ASU chemistry through child-native diffraction preparation at the default 3 A cutoff. Two dry-runs pass 102 checks with exact initial Fcalc/Fmodel/masks and 7554 original tuples/389 Free; 38 links, the stretched bond/four angles and complete fixed geometry/policies remain. One admitted five-cycle native fit passes 39 cold checks and improves selected RMS 2.287991 to 0.271141 A (prior 4 A control 0.279044);RW/RF .0467/.0589. Local covalent RMS .007954 A/1.965877 deg, largest angle deviation 10.54 deg; all 126 sugar signs remain. Endpoints differ .008788 A RMS, not exact replay. One canonical signed synthetic control, private process-local wrappers, not an installed/ordinary workflow, new link inference, modified chemistry, cluster widening, symmetry-seam qualification or accepted repair. Native diffraction is constructed before chemical interpretation, so the former pre-fmodel description is superseded for this entry. Complete source topology and input-admission/execution integration remain separate gates; no further fit queued. W169 reuses audit_masked_endpoint and rebind_pair_recipe on actual W168 source/candidate bytes. Real displacement and no-op pass; eight altered children are refused by the endpoint owner, while generic rebinding keeps its intended B-change and unrestricted-coordinate scope. Source 27 / existing installed C407 29 checks pass with exact scientific readback; five owner modules are byte-identical. No missing fixed-B/Q helper was found, no product code changed and no native call or fit ran. Cold byte/mask binding only. Supplied coordinates are saved three-decimal PDB points; the 5 A audit bound is declared posthoc and does not authenticate the original unrounded proposal or prospective admission. A fresh seven-pair recipe exercises binding only and does not replace executed native restraints. Existing installed-package replay is not a fresh installation qualification. Source chemistry/site symmetry, native topology/exclusions, fresh diffraction, callback lifetime and ordinary ancestry still require supported integration. W170 completes descriptive review of six saved W164 maps, 44 backbone atoms and four coordinate states per map, with 108 checks and unchanged observations/Free. This is model-assisted synthetic evidence, not an independent validation or experimental detector calibration; see E_SAVED_RESIDUAL_MAP_REVIEW. W172 completes one private Phenix2.2.1-6174 dry-run after declared-topology admission, retaining child diffraction during parent interpretation and original observations/Free. No refinement, physical-recovery or independent child-diffraction comparison; no repeat fit queued. W173 binds a saved canonical preview to an exact selected/current checkpoint and its anchored model, observations, ordered restraints and declared phases. It rechecks inputs around strict endpoint replay and supports a context pin for a fresh dispatch read. 138 focused plus 6 subtests and the same relocated/source-free installed suite pass; 25 added cases include selection drift, input races and old-path-gone relocation. Read-only admission only; no native hook, run lock, schema migration or scientific acceptance. W174 joins W173 to Cedar-owned frozen execution requests, distinguishing parent/candidate model roles and ordered inherited/adapted/extra restraints, phases and generated round parameters.159 focused+6 subtests and relocated installed tests pass;21 new cases,223 cold checks on real C412 v3/v7 requests and17 synthetic supported-reader checks in both source and installed contexts. No native call, chemical admission, lock or ordinary motion qualification. W175 reuses W172 source/candidate, original genuine v3 request and actual saved manager views.64 cold binding checks plus28 maintained named-proxy checks preserve60 moving/799 fixed atoms and all captured definitions across moving/boundary/fixed partitions; boundary2 bonds/8 angles/6 dihedrals/2 parallelities. A separate diagnostic request only tests standard round-parameter naming with all4 input hashes unchanged. No native call, new motion/refinement or fabricated ordinary history; C128 chemical qualification remains NOT_ESTABLISHED. W176 completes one maintained Phenix2.2.1-6174 fixed-coordinate capture:859 atoms,42 complete effective monomer mappings,38 independently declared backbone links,51 explicit soft distances and213 custom requests. All8 named proxy families equal the W172 parent;17 cold checks pass. Explicit full-model mapping disables NCS restraint copying for this capture. No fit, motion, ordinary ancestry or chemical acceptance; C128 remains NOT_ESTABLISHED. W177 adds a read-only exact-parent preparation-availability adapter, consuming Cedar authenticated registry/publication results once.20 cases (18 fail-before),179 focused+6 subtests and the same relocated installed suite pass;95 packaged modules,6 helps/pip check. Real C412 owner read preserves14 inputs and reports model/restraint/source-literal fields available, native-index policy absent; source and selected prepared model hashes differ explicitly. No native call, descendant/motion admission or chemical approval. W178 reuses canonical source selection and the maintained source-literal producer for20 declared pairs/38 stacks and20 retained planes.17 selection/relocation/drift checks plus5 native-readback checks pass: compiled PHIL equalsW172,all213 supplied requests match W176. Source policy remains source-indexed and is correctly refused as C128 native authority. No ordinary PostMR context/history invented, product code changed, native call or refinement. W179 completes one maintained Phenix2.2.1-6174 original-literal fixed capture (1.71s;859atoms/42fullmonomers). Full literal artifact producer refuses captured flat interpreter controls. An explicit diagnostic literal/plane input partition reproduces W172 C21 PHIL and all213 W176 requests;15 binding/compiler checks and14 native mechanics checks pass,38links+51softMATCH. All settings remain bound; no native policy relabelling, supported artifact publication, ordinary ancestry, fit or motion admission. W180: Cedar integrates typed capture roles and four reviewed reader controls with unchanged compilation of 213 terms. 30 new/310 focused/89 relocated installed candidate checks pass; Rowan reports 219 integration checks. Ordinary execution remains refused. W181: Cedar integrates the opt-in atom-identity-bound PDB padding comparison. 247 focused source and247 relocated installed checks pass; saved C464/C467 replays preserve legacy outcomes. Rowan separately reports fresh13-component C471 publication and cold relocation selecting actual ReadySet output. W182: Three saved-W180 probes plus30 existing typed tests pass (33 total). Public PostMR intake refuses before acquisition/request/process; exact compiled restraint context reproduces; controls cannot enter its grammar; existing synthetic dispatch freezes all4 ordered PHIL files and deliberately returns97 without native execution. W185 authenticates both real C403/C475 requests:10 checks over41 frozen files pass. Original postmr/model, diffraction, five-cycle settings, v3 runtime/code, projection and terminal fixture agree; only one seven-atom B:4 PDU plane at0.10 A and declared paths differ. Four restored dataset hashes and unchanged selection verify; no native run or child-outcome claim. W190 binds derived original canonical source connectivity separately from checked preparation;121 links match saved native capture,128 source and128 installed checks pass. W191 adds the shared Q15 exact paired-phosphate report with local missing-site results; it does not qualify helix opening or choose a bend target. W192 establishes the source-defined simple-twist orientation convention with independent public reference controls; no runtime promotion or motion acceptance. W193 supplies shared canonical simple-step twist with exact atom/fit provenance, independent missing quantities and current-reference public readback; this is measurement, not bend acceptance. W194 supplies explicit named-state span/twist deltas with unmatched/changed sites and directed adjacency retained; saved signed 5W6W recovery illustrates span insensitivity and residual local twist. W195 adds declared regional step summaries with missing coverage and near-zero/wrap limits; regional cancellation reinforces the next local repair/admission gate. W196 extends the existing replayable initializer to an explicit registered interior whole-pair window with two fixed flanks and declared nonuniform weights; native retention/recovery remains separate. W197 retains7554 original synthetic observations/389Free and neutral control across three five-cycle native runs. Small Rfree and coordinate RMS do not override the remaining local chemical cost; no experimental acceptance. W207 tests one predeclared +25-degree Cartesian-Y interior profile with both flanks fixed: maximum initial atom displacement4.96184 A;205 movable/654 fixed. One Phenix2.2.1-6174 preflight and five-cycle/100-cap XYZ fit pass39/41 cold checks. Interior RMS1.76560->0.12238 A;boundary bond RMS0.55659->0.01657 A. All859 atoms,124 phosphate atoms,126 sugar signs,38links,213explicit terms,source chemistry and original7554/389 observations/Free retained. A11 OP2-P-O5 angle77.42 vs108deg and A14 O5-C5 bond1.303 vs1.418A remain;synthetic RW/RF0.008515/0.009151 does not establish accepted geometry. Read-only W207 saved-map inspection passes46 checks on2 arrays/44 backbone atoms, preserving7554 F/SIGF/Free tuples and389 Free flags. A11 O5-prime generator/recovered difference samples+0.948/-0.215 own-map sigma;A14+8.268/+0.982. Ordinary-map samples are higher at both misplaced sites. Red-at-atom alone misses important local geometry; no detector threshold or experimental claim. W209/W210 separate local torsional alternatives from a straight interpolation path. Frozen chemistry/work-only scoring gives A11 joint improvement and an unresolved A14 tradeoff; no automatic selection or general repair claim. W211/W212 four matched five-cycle arms show both intrinsic shoulder seeds survive together; residual geometry remains explicit. W213 separates genuine construct/motion/source identity from absent ordinary checkpoint ancestry. No new product runtime or ordinary authority. W214 binds a genuine canonical PostMR root but finds no independently declared motion. W215 explicitly binds dictionary-only native source with225/225focused tests and19real-source checks; no dummy restraint or ordinary execution authority. W217 completes one matched installed-seed receiving fit. Both local corrections survive saved-PDB rounding with original chemistry/data/fixed context retained; full local P-centered bond/angle readback within1.77native sigmas. Global scientific closure remains open. W219 performs the requested true10Acentroid stress once. Source/content/data survive but five-cycle recovery fails sugar handedness and large local geometry/R gates. Preserve the rejected endpoint; shorter link distances alone are not closure. W220 preserves sugar signs on five fixed whole-residue poses. W221 resolves all24 raw derivative discrepancies through the existing Cedar plane correction; actual refinement already uses it. No new optimizer, accepted large repair or ordinary activation. W222qualifies live corrected forces; W223capped6Dgeometry warm-start plus W224matched5cycle receiving retains126sugarsigns and recovers synthetic data, with explicit remaining moving outliers. W225necessary fixed-flank path bound motivates window feasibility before larger targets. W226 maintains the bounded6Ddriver with exact points/units, accepted-step history, hard callback budgets, derivative/restoration gates and installed-native parity. It does not write/qualify rounded coordinates or grant ordinary/scientific permission. W227keeps a declared measurement core stable inside a larger complete motion mask; bounds/fixed atoms remain checked across all editable atoms.392/392tests and saved-endpoint parity; no expanded-window execution. W229confirms the current205atom core has no wider two-fixed-flank interval within its frozen seven-pair route declaration;13cold checks/3anchor-release refusals. No coordinates or native run. W230 measures adjacent same-strand ring-plane orientation, normal spacing and lateral placement through existing frames;116source/116installed tests and six saved-state readbacks. Default reports unchanged; this is descriptive internal stacking, not closure or acceptance. W231 distinguishes the canonical central crossover from ordinary stacking:22coldchecks,~82degree seam planes and2.795AO3-P. No whole-pair anchor release or new native run. W232 binds6connecting-backbone atoms/856held atoms to the real child and authenticated native support,23coldchecks. No coordinate change or new native experiment; full image-force receiving remains Cedar-owned. W233 composes internal stacking with existing named-state correspondence;125source/125installed and254cold checks per context. Default reports unchanged; no native run or motion admission. W234 records a six-atom donor graft: closed seam but 16.45-sigma fixed-sugar bond strain, with all rings/856 other atoms held. No fit or acceptance; local boundary forces must accompany seam closure. W235 closes the same original seam to1.61303A in one capped six-atom native geometry trial with all856other atoms/BQ held; local and image bond/angle targets recover, torsions remain explicit. Three derivative audits and34cold checks pass; no diffraction fit or acceptance. W236 binds the saved candidate to a fresh native capture and two matched complete-force receiving preflights;17coldchecks, exact six-atom mask/BQ and original data. No fit; replay existing passed preflights when coordinator clears execution. W237 reuses the installed density inspector on the real saved source map and W235 coordinates:14coldchecks,18atoms/31meshes, no candidate map or refinement. Mixed map support stays descriptive; Free-R-containing maps never become a search score. W240 provides an installed opt-in native-phosphate route through existing Cedar image chemistry. Complete preflight/one-cycle fit preserves fixed source-frame context and data;261 source/261 installed checks. Chemical recovery remains unaccepted. W241 completes the paired original-vs-W235 seed receiving question under the same requested native recipe: local seed geometry survives five cycles with all fixed context/data preserved. Effective native weights differ strongly; this is not an isolated basin test or scientific acceptance. W242 makes W241 adaptive-weight evidence reproducible through a read-only source-pinned observer:278 source/278 installed tests and exact10-cycle saved-log parity. Existing Cedar fixed-unit ownership and its narrower counted-cycle limits remain explicit. W250 optionally binds dedicated phases and complete atom-keyed fixed scattering to the initialized native MLHL state and actual coordinate-target objects.213 source/213 relocated installed tests and source/installed preflights pass;859atoms/1151original reflections andHL/59Free exact, source PDB unchanged. One preflight-only stop is available; no phased fit at W250 and no scientific acceptance; W251/W252 are later evidence. W251/W252: actual phased six-role refinement and output guards qualified after an output-only compatibility fix; all raw atom records reproduce the failed original. The gap shortens but phosphate/sugar strain remains, so technical completion is separate from chemical repair. Exact phases, Free-R, fixed scattering and fixed context survive; no accepted candidate. W253: one original-parent geometry+tether trial reaches a near-target O3-P distance but significant boundary/oxygen-angle strain persists. A proposed unconstrained step exceeds the1.5A guard after12accepted steps; failed-last-step derivatives and1789independent checks pass. No convergence, candidate, feasible-bridge claim or automatic bound expansion. Three-state headless view preserves failed origin and exact source bindings. W255 records the completed coordinated2A cap comparison and separately bounded projected search/basis audit. Geometry improves but projected residual5.1565 and infeasible PDB rounding prevent a candidate. Alder pure helpers are independently reviewed at7c2e1c41; no Willow default/integration change or duplicate native run. Coordinated Alder follow-up reported at W258: a separately source-qualified constructed seed retains P-O3 1.615A and C3-O3 1.448A after the exact W252 receiver; no scientific parent/fdp because density remains weak. Broader DNA XYZ/groupB has native zero-cycle initialization only; no Willow native repeat. W288: two complete five-cycle Phenix2.2.1-6174 local experiments at identical observed(1,1,1) coordinate coefficients. Original seam2.824291→1.615904A;seed1.614199A. Max endpoint difference0.061131A/six-atom RMS0.033591A. Original local bond/angle maxima0.509/1.830sigma;residual torsions2.97sigma. Rwork/free~0.312/0.369;not accepted. W290 binds both W288 endpoint maps to1909 indices/124 Free-R, writer state and exact written model sites;20cold checks pass. Both show P near2.52sigma but weak/negative sugar samples. Historical1902-reflection map stays unmatched context. No new coefficients/refinement or scientific selection. W293: 19-atom/57-variable complete-native finite differences pass at two points and two steps (460 evaluations); all six C1-dependent groups and original proxies retained, 843 atoms held, 1785 work/124 Free unchanged. Raw 7991-row packing capture repeats; full-capture reviewer correctly refuses the partial live envelope. Isolated runtime imports fix current Cedar/Willow composition. Final-source 3013 tests +234 subtests and175 relocated-installed focused checks pass; installed native dry-run reaches unchanged strict-frame refusal (~1e-14 arithmetic), not a completed product preflight. No fit. W294 exposes exact/native-roundoff as an optional frozen request policy; omitted ML/MLHL defaults unchanged. Installed ordinary ML preflight now completes0cycles with862 atoms,1909 reflections/124Free, byte-identical candidate and57 exact parallelity groups; hooks restored and worker stopped. 3025 tests+234subtests(no skips),187 relocated-installed checks. Native19-atom scope and refinement remain separate; no new tolerance or force. W295 receives the exact Alder shared source reader from2a25f57c72ba5038688ec42812066551e2a968a0 and removes the maintained phased guard inline duplicate. Source policies, native pins and actual-target/scattering checks unchanged. Installed guard exactly reproduces pinned W252 source reading on1151FTobservations/59Free/allHL/crystal. 3041 tests+238subtests(no skips),203 installed focused+4subtests; no child execution/refinement in the data comparison. W296 adds explicit unphased 19-atom coupled-sugar admission while retaining the six-atom default. One installed five-cycle/100-iteration-cap Phenix 2.2.1-6174 fit closes the 5W6W-derived canonical endpoint gap from 2.82429 to 1.61293 Å; common-subset local angle maximum improves 1.82973 to 0.57094σ. All 862 atoms, six sugar hands, original proxies, 843 held coordinates/BQ and 1909 observations/124 Free-R survive. Rwork/Rfree 0.312951/0.366145, unselected. C1-to-held-base plane distances improve; four own-map FFTs/62 meshes retain weak sugar density. 3073 tests +238 subtests, no skips; 220 relocated-installed checks; installed preflight/fit, three-model ChimeraX1.12 headless and35 cold checks pass. W297: explicit canonical endpoint-base release through the existing installed receiver;37/825 local scope, preserved BQ/proxies/sugar hands, raw post-exit packing and matched own-map/plane review. Geometry gain does not close density or packing gates. W298 audits all42 nucleotides on unchanged saved maps and reconstructs FMODEL from saved atomic/mask/scale components. Base weakness is model-wide and already present in the forward model. Ten completed-report FFTs, anchored hashes, exact common1909/124 data/Free tuples and figure readback pass; no fit or scientific acceptance. W413 reads the real canonical refine-005/refine-007 return through the existing observer with an explicitly pinned newer Birch history reader. The unchanged installed Willow v14 refusal is retained; no restart, recut or chemical admission is added. W419 compares the saved reference-guided 3GBI bend against two rigid controls with identical atoms and working observations. Modest overall signal gain, highest-band non-improvement and all original withheld indices remain explicit; no native refinement or closure claim. W439-W440 compare seven interior profiles and recover the zero/late siblings with100 backbone atoms mobile. Small work-data preference survives matched recovery; bases, C1 sites and junction endpoints held. This is a search result, not independent validation or a density-aware solution. W441/W442 qualify fresh combined native chemistry and release205interior atoms in two matched100iteration recoveries. Endpoint frame relation and12local joins survive; local turning smooths but working CC drops in both. Some contacts/stack spacing remain strained, so further geometry alone is not the selected next gate. W443 identifies the exact next receiver/context boundary from existing owners; no native run or public scope expansion. Registered endpoint masks and existing Free-inclusive display maps cannot silently qualify the205-atom interior data search. W444 qualifies the actual work-only native gradient on both saved models; W445 verifies a late-profile common-descent direction and retains the finite strain and PDB-rounding refusal. No infinitesimal gain is promoted as material repair. W446 compares one identical staged bend under geometry-only and fixed work-coupled flexible recovery. Component scores before/after writing, local chemistry, held identities, original limits and stopping are retained. This is a private diagnostic, not ordinary admission. W447 gives the other W442 sibling the identical W446 work-coupled treatment, retains both source identities and reports the score/chemical comparison without repeating the earlier trajectory. W448 qualifies three work-only unweighted residual maps and a fixed-source all14phosphate readback. Signed coefficients, native scale, original Free exclusion and independent Fourier sampling pass; no calibrated density trigger or movement is implied. W449 holds every atom fixed and fits only native overall scaling:11/14phosphate signs change. This establishes conditioning as a necessary map-context check for the present model, without selecting a bend or calibrating a trigger. W450 compares both saved recovery siblings under the same frozen source tensor and scalar. Both molecular gains persist, but their return scores are nearly tied; this does not select a bend profile. W454–W457 severe ideal31→3T18 pilot retains a30deg bend and work gain after matched fixed-base backbone recovery, but retrospective crystal-frame readback refuses the tested labelled placement; no scientific milestone closure. W462–W463 demonstrate terminal reach with held junctions, then retain all five bend fractions and show why neighbour packing and base orientation must enter receiving before isolated recovery. W475-W476 preserve a within-cap two-phosphate construction and one over-cap native recovery. The separate matched ordinary return retains enclosures/all179 links and improves local exceptions, without resolving placement or all sugar/pair geometry. W477-W479 qualify complementary physical coverage and preserve a disconnected joint MR return, installed chain-label refusal and native search-order boundary; no new assembly or bend accepted. W480 qualifies the known-partial coordinate route with a synthetic control, then retains eight disconnected experimental cores and the separate atomic-B limitation. No core is adopted. W481: Four source-measured local paired-step controls from refine018 preserve original typed sequences/pairs and fixed exterior; all fail packing/closure/enclosure.183-309 internal contacts, maximum links6.24-8.65A. Best squared work residual improves.21865->.20665 while absolute residual worsens.46253->.47211.13689 independent checks; no native recovery/model selection. W482: Held-terminal interior candidate improves squared work score only; exact zero, all179 enclosures and no screened contacts retained. Net terminal turn invariant.10699 checks. W483: Fixed-crossing terminal candidate improves both work residuals, all179 enclosures/orders and zero screened contacts retained. Net chord+0.726deg, pair-normal-3.664deg; separate descriptors.11363 checks. W484: Twenty sequence-exact measured pairs versus matched drawing,820atoms each;four actual work-only ranks each; measuredrank2 agrees withW459rank3 at2.45A sugar RMS.120/186sites,all six crossovers incomplete;source3.956A gap retained.10696checks. W485: Target-sequenced measured arm:14Coot base rebuilds,1265matched atoms,676backbone atoms held. One actual search,4ranks; leading5.23/2.41A crossings but63between-arm clashes and15stretched physical links.28076checks; no adoption. W486: Nine held-sugar grafts fail a necessary span bound. Actual native default admits334/358 links; private graph-audited6.08A recognition admits358 bonds,1432angles,1074torsions with no extra covalence. Zero optimization. W487: One full-periodic fixed-base200-iteration cycle closes358 bonds and clears132 screened contacts; written4.448A exceeds declared3.83A allowance. All558 single-molecule sugar signs survive, but3P enclosures and6named orders fail. No adoption. W531–533: source-bound 899 paired-end native diffraction, 20-atom phosphate recovery and matched continuation verify the first interface and local covalent benefit on original 1,881/88 observations. Whole-model REVIEW and ordinary-root limits remain. One P65 search returns a leading pose only 0.3287 Å from W533 with work .5388→.5372; all four ranks and actual image-network costs retained. At fixed W533 XYZ/B/Q the unsaturated native procedure changes work .5387→.5070 and frozen original-test residual .4685→.4397; independent arithmetic replays exactly. Matched P61 search retains four ranks; leading LLG 51 / work .5530 versus P65 63/.5372. Actual P61 network gaps remain 12–32 Å; conditional fixed-body evidence favors P65. Manual donor gives19.9/472; four direct Phenix controls retain original flags/graphs but expose saturated scaling. Whole repaired-model relocation does not improve its matched sibling. One current8N P65 search yields11.2/79; all four ranks and actual networks retained. Primary has97 external short contacts and18.94–20.93Å intended gap. W542 fixes W533 XYZ/B/Q and uses1881 original working rows only. Native observation normalization reproduces the prior unsaturated scale solution to numerical precision (.5070 amplitude/.3989 squared residual); no original test read, coordinate change or acceptance. Frozen plain work-only Fo-Fc coefficients and explicit Coot display are recorded. W543 completes the installed prepared-source execution and portable written REVIEW child on corrected 899, retaining 119 links, 7,951 native definitions, 51 additions, original 1,881/88 flags and the repaired first interface. Prior root/preflight remains unchanged; broader policies, ordinary adoption and the full network stay open. W544 retains all119-P support, phase-omission, regional elemental-P and exact path controls on1881 fixed work rows. Primary A2-A4 remains ambiguous; secondary F3 supplies only a conditional interior direction. No atomic model or new refinement is inferred; three source-bound viewers and independent arithmetic checks are retained. W545 carries one density-informed complete-atom F3 hypothesis through bounded local geometry and the released prepared-source XYZ child. Partial directional survival and cleared sugar strain are verified; native R changes remain small and mixed. Old-map readback, original flags, actual written geometry and two fixed-density views remain linked; no model adopted. W546–W554 compare two fully rebuilt 8N structures and the unchanged repaired model in the released prepared-source path. The complete 9N donor shape retains a large native R improvement with the target nick. Work-only tests quantify scale, hand, conditional disorder, whole-body placement and a collective deformation. A locally paired A/F graft retains a strained F-side sugar attachment. One matched Phenix XYZ cycle gave native Rwork/Rfree 0.3361/0.3520 versus 0.3784/0.3565 from the same coordinates with isotropic B. All 2,562 fixed tensors survived native interpretation and writing. The two children differ by 0.119 Å RMS at C1′. The original 119 joins and seven 5′ hydroxyls were preserved. W557 compared end restraints to a matched native control. The small difference in Rfree leaves the chemical hold in place. W559 observed an improved map average despite an unacceptable clash in the F2 half-turn probe. W562 retains the hand edit and tight return as separate diagnostics. An improved face still needs local density and chemistry. W567 compared three eight-cycle 7U3O refinements on 8,341 working and 443 historical test rows. Native Rfree and original intensity error favoured different starts.

**Closure audit:**

- Use identical observations, Free-R flags, phase policy, refinement budget and unrelated restraints for candidate and no-repair siblings; report contacts, geometry, maps, Rwork/Rfree and tradeoffs.
- Do not reject a deformation solely on initial/early Rfree. Compare raw, optionally smoothed and post-Phenix states after a predeclared matched restraint-driven recovery window; retain non-monotonic trajectories and unsettled-budget outcomes without claiming convergence or irrecoverability.
- Preserve explicitly required sequence/connectivity/content through recovery. Apply the user-declared0.30 post-recovery project review gate to named Rwork/Rfree: worsening final Rfree requires map review even below0.30; above-threshold values trigger structural and alternative-cause diagnosis, not automatic sequence/topology changes or a universal geometry diagnosis.
- Run compatible forward and reverse shape benchmarks plus healthy/wrong-connection controls. Freeze trial policies before Rfree; density interpretation must distinguish displacement from occupancy/ADP/model errors.
- Blunt and asymmetric-orientation trials retain matched observations/Free-R and independent bends/maps; calibrate inconclusive outcomes rather than force alignment or a statistical winner.
- Final B09 geotest gate: intended altered-arm symmetry contacts survive matched refinement with defensible geometry/density and reported Rwork/Rfree; preserve junctions and healthy 21-bp arms. No visual-only closure or repeated Rfree-driven tuning.
- Before advertising the sticky-end option, pass matched enabled/disabled controls, off-path compatibility, fresh-parent/manual/Doctor intent retention and honest refusal/review outcomes for each supported mode. Plane-only and unsupported cases remain visibly distinct; restraint satisfaction alone does not prove partner assignment.
- Follow the S04 refinement_handoff_plan: temporary strained pairing/backbone geometry can be a usable construction result. Check technical entry and preserve the imposed bend with explicit anchors, then assess geometry and diffraction after a bounded existing NASolve/Phenix recovery. No guaranteed rescue, silent scientific promotion or weakening of hard source/chemistry guards.
- For inferred routes, bind density to actual model/data/frame and distinguish work-only adaptive evidence from display maps containing test observations. Compare matched recovered siblings; low R alone cannot accept lost atoms, wrong sequence or unsupported connectivity.

**Next action:** Retain the inspected 004 parent and both stopped continuations. Do not repeat the same pull. Use the direct donor-shaped target as the reference for an A/F repair that can move F-side sugar and base frames together. Qualify target covalency, all three periodic interfaces and packing before matched data refinement. Preserve the work-trained scale history and prior test exposure. Raw orientation/overlap, actual grouped-ADP refinement, 3T18, X11 and the user walkthroughs retain distinct queues.
**Evidence:** [E_MR_LOCAL](#e_mr_local), [E_PUBLIC_REFERENCE](#e_public_reference), [E_NATIVE_CALLBACK](#e_native_callback), [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_PAIR_KERNEL_COMPOSITION](#e_pair_kernel_composition), [E_PAIR_MODEL_ENTRY](#e_pair_model_entry), [E_PAIR_NATIVE_INVENTORY](#e_pair_native_inventory), [E_PAIR_COVERAGE](#e_pair_coverage), [E_COMPILED_PAIR_DECLARATIONS](#e_compiled_pair_declarations), [E_NATIVE_PAIR_OBSERVER](#e_native_pair_observer), [E_MISSING_PAIR_ARITHMETIC](#e_missing_pair_arithmetic), [E_PAIR_PROVIDER_SELECTION](#e_pair_provider_selection), [E_SELECTED_PAIR_FORCES](#e_selected_pair_forces), [E_PROVIDER_NORMALIZATION](#e_provider_normalization), [E_COUNTED_CONTRIBUTION](#e_counted_contribution), [E_DUAL_NATIVE_STATE](#e_dual_native_state), [E_FROZEN_PAIR_CONTRIBUTION](#e_frozen_pair_contribution), [E_COUNTED_OWNER_LIFETIME](#e_counted_owner_lifetime), [E_FULL_SOURCE_C366](#e_full_source_c366), [E_ACTUAL_PREPARED_STATE](#e_actual_prepared_state), [E_BOUNDED_ORDINARY_LIFECYCLE](#e_bounded_ordinary_lifecycle), [E_EXACT_IMAGE_FASTPATH](#e_exact_image_fastpath), [E_SAME_FRAME_PAIR_REBIND](#e_same_frame_pair_rebind), [E_C374_JOINED_PACKAGE](#e_c374_joined_package), [E_STRONG_PREPARED_PHASE](#e_strong_prepared_phase), [E_STRONG_COMPLETE_CYCLE](#e_strong_complete_cycle), [E_CURRENT_JOINED_INSTALLATION](#e_current_joined_installation), [E_C377_MAINTAINED_PHASE](#e_c377_maintained_phase), [E_FROZEN_PHASE_AND_FAILURE](#e_frozen_phase_and_failure), [E_EXPLICIT_STICKY_REFINEMENT_PLAN](#e_explicit_sticky_refinement_plan), [E_ORDINARY_PAIR_ATTRIBUTION](#e_ordinary_pair_attribution), [E_PACKAGE_OWNED_INTEGRATION](#e_package_owned_integration), [E_DURABLE_COUNTED_ADMISSION](#e_durable_counted_admission), [E_REGISTERED_COUNTED_CONTINUATION](#e_registered_counted_continuation), [E_NATIVE_WRITTEN_MODEL_BINDING](#e_native_written_model_binding), [E_ORDINARY_COUNTED_OWNER](#e_ordinary_counted_owner), [E_PROVIDER_GEOMETRY_SUMMARIES](#e_provider_geometry_summaries), [E_COUNTED_CHEMISTRY_COEXISTENCE](#e_counted_chemistry_coexistence), [E_SEMANTIC_PAIR_GEOMETRY](#e_semantic_pair_geometry), [E_FULL_SUITE_PREREQUISITES](#e_full_suite_prerequisites), [E_FINAL_PAIR_GEOMETRY](#e_final_pair_geometry), [E_ORDINARY_PAIR_CONTINUATION](#e_ordinary_pair_continuation), [E_FULL_C391_AND_COEXISTENCE](#e_full_c391_and_coexistence), [E_SEPARATE_SCREENING_NORMALIZATION](#e_separate_screening_normalization), [E_ACTUAL_STATE_AND_LINEAGE](#e_actual_state_and_lineage), [E_LONGER_ORDINARY_CONTROL](#e_longer_ordinary_control), [E_MATCHED_CANONICAL_LONG_CONTROL](#e_matched_canonical_long_control), [E_BACKBONE_SAVED_DENSITY](#e_backbone_saved_density), [E_SHARED_GRID_SAMPLER](#e_shared_grid_sampler), [E_SHARED_GATES_MAP_BOUNDARY](#e_shared_gates_map_boundary), [E_MAP_FRAME_COMPOSITION](#e_map_frame_composition), [E_SHARED_C406_COMPATIBILITY](#e_shared_c406_compatibility), [E_MAP_SELECTION_ORIGIN](#e_map_selection_origin), [E_INSPECTION_SNAPSHOT](#e_inspection_snapshot), [E_COEFFICIENT_SELECTION_HEADERS](#e_coefficient_selection_headers), [E_MATCHING_BACKBONE_RECOVERY](#e_matching_backbone_recovery), [E_SHARED_INSPECTION_COMPOSITION](#e_shared_inspection_composition), [E_INDEPENDENT_OPPOSITE_RECOVERY](#e_independent_opposite_recovery), [E_EXPERIMENTAL_BACKBONE_TRADEOFF](#e_experimental_backbone_tradeoff), [E_DENSITY_SCATTERING_COUNTEREXAMPLES](#e_density_scattering_counterexamples), [E_POST_DEFORMATION_RECOVERY_PLAN](#e_post_deformation_recovery_plan), [E_NATIVE_RECOVERY_STAGE_HISTORY](#e_native_recovery_stage_history), [E_DISCRIMINATING_RECOVERY_PLAN](#e_discriminating_recovery_plan), [E_ORDINARY_RECOVERY_DIAGNOSTIC](#e_ordinary_recovery_diagnostic), [E_MODEL_ASSISTED_DENSITY_CONTROLS](#e_model_assisted_density_controls), [E_SAVED_RECOVERY_CONTEXT](#e_saved_recovery_context), [E_CURRENT_BACKBONE_STATE](#e_current_backbone_state), [E_LARGER_DECLARED_LINKS](#e_larger_declared_links), [E_LARGER_RECOVERY_WINDOW](#e_larger_recovery_window), [E_DEFAULT_BACKBONE_CHECK_PLAN](#e_default_backbone_check_plan), [E_PARENT_GEOMETRY_TRANSPORT](#e_parent_geometry_transport), [E_CLUSTER_ACCOMMODATION_PLAN](#e_cluster_accommodation_plan), [E_PARENT_PREPARATION_RECOVERY](#e_parent_preparation_recovery), [E_EXISTING_COORDINATE_ADMISSION](#e_existing_coordinate_admission), [E_SAVED_RESIDUAL_MAP_REVIEW](#e_saved_residual_map_review), [E_LIVE_PARENT_TOPOLOGY](#e_live_parent_topology), [E_CHECKPOINT_MOTION_BINDING](#e_checkpoint_motion_binding), [E_EXECUTION_MOTION_BINDING](#e_execution_motion_binding), [E_PRIVATE_WHOLE_CONTEXT_JOIN](#e_private_whole_context_join), [E_MAINTAINED_FIXED_PARENT_CAPTURE](#e_maintained_fixed_parent_capture), [E_ORDINARY_PREPARATION_AVAILABILITY](#e_ordinary_preparation_availability), [E_SOURCE_LITERAL_PRODUCER_BOUNDARY](#e_source_literal_producer_boundary), [E_ORIGINAL_LITERAL_NATIVE_PRODUCER](#e_original_literal_native_producer), [E_TYPED_NATIVE_READER_CONTROLS](#e_typed_native_reader_controls), [E_READYSET_NAMED_REQUEST_COMPARISON](#e_readyset_named_request_comparison), [E_ORDINARY_CONTROL_OWNER_BOUNDARY](#e_ordinary_control_owner_boundary), [E_INDEPENDENT_PDU_MATCHED_INPUTS](#e_independent_pdu_matched_inputs), [E_CAPTURED_CONTROL_ORDINARY_HANDOFF](#e_captured_control_ordinary_handoff), [E_CANONICAL_ORDINARY_ROOT_REPLAY](#e_canonical_ordinary_root_replay), [E_ORDINARY_NATIVE_WINDOW_SUPPORT](#e_ordinary_native_window_support), [E_CANONICAL_WINDOW_GEOMETRY_BASELINE](#e_canonical_window_geometry_baseline), [ordinary_source_context_w190](#ordinary_source_context_w190), [E_PAIRED_PHOSPHATE_SPANS](#e_paired_phosphate_spans), [E_SIMPLE_TWIST_REFERENCE](#e_simple_twist_reference), [E_CANONICAL_SIMPLE_TWIST](#e_canonical_simple_twist), [E_NAMED_HELIX_STATE_COMPARISON](#e_named_helix_state_comparison), [E_DECLARED_REGIONAL_TWIST_SUMMARY](#e_declared_regional_twist_summary), [E_INTERIOR_PAIRED_PREVIEW](#e_interior_paired_preview), [E_FIXED_FRAME_NATIVE_RECOVERY](#e_fixed_frame_native_recovery), [E_LARGE_FIXED_FLANK_RECOVERY](#e_large_fixed_flank_recovery), [E_W207_SAVED_MAPS](#e_w207_saved_maps), [E_LOCAL_TORSIONAL_DIAGNOSIS](#e_local_torsional_diagnosis), [E_INTRINSIC_LOCAL_ALTERNATIVES](#e_intrinsic_local_alternatives), [E_LOCAL_SEEDED_RECOVERY](#e_local_seeded_recovery), [E_ORDINARY_BINDING_TRACE](#e_ordinary_binding_trace), [E_REAL_CANONICAL_PARENT](#e_real_canonical_parent), [E_DICTIONARY_PARENT_BINDING](#e_dictionary_parent_binding), [E_MAINTAINED_LOCAL_RECOVERY](#e_maintained_local_recovery), [E_CENTROID_STRESS_FAILURE](#e_centroid_stress_failure), [E_COLLECTIVE_PATH](#e_collective_path), [E_CORRECTED_FORCE_READBACK](#e_corrected_force_readback), [E_LIVE_COLLECTIVE_FORCES](#e_live_collective_forces), [E_COLLECTIVE_WARMSTART](#e_collective_warmstart), [E_STAGED_RECOVERY](#e_staged_recovery), [E_CENTROID_PATH_BOUND](#e_centroid_path_bound), [E_NATIVE_COLLECTIVE_TRIAL](#e_native_collective_trial), [E_CORE_DISPLACEMENT_SUBSET](#e_core_displacement_subset), [E_WIDER_WINDOW_SCOPE](#e_wider_window_scope), [E_INTERNAL_STACKING_PLACEMENT](#e_internal_stacking_placement), [E_CROSSOVER_WINDOW_CONTEXT](#e_crossover_window_context), [E_NARROW_BACKBONE_SCOPE](#e_narrow_backbone_scope), [E_STACKING_COMPARISON](#e_stacking_comparison), [E_NARROW_BACKBONE_DONOR_GRAFT](#e_narrow_backbone_donor_graft), [E_NARROW_BACKBONE_NATIVE_CLOSURE](#e_narrow_backbone_native_closure), [E_NARROW_BACKBONE_RECEIVING_PREFLIGHT](#e_narrow_backbone_receiving_preflight), [E_LOCAL_CLOSURE_FIXED_MAP](#e_local_closure_fixed_map), [E_REGISTERED_PHOSPHATE_ENTRY](#e_registered_phosphate_entry), [E_SEEDED_RECEIVING_WEIGHT_AUDIT](#e_seeded_receiving_weight_audit), [E_NATIVE_WEIGHT_OBSERVATION](#e_native_weight_observation), [E_PHASED_PHOSPHATE_ADMISSION](#e_phased_phosphate_admission), [E_PHASED_PHOSPHATE_OUTPUT](#e_phased_phosphate_output), [E_PHASED_GEOMETRY_BOUND](#e_phased_geometry_bound), [E_FEASIBLE_CAP_DIAGNOSTICS](#e_feasible_cap_diagnostics), [E_ALDER_SEED_RECEIVING_COORDINATED](#e_alder_seed_receiving_coordinated), [E_MATCHED_COORDINATE_WEIGHT_RECOVERY](#e_matched_coordinate_weight_recovery), [E_ENDPOINT_DENSITY_BOUNDARY](#e_endpoint_density_boundary), [E_COUPLED_NATIVE_RUNTIME](#e_coupled_native_runtime), [E_EXPLICIT_NATIVE_FRAME](#e_explicit_native_frame), [E_SHARED_DIFFRACTION_SOURCE](#e_shared_diffraction_source), [E_COUPLED_SUGAR_INSTALLED_RECOVERY](#e_coupled_sugar_installed_recovery), [E_ENDPOINT_BASE_INSTALLED_RECOVERY](#e_endpoint_base_installed_recovery), [E_WHOLE_MODEL_DENSITY_CONTEXT](#e_whole_model_density_context), [E_REFERENCE_GUIDED_REFINEMENT_READINESS](#e_reference_guided_refinement_readiness), [E_ANCHORED_PAIR_REFINEMENT_HANDOFF](#e_anchored_pair_refinement_handoff), [E_ORDINARY_RETURN_READER_COMPOSITION](#e_ordinary_return_reader_composition), [E_7R96_MATCHED_WORK_SIGNAL](#e_7r96_matched_work_signal), [E_WORK_BEND_PROFILE](#e_work_bend_profile), [E_MATCHED_PROFILE_RECOVERY](#e_matched_profile_recovery), [E_MOBILE_PROFILE_CONTEXT](#e_mobile_profile_context), [E_MOBILE_PROFILE_RECOVERY](#e_mobile_profile_recovery), [E_DATA_RECOVERY_RECEIVER_BOUNDARY](#e_data_recovery_receiver_boundary), [E_WORK_TARGET_CARTESIAN](#e_work_target_cartesian), [E_WORK_GEOMETRY_PROFILE](#e_work_geometry_profile), [E_MATCHED_WORK_RECOVERY](#e_matched_work_recovery), [E_WORK_RECOVERED_PROFILE_COMPARISON](#e_work_recovered_profile_comparison), [E_WORK_ONLY_FIXED_MAP](#e_work_only_fixed_map), [E_FIXED_POSE_SCALE_CONTROL](#e_fixed_pose_scale_control), [E_SHARED_SCALE_POSE_COMPARISON](#e_shared_scale_pose_comparison), [E_STRAIGHT31_PILOT](#e_straight31_pilot), [E_BIRCH_3T18_MATCHED_SEARCH](#e_birch_3t18_matched_search), [E_3T18_TERMINAL_REACH_PACKING](#e_3t18_terminal_reach_packing), [E_3T18_BEND_LOCATION_DESCRIPTOR](#e_3t18_bend_location_descriptor), [E_3T18_PLACED_PERIODIC_BRIDGE](#e_3t18_placed_periodic_bridge), [E_3T18_LOCAL_BOUNDED_BRIDGE](#e_3t18_local_bounded_bridge), [E_3T18_JOINT_PHOSPHATE_CONSTRUCTION](#e_3t18_joint_phosphate_construction), [E_3T18_JOINT_PHOSPHATE_RECOVERY](#e_3t18_joint_phosphate_recovery), [E_3T18_CONDITIONAL_FRAGMENTS](#e_3t18_conditional_fragments), [E_3T18_INITIAL_ORDER](#e_3t18_initial_order), [E_3T18_EXCLUSIVE_ORDER_BOUNDARY](#e_3t18_exclusive_order_boundary), [E_3T18_FIXED_FLANK_CORE](#e_3t18_fixed_flank_core), [E_3T18_LOCAL_PAIRED_STEP](#e_3t18_local_paired_step), [E_3T18_INTERIOR_REDISTRIBUTION](#e_3t18_interior_redistribution), [E_3T18_FIXED_CROSSING_TERMINALS](#e_3t18_fixed_crossing_terminals), [E_3T18_MEASURED_CONSERVED_PARTIAL](#e_3t18_measured_conserved_partial), [E_3T18_MEASURED_TARGET_DUPLEX](#e_3t18_measured_target_duplex), [E_3T18_MEASURED_GRAPH_ADMISSION](#e_3t18_measured_graph_admission), [E_3T18_MEASURED_FIXED_BASE_RECOVERY](#e_3t18_measured_fixed_base_recovery), [E_END_REPAIR_FIXED_WORK](#e_end_repair_fixed_work), [E_COMBINED_WORK_ONLY](#e_combined_work_only), [E_FULL_MODEL_FINISH](#e_full_model_finish), [E_PHOSPHATE_FINISH](#e_phosphate_finish), [E_899_MATCHED_NATIVE](#e_899_matched_native), [E_899_PHOSPHATE_RECOVERY](#e_899_phosphate_recovery), [E_899_PHOSPHATE_DIFFRACTION](#e_899_phosphate_diffraction), [E_DEC11_3T18_COMPLETE_FORCE_LIMITS](#e_dec11_3t18_complete_force_limits), [E_899_SECOND_CONSTRUCTION](#e_899_second_construction), [E_899_SECOND_RECOVERY](#e_899_second_recovery), [E_899_CORRECTED_REMR](#e_899_corrected_remr), [E_899_FIXED_SCALE_DIAGNOSIS](#e_899_fixed_scale_diagnosis), [E_899_MATCHED_SCREW_HANDS](#e_899_matched_screw_hands), [E_899_REFERENCE_DONOR_CARRY](#e_899_reference_donor_carry), [E_899_ARCHIVED_AF_MR](#e_899_archived_af_mr), [E_WORK_NORMALIZATION_899](#e_work_normalization_899), [E_PREPARED_SOURCE_WRITTEN_CHILD](#e_prepared_source_written_child), [E_DENSITY_PATH_PHASE_CONTROL](#e_density_path_phase_control), [E_DENSITY_GUIDED_F3_SURVIVAL](#e_density_guided_f3_survival), [E_899_DONOR_SHAPE](#e_899_donor_shape), [E_899_DIRECTIONAL_SCALE](#e_899_directional_scale), [E_899_DONOR_FOUR_GROUPS](#e_899_donor_four_groups), [E_899_TWIN_WORK](#e_899_twin_work), [E_899_TWO_SEAM_GRAFT](#e_899_two_seam_graft), [E_899_DISORDER_GROUPS](#e_899_disorder_groups), [E_899_RIGID_TRANSLATION](#e_899_rigid_translation), [E_899_COLLECTIVE_BEND](#e_899_collective_bend), [E_899_FIXED_ANISOU_XYZ](#e_899_fixed_anisou_xyz), [E_899_STICKY_END_CHECK](#e_899_sticky_end_check), [E_899_ANTI_EDGE](#e_899_anti_edge), [E_899_HAND_VALENCE](#e_899_hand_valence), [E_A2T7_CENTRE_REGISTER](#e_a2t7_centre_register).
**Last audit:** 2026-12-14, Linden with independent arithmetic and Coot readback, [W567](https://github.com/vecchioni-lab/NASolve/commit/5d19f1b96ac3d0c81a4fd87acb7936f81c2e5d25); compared three eight-cycle 7U3O refinements on 8,341 working and 443 historical test rows. Native Rfree and original intensity error favoured different starts..

<a id="s07"></a>
### S07 — Expose one ordinary, inspectable repair trial

Let a scientist see what was proposed, built, refined and reviewed through the existing NASolve/Pine workflow.

**Delivered:** Standalone inspect/fit/preview commands exist; ordinary checkpoint/campaign publication and GUI actions are not integrated. Verified standalone source/candidate/mate viewer exists with rotation, point inspection, contact distances and explicit unrefined/unreviewed state; it does not publish an ordinary trial. W139/W140 local science checkouts reuse exact native/full coordinates, explicit mate, planes/contacts and phosphate highlights. Headless ChimeraX1.12 and10reference/link checks pass; no map surfaces or browser-layout validation. W143 local 3D backbone-density prototype retains genuine contours and fixed-frame model/map comparison. User confirms v1 rotation and reviews v2 appearance/dropoff. Final v3 defaults to Slate, strengthens Paper/red/green contrast and remembers independent map contour levels through 6 sigma. Seven inputs and 30 prior surfaces are unchanged; 6,277 mesh checks and 16 offline contracts pass. User then approved v3 appearance and requested shared dynamic inspection throughout NASolve without opening Coot; main docs record the direction. W145 exposes structured map stage/checkpoint/consuming ancestry through existing view resolution; standalone full/installed and focused Cedar adaptation pass. Legacy viewing stays compatible; producer coordinates, generation policy and frame equivalence remain unproven. W146 adds a read-only measured inspection snapshot over existing view/reference owners; 2061 full+234 subtests and 120 relocated installed+53 subtests pass. Genuine W138 compatibility over the installed combined owner preserves all inputs. Producer/frame evidence stays unassessed; W146 remains outside the frozen combined gate. W147 extracts exact native complex-array selection and descriptive headers:2070 full+234 subtests,129 relocated installed+53 subtests, source/installed native reads and exact19054-segment preview parity. Worker-v2 candidate binds executed helper bytes and passes2stale/change controls; it remains outside frozen combined integration. W148 adds a verified four-model actual-coordinate ChimeraX checkout and visually checked scientific figure for the idealized recovery control; no alignment or scientific acceptance. W149 packages the approved two-state offline inspector with bounded display geometry, explicit missing maps and caller-supplied source/frame notes. Final full Willow2091+234 subtests and source-free installed158+53 pass. Original W143 science/shaders and source/installed output match exactly; the same renderer displays actual W148 recovery coordinates. Rowan verifies corrected camera/work bounds; browser/GPU review remains separate. W150 exact shared-base composition passes192 focused+37 subtests and the same source-free installed profile.348 package files, genuine two-checkpoint reads, saved W143 HTML and19054 native preview segments remain exact. Candidate bundle is ready for receiving-owner review; no active merge or new full-pass claim. W154 optional map_labels separates density provenance text from coordinate-state names while preserving defaults and science.30focused,2092full+234subtests,159relocatedinstalled+53subtests;93package files unchanged; exact saved-scene/source-installed HTML and17mock controls. Hazel reviews source and published payloads. Two owned scratch roots retired after archived verification:3956files/29020618bytes. W165 plans an enabled-by-default read-only backbone-fit check after usable refinement: high Rfree plus coherent atom-associated negative phosphate density or significant coherent positive backbone density. Separate detection, permissioned bounded trial and adoption; matched recovery/control and geometry/map/content review remain required. Planning only: no detector, operational thresholds, CLI flag, automatic displacement or checkpoint replacement. Density ambiguity/noise calibration and source/frame binding remain gates; W164 synthetic recovery is not experimental acceptance. W170 adds a checked PNG/SVG report and matched map/geometry table, preserving common and own-map sigma scales. The static figure was inspected directly; browser/GPU rendering is unqualified. No runtime viewer or detector change; see E_SAVED_RESIDUAL_MAP_REVIEW. W208 maintains SourceBoundParentBuilder beside W200: explicit C512 service and trusted native observers/writer, original source MATCH before transfer, unchanged protected state/topology/proxies/candidate diffraction, first-error invalidation.217 source/217 relocated installed tests and54 actual-native cold checks pass. Actual dry-run exactly reproduces W207; intentional post-parent failure performs zero transfer and exposes no builder result. Earlier last-bit cell-representation refusal is preserved; raw metric changes are bounded below1e-10 with10-decimal canonical cell representation only. No ordinary dispatch or new refinement. Cedar C516 owns validation/finalization/one pending process ordering. Owner-qualified actual success and post-parent failure match W208 model/restraints/source chemistry/mappings and all three diffraction snapshots;3 early hooks+2 observers restore, processes stop. Zero refinement; ordinary dispatcher remains false. W214 binds a genuine canonical PostMR root but finds no independently declared motion. W215 explicitly binds dictionary-only native source with225/225focused tests and19real-source checks; no dummy restraint or ordinary execution authority. W237 reuses the installed density inspector on the real saved source map and W235 coordinates:14coldchecks,18atoms/31meshes, no candidate map or refinement. Mixed map support stays descriptive; Free-R-containing maps never become a search score. W410 reads a genuine ordinary canonical 5LNA REVIEW child through installed owners without selecting it. This is parent/input qualification only, not a locked-model handoff or native restart. W530 binds the exact 899 retained repair to original observations and recompiles its local image terms; 3T18 complete static exclusion/provider planning passes. Ordinary/live-force admission and adoption remain separate. W531–533: source-bound 899 paired-end native diffraction, 20-atom phosphate recovery and matched continuation verify the first interface and local covalent benefit on original 1,881/88 observations. Whole-model REVIEW and ordinary-root limits remain. W541 closes the explicit input-authoring gap: installed example/request commands freeze caller-reviewed source, template, crystal images, real ends and bounds for the unchanged paired constructor. Independent command-only relocation and refusal checks pass; scientific acceptance remains separate. Unified PR33 is on main with exact full/installed gates and both command-only journeys. The distinct prepared-source REVIEW CLI binds complete supported model/data/forces and cold-reopens the actual119-link/7951-definition/51-addition zero-cycle W533 preflight. W542 plain work-only map has a portable explicit-column Coot loader. W543 completes the installed prepared-source execution and portable written REVIEW child on corrected 899, retaining 119 links, 7,951 native definitions, 51 additions, original 1,881/88 flags and the repaired first interface. Prior root/preflight remains unchanged; broader policies, ordinary adoption and the full network stay open. W566 reopened the relocated 7U3O seed from shipped commands. A successful inspection still requires chemical review. W567 generated linked local density views for input and returned models. A relocated replay reproduced both viewer packets byte for byte. W577 linked a named refinement and its parent to their original atom labels on the child map. The DOHU walkthrough keeps the default Coot path and a separate scientific review. W578 connects local distances and angles on both models to the final residue geometry where available. A separate replay checked the 899 image and its five contacts. W579 reads final restraint deviations for declared pairs and labels the second crystal image. The private offline viewer carries three scenes and 12 editable measurement diagrams. W580 reopens the unchanged four-cycle rank with its links, terminal images, coordinate and reflection files. The 899-9N placement stays on hold.

**Closure audit:**

- Create immutable children with exact model/CIF/PHIL inputs, preserve current selection, and reuse existing Coot/model-tree paths; viewing never selects or approves.
- Show actual before/after coordinates, moved/fixed sites, mates, geometry and matched refinement deltas. Test stale evidence, interruption, relocation and explicit keep/reject/use decisions.
- For final B09 review, show source, proposed and refined geotest coordinates with the intended periodic mates and per-member pass/review/failure evidence.

**Next action:** Check how to bind a complete final geometry table to a new prepared refinement. Keep older observations limited to the recorded pairs. Keep each attempt rooted in its frozen source, requiring new preparation/admission for child continuation. Ordinary adoption, automatic paired transfer, broader policies and general density-guided repair remain gated.
**Evidence:** [E_SOFTWARE](#e_software), [E_VIEW](#e_view), [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_BACKBONE_SAVED_DENSITY](#e_backbone_saved_density), [E_BACKBONE_DENSITY_PRESENTATION](#e_backbone_density_presentation), [E_MAP_SELECTION_ORIGIN](#e_map_selection_origin), [E_INSPECTION_SNAPSHOT](#e_inspection_snapshot), [E_COEFFICIENT_SELECTION_HEADERS](#e_coefficient_selection_headers), [E_MATCHING_BACKBONE_RECOVERY](#e_matching_backbone_recovery), [E_PACKAGED_DENSITY_INSPECTOR](#e_packaged_density_inspector), [E_SHARED_INSPECTION_COMPOSITION](#e_shared_inspection_composition), [E_INDEPENDENT_MAP_LABELS](#e_independent_map_labels), [E_DEFAULT_BACKBONE_CHECK_PLAN](#e_default_backbone_check_plan), [E_SAVED_RESIDUAL_MAP_REVIEW](#e_saved_residual_map_review), [E_MAINTAINED_PARENT_BUILDER](#e_maintained_parent_builder), [E_C516_NATIVE_ENTRY_HANDOFF](#e_c516_native_entry_handoff), [E_REAL_CANONICAL_PARENT](#e_real_canonical_parent), [E_DICTIONARY_PARENT_BINDING](#e_dictionary_parent_binding), [E_LOCAL_CLOSURE_FIXED_MAP](#e_local_closure_fixed_map), [E_WILLOW_PINE_DOC_AUDIT](#e_willow_pine_doc_audit), [E_ORDINARY_PARENT_AND_PROTECTED_CUT_INTAKE](#e_ordinary_parent_and_protected_cut_intake), [E_PAIRED_END_METHOD_AUTOMATIC_BOUNDARY](#e_paired_end_method_automatic_boundary), [E_COMBINED_WORK_ONLY](#e_combined_work_only), [E_FULL_MODEL_FINISH](#e_full_model_finish), [E_PHOSPHATE_FINISH](#e_phosphate_finish), [E_REPAIRED_ORDINARY_STATIC_INTAKE](#e_repaired_ordinary_static_intake), [E_899_MATCHED_NATIVE](#e_899_matched_native), [E_899_PHOSPHATE_RECOVERY](#e_899_phosphate_recovery), [E_899_PHOSPHATE_DIFFRACTION](#e_899_phosphate_diffraction), [E_DEC11_3T18_COMPLETE_FORCE_LIMITS](#e_dec11_3t18_complete_force_limits), [E_899_SECOND_CONSTRUCTION](#e_899_second_construction), [E_899_SECOND_RECOVERY](#e_899_second_recovery), [E_PAIRED_INPUT_CLI](#e_paired_input_cli), [E_UNIFIED_CLI_RELEASE](#e_unified_cli_release), [E_WORK_NORMALIZATION_899](#e_work_normalization_899), [E_PREPARED_SOURCE_WRITTEN_CHILD](#e_prepared_source_written_child), [E_P1_REGISTER_EXERCISE](#e_p1_register_exercise), [E_A2T7_CENTRE_REGISTER](#e_a2t7_centre_register), [E_CHECKPOINT_DENSITY](#e_checkpoint_density), [E_CHECKPOINT_RULER](#e_checkpoint_ruler), [E_PREPARED_FINAL_PAIRS](#e_prepared_final_pairs), [E_899_WILLOW_CHECKS](#e_899_willow_checks).
**Last audit:** 2026-12-16, Linden with independent checks by Rowan and Hazel, [W580](https://github.com/vecchioni-lab/NASolve/commit/41a9401498722f253e9d3ff92f02424f2c87b7d1); Checked both G19 coordinate formats and the older reflection export against its independent hash. Missing and wrong hashes gave different stops..

<a id="s08"></a>
### S08 — Run bounded opt-in campaigns and transfer schemes

Avoid repetitive prompts while keeping inferred/borrowed connections tentative and reviewable.

**Delivered:** W165 plans an enabled-by-default read-only backbone-fit check after usable refinement: high Rfree plus coherent atom-associated negative phosphate density or significant coherent positive backbone density. Separate detection, permissioned bounded trial and adoption; matched recovery/control and geometry/map/content review remain required. Planning only: no detector, operational thresholds, CLI flag, automatic displacement or checkpoint replacement. Density ambiguity/noise calibration and source/frame binding remain gates; W164 synthetic recovery is not experimental acceptance. W556 records the operator comparison needed after a campaign identifies a local neighbour. Automatic adoption remains open. W558 prepared both forms of a seven-strand physical design in the campaign. Earlier packets without a verified Free selection remain separate. W560 reopens complete unchanged campaign ranks and preserves the original placement and review action. W565 reopened a shared library, paused participation and restored identical advice on plain resume. No new search ran. W568 compares a proposed donor with the receiving design, including paired tracts, junction positions, tips, centre starts and measured bend windows where available. The drawing campaign presents the alternatives without selecting a register or changing a model. W569 uses seven matching pairs to turn the flanks of a drawing arm. The installed reader compares each written rank in both threefold arrangements, separates tip contacts from paired sites and bounds the movement needed to reconnect the backbone. W570 compares the same physical sites before and after an edit with premr review-repeat. Moving the tips relieved crowding. Uniform bending left three junctions open and strained the paired interior. W574 separated eligibility to try a stitch from acceptance. All 358 steps reopened under ordinary Phenix recognition after one 6.5 Å geometry trial. Local strain, oxygen order and movement blocked AutoRefine. W575 connected the installed command guide, conditional repeat advice, explicit image expansion and register inspection. Saved strand and arm views preserve the inputs. Separate bond checks explain missing links, provenance holds and unassessed registered results. W576 prepared a separate arm from the verified three-duplex campaign. The original and relocated 3T18 inputs agree on the design and working data. Both searches remain unplaced. W580 lets a scientist inspect six assignments on a paused seven-strand campaign and request one local centre join separately. The 899-9N campaign stayed paused. W612 applies an optional donor review to templates and borrowed bends. A new audited campaign can restrict advice to named original sources and recheck them on resume.

**Closure audit:**

- Freeze campaign authorization once; re-resolve logical schemes in each member, preserve donor ancestry and negative evidence, honor vetoes and bound retries/resources.
- Use the existing Campaign Doctor and Campaign desk; verify mixed success/failure, deterministic resume and held-out families before claiming unattended support. No automatic global recipe promotion.
- Optional asymmetric-triangle check preserves three distinct sequence-labelled physical placements, detects duplicates and bounds multi-copy branching; GUI/export retains all matched outcomes.
- On exhausted or unsuccessful routing, flag unresolved connectivity and expose the best usable comparably refined sibling with Rwork/Rfree, remaining contacts and failures; preserve the usable parent if no candidate qualifies. Ranking/tie policy needs qualification, current selection requires explicit authority, and completed attempts must not repeat on resume.

**Next action:** Linden to compare a local rebuild at both sides of each junction and the following centre residue against W574. Account for all six terminal O3′ atoms already outside the 20 Å placement budget. Holding those ends would force rejection even after a successful local repair. Preserve the base frames and the original budget. Check the phosphate names against the matched drawing before moving atoms. Hazel to check all attachments, new and persistent local outliers, real openings, both copies and periodic contacts. Rowan to reopen the writer with ordinary recognition and check exact links, angles, torsions and exclusions. Require a tested return to the original crystal symmetry before working-map or diffraction review. Keep the original Free assignments separate from selection. Reuse the qualified standalone engine and campaign owners; enable broad inference only after member-level evidence is reliable. W165 default-check planning stays in its pipeline position: qualify source-bound noisy density detection before operational triggers; expose read-only findings before permissioned trials and separate adoption. The planned router must progress to lower-ranked eligible schemes after a failed recovered guess and return a flagged best usable result when none connects; see the 6 December router plan for density and held-out-data boundaries.
**Evidence:** [E_BLUNT_ASYM_PLAN](#e_blunt_asym_plan), [E_DEFAULT_BACKBONE_CHECK_PLAN](#e_default_backbone_check_plan), [E_899_CUT_DECISION](#e_899_cut_decision), [E_PHYSICAL_LAYOUT_REPLAY](#e_physical_layout_replay), [E_FIXED_SLOTS_CYCLIC_REPLAY](#e_fixed_slots_cyclic_replay), [E_PRIVATE_DONOR_RESUME](#e_private_donor_resume), [E_BIRCH_ARM_ADVICE](#e_birch_arm_advice), [E_3T18_BORROWED_ARM_REPEAT](#e_3t18_borrowed_arm_repeat), [E_3T18_FLANKS_AND_TIPS](#e_3t18_flanks_and_tips), [E_3T18_STITCH_START](#e_3t18_stitch_start), [E_OPERATOR_HANDOFF](#e_operator_handoff), [E_CAMPAIGN_REPEAT](#e_campaign_repeat), [E_899_WILLOW_CHECKS](#e_899_willow_checks), [E_DECLARED_BIRCH_SOURCES](#e_declared_birch_sources).
**Last audit:** 2026-12-21, Linden and Rowan, [W612](https://github.com/vecchioni-lab/NASolve/commit/bfa6104171aa318fd4307b59933444bb125e9aea); Verified phosphate enclosure independently. Repeated template, bend and campaign checks on a relocated installation. Automated recovery remains open..

## Roadmap B — Pine ASU slicing and required GUI

| Job | Laboratory outcome | Status | Depends on |
| --- | --- | --- | --- |
| [P01](#p01) | Build the periodic molecular graph and declared scope | PARTIAL | F01, F02 |
| [P02](#p02) | Offer cut choices in a required graphical preview | PARTIAL | P01 |
| [P03](#p03) | Materialize a cut without changing the crystal | PARTIAL | P02 |
| [P04](#p04) | Qualify seam chemistry and native interpretation | PARTIAL | P03 |
| [P05](#p05) | Complete the persistent Pine surgery/refine GUI loop | PARTIAL | P04 |
| [P06](#p06) | Pass blind, multiplicity and ordinary-workflow controls | OPEN | P05 |

<a id="p01"></a>
### P01 — Build the periodic molecular graph and declared scope

Represent the observed periodic object independently of a tile hypothesis or PDB chain cut.

**Delivered:** Logical registration and typed end/image observations exist; a complete recut-ready periodic molecular graph does not. W48 binds one declared discovery copy to a typed periodic graph, retaining missing/unknown/excluded scope and exact fundamental loop operators, including noncommuting screw/translation winding. W49 checks explicit representative-image relabeling with complete source replay, exact noncommuting edge transformation, root-loop conjugacy and inverse graph recovery. W52 composes the fresh registered graph, all-present atom observations and exact image transport into a source-bound in-memory whole-residue preview, preserving fixed context and checking graph-edge geometry. W56 freezes explicit image proposals with unchanged source/discovery/registration and anchored artifacts; full replay verifies derived observations after relocation. This is a durable review input, not editable chemical intent, a new ASU or graphical approval. W67 resolves explicitly declared directed representation-boundary partners through existing graph and schema-2 proposal owners. Strict endpoint/capacity/intent checks, exact images and winding survive replay; no partner inference, atom editing or native enforcement. W228independently reviews CedarC539 consuming the shared registered graph for a named source-frame phosphate continuation:36cold checks, exact mapped labels/operators and checkpoint evidence. Intended topology remains distinct from actually printed restraints; no force or recut qualification. W412 qualifies the existing identity/topology boundary on synthetic near-neighbours: routing, real-nick phase, protected span and label-only change remain distinguishable at their owning layers. This does not implement campaign reuse. W414 uses the installed inspector to compare two cuts of the exact same measured 5LNA placement, preserving positional crystal orbits, covalent distances and protected labels. The unresolved physical central-nick phase stays explicit; independent Phaser placements cannot substitute for alternate representatives. W555 accounted for all 119 intended links in a fixed-site reassignment, including three internal breaks concealed by a shorter set of crossovers. W560 separates a threefold repeat from the distinct physical centre cuts on the same sites.

**Closure audit:**

- Retain covalent routes, pairing, stacking and symmetry correspondence as distinct edges, with true nicks, seams, junction passages and unknown coverage explicit.
- Handle complete/partial copies, tile versus ASU multiplicity and repeat-phase/winding without forcing the design stoichiometry or zero translation around every cycle.
- Future controls (P03–P05 and B08; planning only): mixed FANA/DNA crystals, including DNA metal pairs, and a design-only campaign from the 2026 asymmetric deck. Compare intact and protected-recut siblings from the same model; declare covalent crossovers and real nicks, and preserve the entire declared metal-bearing helix and its coordination context. PreMR may start canonical or retain a declared modification when it changes shape. Keep failed variants as siblings, with original observations and Free-R membership fixed. Depend on Cedar/Alder chemistry and Birch/PreMR preparation; no new native work, UI decision or W411 status change.
- Before campaign reuse, compare explicit logical directed routes, pairing/register, physical ends and protected context after a declared site mapping; matching arm lengths or registration identity alone is insufficient. Do not use a raw periodic-edge hash as a protection check or full provenance-hash inequality as proof of physical incompatibility. W412 retains label-only, routing, nick and protected-span controls. Metal partner/coordination context needs its actual chemistry owner; absent context remains unresolved.
- W414 exposes a phase-specific physical nick not representable by a uniformly bonded quotient edge: G34→G35 includes G51→G1 in one supplied C3 image. Preserve the declared seven-strand ends and do not certify nick-resolved chemical equivalence until the owner supplies a per-image nick/terminal-chemistry policy or an appropriate expanded representation. No deletion or extra bond is inferred from the geometric cut.

**Next action:** Reuse the registered physical graph for full required-end matching, real nicks, protected spans and gathered-image recovery. Source-end annotations and native N/O contact labels do not independently authorize covalent topology. Keep independent-leg and mixed FANA/metal campaign plans in their existing gates.
**Evidence:** [E_REGISTRATION](#e_registration), [E_SOFTWARE](#e_software), [E_DECLARED_GRAPH](#e_declared_graph), [E_GRAPH_RELABEL](#e_graph_relabel), [E_REGISTERED_RELABEL_PREVIEW](#e_registered_relabel_preview), [E_REPRESENTATIVE_BUNDLE](#e_representative_bundle), [E_EXPLICIT_CONTINUATIONS](#e_explicit_continuations), [E_REGISTERED_PHOSPHATE_READER](#e_registered_phosphate_reader), [E_PROCESSED_3LNA_V51_OBSERVATION](#e_processed_3lna_v51_observation), [E_ORDINARY_PARENT_AND_PROTECTED_CUT_INTAKE](#e_ordinary_parent_and_protected_cut_intake), [E_CAMPAIGN_NEAR_NEIGHBOUR_BOUNDARIES](#e_campaign_near_neighbour_boundaries), [E_SINGLE_PLACEMENT_ALTERNATE_CUT](#e_single_placement_alternate_cut), [E_899_REGISTERED_BEND](#e_899_registered_bend), [E_FIXED_SLOTS_CYCLIC_REPLAY](#e_fixed_slots_cyclic_replay).
**Last audit:** 2026-12-14, Linden with Rowan and Hazel evidence, [W560](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708); W560 separates a threefold repeat from the distinct physical centre cuts on the same sites..

<a id="p02"></a>
### P02 — Offer cut choices in a required graphical preview

Let the scientist decide where to slice the ASU while seeing the same physical periodic object.

**Delivered:** W57 reuses the offline renderer for a verified explicit representative proposal: all present atoms, exact typed edge-image endpoints, logical ownership, declared boundaries, missing scope, unit cell and atom/edge inspection. It does not enumerate cut alternatives, record human choices, write a model or claim rendered-browser validation. W58 fails before output creation on missing assets and qualifies an explicit temporary installed C299 package/owner composition; no rendered visual review or branch merge. W59 computes node images from an explicit selected forest and fixed anchors using existing path/relabel owners; full winding and unselected vertices remain. Two public alternatives compose with existing packets/view/scattering. No automatic alternatives or human selection. W60 persists explicit chosen edges/anchors in the existing source-bound packet and recomputes derivation on load; viewer exposes that proposal intent. Old direct-image packets/scenes retain exact behavior; no human acceptance or editing UI. W63 reuses authenticated Cedar source-native links to expose existing bonds crossing the proposed ASU, exact image geometry, missing declared-graph coverage and source P/OP1/OP2. Optional viewer text is read-only; no chemistry or model change. W64 compares 2–8 explicit same-source/graph packets in the existing viewer with a shared camera and local Cut numbers; switching refreshes seam/provenance details and clears stale inspection. Exact old scenes remain; no model selection/approval or rendered review claimed. W65 adds a source-bound preference download/readback for prefer-cut, keep-original or needs-revision. Fresh comparison replay rejects stale choices; scene remains unchanged and no authenticated approval/model selection is claimed. Browser/download validation still open. W66 projects declared directed backbone continuation, representation/chemical/unknown boundaries and existing phosphate inventory from replayed packets. Unresolved partners retain P/OP1/OP2 intent; OP3 conflicts are scoped to continuation, with terminal phosphate consent separate. Exact route-image transport, optional view and preference context are read-only; no new edge or native enforcement. W67 resolves explicitly declared directed representation-boundary partners through existing graph and schema-2 proposal owners. Strict endpoint/capacity/intent checks, exact images and winding survive replay; no partner inference, atom editing or native enforcement. W70 exposes verified graph node/link IDs and checksum through existing cut-preview --describe-graph, with optional request MATCH/MISMATCH and explicit cut_selection_validated=false. No output directory or stale-hash rewrite; default preview semantics remain. W183 rechecked the existing preview rather than generating another copy; local file access was blocked by browser-tool URL policy. No rendered/browser-download or human-review closure. W317 attempts the existing W316 two-cut page in the real in-app browser. Local file URL is rejected by browser protocol policy before rendering; no rotation, cut switch or download is claimed. Existing installed preference replay remains separate evidence. No workaround or new viewer. W411 exposes declared protected spans, amber outlines and focus controls in the installed inspector, using existing scene fields. Cut clearance remains explicitly unassessed; no planner or browser-review qualification. W414 uses the installed inspector to compare two cuts of the exact same measured 5LNA placement, preserving positional crystal orbits, covalent distances and protected labels. The unresolved physical central-nick phase stays explicit; independent Phaser placements cannot substitute for alternate representatives. W417 shows supplied chemical/representation/unknown endpoints and image seams, with focus and unchanged scene identity. Real G endpoints remain representation boundaries; a unique physical nick assignment is not present. Overnight W414 owner browser controls passed; human interpretation is still separate.

**Closure audit:**

- Enumerate bounded, intent-compatible cut alternatives; show central ASU plus connected mates, ownership, real nicks, seams, exposed ends and affected logical sites.
- Provide an actual selectable graphical before/after preview with explicit ambiguity and unchanged-source identity. No fake Apply action before materialization is supported.

**Next action:** Plan a trusted read-only adapter to Birch inspect_junctions mixed_template_adjacencies/physical_ends, checking exact model/slice/frame/operator order/registered graph and recut. Existing detection and1.60A false-nick test already apply; do not duplicate them. Retain conventional design versus unresolved experimental phase. Review end/seam/unknown labels with the crystallographer; no chemical cut approval or selection follows.
**Evidence:** [E_VIEW](#e_view), [E_REPRESENTATIVE_VIEW](#e_representative_view), [E_VIEW_PACKAGE_BOUNDARY](#e_view_package_boundary), [E_EXPLICIT_FOREST](#e_explicit_forest), [E_SAVED_FOREST_INTENT](#e_saved_forest_intent), [E_NATIVE_REPRESENTATION_SEAMS](#e_native_representation_seams), [E_CUT_COMPARISON](#e_cut_comparison), [E_CUT_PREFERENCE](#e_cut_preference), [E_BACKBONE_INTENT](#e_backbone_intent), [E_EXPLICIT_CONTINUATIONS](#e_explicit_continuations), [E_GRAPH_DESCRIPTION](#e_graph_description), [E_RENDERED_CUT_BROWSER_ACCESS](#e_rendered_cut_browser_access), [E_WILLOW_PINE_DOC_AUDIT](#e_willow_pine_doc_audit), [E_BROWSER_REVIEW_POLICY_LIMIT](#e_browser_review_policy_limit), [E_ORDINARY_PARENT_AND_PROTECTED_CUT_INTAKE](#e_ordinary_parent_and_protected_cut_intake), [E_PROTECTED_SPAN_INSPECTOR](#e_protected_span_inspector), [E_SINGLE_PLACEMENT_ALTERNATE_CUT](#e_single_placement_alternate_cut), [E_DECLARED_END_SEAM_INSPECTOR](#e_declared_end_seam_inspector).
**Last audit:** 2026-12-05, Linden, [W417](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060); Installed end/seam display and original integration/browser evidence; physical nick authority and human interpretation remain open.

<a id="p03"></a>
### P03 — Materialize a cut without changing the crystal

Write a new ASU representative while preserving the physical scattering object exactly within validated numerical tolerance.

**Delivered:** W55 adds a source-bound read-only sampled complex Fcalc observer with in-memory Cartesian ANISOU transport and explicit scope. Synthetic P43/R3/P21, wrong-tensor/coordinate controls and independent native allowed-reflection observations exist; no coordinate materializer or full scattering qualification. W62 proves exact labelled group-image permutations and inverse integer lattice shifts for each explicit representative, covers every source atom once and independently binds proposed coordinates. Special-position images remain a labelled multiset, not a unique physical-atom or occupancy proof; no materializer. W74 native synthetic diffraction and geometry targets agree with all855 anisotropic tensors transported in memory; source work/test values and derivatives are invariant across both cuts. Actual model copy/selection reveals an unsupported pair_proxies protocol. No ordinary refinement or tensor serialization is qualified. W80 binds complete Cartesian tensor transport to the same source labels/context/full permutation as coordinates and reuses the rotation in existing ANISOU previews. Installed native two-cut/three-order Fcalc and tensor controls pass; physical inventory and serialization remain separate gates. W82 replays an exactly pinned saved preview into the existing complete numerical ReferenceFrame, preserving source identity/order and unchanged context atoms; no model writer or child rebinding. W83 native synthetic special-position/partial-occupancy controls preserve the supplied labelled scattering object and fresh native multiplicity/weights in three settings and orders; source scientific validity remains separate. W239 composes the existing registered preview, continuation-phosphate observer and saved ReferenceFrame in a synthetic one-pair stagger across both strands, with P43/R3:H coordinate/tensor round trips. Explicit intent only; no automatic duplex choice or native writer. W245 binds the existing independent sampled scattering owner to an exact saved recut receipt, deriving verified explicit/forest images and declared continuations. 208 source/208 installed; six new boundary regressions, relocation and unchanged source. No new scattering engine, serialization or whole-ASU acceptance. W246 composes the installed saved-cut observer with both declared R3 routes and existing orbit/intent owners: four read-only controls, all source atoms and supplied HKLs, near-roundoff scattering differences and unchanged bond image geometry. Only 82 atoms change representatives per source; no physical bend, coordinate export or coupled refinement. W247 measures default PDB/mmCIF precision and exact represented-state full-precision CIF control, then independently rereads all12 outputs with Phenix/cctbx. Full ordered inventory and both externally declared links retained. Writer defaults are not invariance: default rotated U formatting fails the planned bound; first failures remain. No production writer or new native fit. W248 maintains a read-only exact-receipt/export-bound PDB/mmCIF inspector: complete identity permutation, explicit coordinate/U precision and separate external-link geometry.237 source/237 relocated installed;12 real-model source/installed replays agree and retain both default-writer precision failures. No production writer or annotation/physical acceptance. W249 separately binds the original full-precision coordinate mmCIFs, original A1C3T identity and typed sequence metadata. Four local diagnostic recuts carry every graph edge and original connection annotation; independent Phenix/cctbx readback and supplied-HKL Fcalc agree near1e-15. Annotation-only negative controls show scattering alone cannot prove connectivity. This is a diagnostic composition, not a maintained writer or extension of W248 input scope. W256 maintains original-mmCIF identity/precision binding to an exact working recut: explicit component aliases, complete atom permutation, raw double XYZ/U, exact original bytes, unique coordinate block/attached definitions and category inventory.217source/217installed; four W249 real controls reproduce all raw XYZ/U exactly. No writer or annotation/path approval. W257 maintains exact declared-edge path projection bound to complete original CIF sites.121source/121installed; Willowfull2705pass/4skip/234subtests; four real W249 path/boundary replays exact. Original protected/unknown-boundary intent and unregistered atoms survive. No polymer semantic/all-annotation approval or writer. W258: 143focused source/143relocated installed;208installation-file hashes;full Willow2727passed/4skipped/234subtests. Four original3LNA/5LNA controls preserve80/87rows,71/74H-bonds;14/15endpoint references change while physical endpoints agree within5.03e-15 A. Explicit blank/unknown and missing polymer-locator review defects reproduced/fixed. No writer/native call. W259: 168 focused source and 168 relocated installed checks; 210 installation-file hashes. Full Willow: 2752 passed, 4 skipped, 234 subtests. Four original 3LNA/5LNA controls each retain 62 declared/observed positions, no unresolved/unmodeled positions and exact W258 connection reports. Synthetic controls cover unmodeled positions, alternative monomers, shared entities, conflicting labels and unregistered polymers; Rowan uncertainty regression fixed. No writer/native call. W260: 225 focused source and 225 relocated installed checks; 210 installation hashes. Full Willow2786 passed/4 skipped/234 subtests. Four original controls preserve exact W259 report digests: all four literal entity texts match, two canonical texts match and two remain unavailable because modified-parent fields are absent. Multi-parent expansion, quoted-null lookalikes and source drift guarded. Compact 82/75-category inventory exposes six TLS groups per source plus assembly/reference dependencies. No native run or writer. W261: 158 focused source and 158 relocated installed checks, two subtests and 212 installation-file hashes. Four real controls retain 62 sites,60 edges and exact W259 coverage digests; four source paths become eight recut paths. ASU target reuse stays neutral across reserialization. No native job or writer. W262: 169 focused source and 169 relocated installed checks, two subtests and 212 installation-file hashes. Eleven missing-API regressions now pass. Exact target-document binding rebuilds existing registration with original source polymer roles; all target codes retained. Four real default reports equal W261 exactly. Known ASU target reuse remains neutral; no writer or native job. W263: 184 focused source and184 relocated installed checks,two subtests and212 installation-file hashes. Four real controls retain four reference ranges and62 positions; source cuts have four segments,recuts ten across eight paths. Every segment retains align_id/ref_id; W262 fragment hashes exact. Explicit scheme resolves unknown atom insertion fields without rewriting; unknown/reversed/unmodeled cases stay reviewable. No database interpolation,native call or writer. W264: 200 focused source/200 relocated installed checks,two subtests,214 installation-file hashes. Four real controls: original6 uniform TLS groups,recut2 uniform/4 mixed.18 complete read-only Phenix2.2.1-6174/cctbx comparisons bound raw U transport to5.33e-15 A2 and Python/native agreement to3.55e-15 A2. Separate default-trace reinterpretation changes source TLS U up to2.46919 A2; raw S retained. Mixed groups not split or transported; no refinement or writer. W265: 225 focused source/225 relocated installed checks,two skips/two subtests each;214 installed-file hashes. Full Willow2853 passed,4 skipped,234 subtests. Installed ordinary viewer reproduces exact W264 3LNA report after staged input/package relocation:4 mixed/2 uniform TLS groups,738 unique mixed members,1271 atoms. Separate complete Phenix2.2.1-6174 shared-original-motion diagnostic:4 groups,8 derived images,82 moved members; max per-atom U error3.55e-15 A2. No independent parameters,native fitting or writer. W266: 268 focused source/268 relocated installed checks;216 installed-file hashes. Four original/recut3LNA/5LNA controls preserve fragment digests. Each generator retains1271/1275 atoms; recuts have8 paths,10 image/asym partitions,mixed paths3/6. Actual curated/depositor2/3 IDs resolve separately from matrices; raw-to-exact rounding is explicit. Raw H G^-1 endpoint preservation within1.59e-14 A. Exact installed relocated3LNA replay; no native/full-suite repeat. W267: 158 focused source/158 relocated installed checks, two existing skips each; 216 installed files. Actual installed 3LNA inspector embeds the exact W266 report, 1271 atoms and mixed paths3/6 after input/build/install relocation. Default scene equality, input drift, binding and CLI checks pass; inline JavaScript syntax passes, browser rendering unverified. W268: Four exact original/recut LNA controls retain3813/3825 labelled assembly instances. Raw deposited-U transport max1.07e-14 A2; skipping tensor rotation produces6.51/4.87 A2 errors. Full exact C3 set closure observed with246 permuted instance labels; partial generator82missing/82extra and one-atom cell shift3missing/3extra correctly fail. Original ADPs/TLS-derived U kept separate; prior W249 native evidence hash-verified, not rerun. W269: 172 focused source/172 relocated installed checks, two existing skips each; 216 installed-file hashes. Eight missing-API regressions reproduced. Four actual W268 controls match exact source/assembly/scalar hashes,3813/3825 instance counts and deposited-U metrics. Complete installed relocated3LNA report exact. Duplicate multiplicity, unresolved/partial generators, unwrapped shifts, mixed/isotropic modes, source races and damaged partitions/tensors qualified. W270: Four saved original/recut LNA eligibility checks plus one nonidentity in-memory3LNA whole-A preview (16nodes). Whole-asym/TLS uniformity passes unchanged/whole-A; eight-path cuts fail on A/B/D and4TLS groups. Inventory covers66/59 coordinate categories plus2attached definition blocks each,82/75 category occurrences. Source ASU target/copy distinguished from full physical strands; R3 nick remains unassigned. W271: 82/75 original category occurrences have explicit output actions;27 sensitive columns per source are null/absent. 3LNA supplied polymer mass center matches within3.73e-7 A and changes15.9132 A under whole-A recut. Two new native synthetic controls: raw TLS invariant1.11e-16 A2; nonzero-trace x rotation changes native S33 interpretation3.66519 A2, zero-trace control2.22e-16 A2. Prior R3 native controls reused, not rerun. W272: 185 focused source/185 relocated installed,2 skips each;218 installed files. Five missing-API and four pre-guard metadata regressions demonstrated. Exact installed3LNA document/report after relocation. New whole-A draft retains1271 atoms and re-expresses327 deposited U tensors;3813 serialized assembly instances per namespace retain endpoints within4.27e-14 A. Complete Phenix2.2.1-6174 native readback XYZ1.07e-14 A/U3.55e-15 A2;1484-index relative Fcalc4.28e-15. No fit or native TLS restart. W273: Exact W2723LNA draft:all60 declared backbone edges covered (51ordinary-only,7both,2explicit-only),58ordinary/9explicit;Cedar CHECKED,zero unmatched/sequence conflicts. Distances1.59909–1.62140A;source/output distance change<=3.33e-15A and phosphate-angle change<=3.41e-13deg. Four discriminating controls;source/draft untouched. No native repeat. W274: 197source/197relocated installed,2skips each;218files;12missing-API failures plus one tuple/list round-trip failure corrected. Actual public-reader60-edge report equals W273 within6.66e-16A/2.84e-14deg and is exact after package/input relocation. Wrong original frame flags edge90. No native/model output. W275: 203source/203relocated installed,2skips each;218files;six missing-API failures demonstrated. Actual9artifact3LNA export retains1271atoms/60declared links and exactly reproduces W272 native-tested CIF bytes. Source and installed replay regenerate identical model/reports after relocation;existing output,source drift,missing coverage,rehash tampering and interrupted publication qualified. No native/refinement/checkpoint. W276:206source/206installed,2skips; complete synced export receipt published without overwrite. Historical actual packet replay exact after relocation; no schema/native change. W277:63source/63installed; existing cut-preview command exports explicit reviewed whole-asym packets and replays with trusted producer receipt digest. Legacy paths/defaults intact; no native call. W278:22source/22installed,2skips; existing viewer verifies saved exports with producer digest and frozen source replay. Actual1271-atom3LNA view preserves source packet; explicit working-display precision, no native execution. W279 read-only restart audit: six TLS groups coexist with 1271 deposited anisotropic rows; residual flag unset. Existing prepared-child and same-representative/PDB inheritance contracts do not admit this diagnostic CIF by themselves. No new native run. W280: preview-independent exact parent input observer through an explicit trusted registry reader. Genuine relocated PDU refined parent preserves model, original observations and seven restraints; existing preparation refusal and canonical motion scopes unchanged. No new native run. W281: explicit full atom identity bijection carries source graph into same-representative coordinate descendants without replacing the original registration. Genuine PDU positive and changed-image refusal; source graph/current indices stay distinct. W282: existing Pine owners build a separate explicit descendant registration and ordinary whole-C preview. Genuine PDU40-link/160-angle comparison preserves existing physical geometry and immutable source provenance. W283: genuine descendant CIF export fails closed on missing entity identity. All49 connection rows retained; only two existing phosphate-image proposals have graph/native/paired-PDB evidence, unapplied. Remaining metadata must be qualified separately. W284: exact archived reference/recipe trace exposes two inherited source choices outside explicit PDU substitutions. Separate modeled labels from experimental/full-oligo/entity authority before writing metadata. W285: all49 original CIF rows have unique native atom-pair/image evidence; physical images remain invariant under recut. Five base-distance covale rows are explicit chemical-review findings. Annotation application and entity/experimental-sequence authority remain separate. W286 adds a read-only connection proposal API with source/row/per-field evidence bindings and existing-owner image decoding. Actual49-row source/installed replay proposes98 image fields+5 typed contact corrections without applying metadata or weakening strict source/export gates. W287 reopens saved proposals with a trusted raw-file digest and independent original inputs through the existing builder. Typed canonical replay rejects rehashed edits; 81 source/81 installed checks and exact real49-row replay. No application/native authority. W556 distinguishes exchanging a centre join from changing the junctions and whole arm assignments. W560 replays protected choices before writing an explicit resequenced alternative. Both shifted G19 models remain under review.

**Closure audit:**

- Preserve atom-orbit inventory/multiplicity, chemistry, occupancy and displacement parameters; rotate ANISOU correctly and update logical mappings without losing or duplicating atoms.
- Independently verify before/after unrefined calculated structure factors in the same cell/setting, reciprocal round trips and relocation. Recutting must not be used to hide a physical gap.

**Next action:** Keep the B08 full cyclic comparison read-only until the physical path and reconstruction requirements are known. Saved-review reproduction is closed by W287. Review W286 proposed image/type edits separately from W284 physical-oligo/entity and experimental-sequence authority. Before a separate metadata derivative, declare those authorities and prove unrelated-category preservation; keep chemical/geometry/export/native gates independent. No new fit or deferred stress test substitutes for metadata evidence.
**Evidence:** [E_REPRESENTATIVE_SCATTERING](#e_representative_scattering), [E_ORBIT_PERMUTATIONS](#e_orbit_permutations), [E_JOINT_FRAME_TARGET](#e_joint_frame_target), [E_BOUND_TENSOR_TRANSPORT](#e_bound_tensor_transport), [E_SAVED_FRAME_BINDING](#e_saved_frame_binding), [E_SPECIAL_POSITION_SCATTERING](#e_special_position_scattering), [E_STAGGERED_DUPLEX_RECUT](#e_staggered_duplex_recut), [E_SAVED_SCATTERING_BINDING](#e_saved_scattering_binding), [E_TWO_ROUTE_REPRESENTATIVE_OBSERVATION](#e_two_route_representative_observation), [E_SERIALIZATION_READBACK_OBSERVATION](#e_serialization_readback_observation), [E_SERIALIZED_RECUT_OBSERVER](#e_serialized_recut_observer), [E_FULL_PRECISION_BOUNDARY_METADATA](#e_full_precision_boundary_metadata), [E_ORIGINAL_CIF_SOURCE_CONTEXT](#e_original_cif_source_context), [E_ORIGINAL_CIF_PATH_PROJECTION](#e_original_cif_path_projection), [E_ORIGINAL_CIF_CONNECTION_TRANSPORT](#e_original_cif_connection_transport), [E_ORIGINAL_CIF_POLYMER_COVERAGE](#e_original_cif_polymer_coverage), [E_ORIGINAL_CIF_SEQUENCE_TEXT](#e_original_cif_sequence_text), [E_ORIGINAL_CIF_FRAGMENT_LINEAGE](#e_original_cif_fragment_lineage), [E_ORIGINAL_CIF_TARGET_DOCUMENT](#e_original_cif_target_document), [E_ORIGINAL_CIF_REFERENCE_RANGES](#e_original_cif_reference_ranges), [E_ORIGINAL_CIF_TLS_TRANSPORT](#e_original_cif_tls_transport), [E_ORIGINAL_CIF_TLS_INSPECTION](#e_original_cif_tls_inspection), [E_ORIGINAL_CIF_ASSEMBLY](#e_original_cif_assembly), [E_ORIGINAL_CIF_ASSEMBLY_VIEW](#e_original_cif_assembly_view), [E_ASSEMBLY_INSTANCE_ADP_AUDIT](#e_assembly_instance_adp_audit), [E_ASSEMBLY_INSTANCE_OBSERVER](#e_assembly_instance_observer), [E_WHOLE_ASYM_ELIGIBILITY](#e_whole_asym_eligibility), [E_WHOLE_ASYM_OUTPUT_PLAN](#e_whole_asym_output_plan), [E_WHOLE_ASYM_DRAFT](#e_whole_asym_draft), [E_WHOLE_ASYM_BACKBONE_COVERAGE](#e_whole_asym_backbone_coverage), [E_SERIALIZED_BACKBONE_COVERAGE](#e_serialized_backbone_coverage), [E_WHOLE_ASYM_EXPORT](#e_whole_asym_export), [E_ATOMIC_EXPORT_RECEIPT](#e_atomic_export_receipt), [E_EXPORT_COMMAND_HANDOFF](#e_export_command_handoff), [E_EXPORT_INSPECTOR](#e_export_inspector), [E_EXPORT_RESTART_READINESS](#e_export_restart_readiness), [E_CHECKPOINT_INPUT_OBSERVER](#e_checkpoint_input_observer), [E_REGISTERED_GRAPH_DESCENT](#e_registered_graph_descent), [E_DESCENDANT_ORDINARY_PREVIEW](#e_descendant_ordinary_preview), [E_DESCENDANT_CIF_EXPORT_GAPS](#e_descendant_cif_export_gaps), [E_ARCHIVED_METADATA_AUTHORITY](#e_archived_metadata_authority), [E_NATIVE_CONNECTION_IMAGE_ACCOUNTING](#e_native_connection_image_accounting), [E_CONNECTION_ANNOTATION_PROPOSAL](#e_connection_annotation_proposal), [E_CONNECTION_ANNOTATION_REPLAY](#e_connection_annotation_replay), [E_WILLOW_PINE_DOC_AUDIT](#e_willow_pine_doc_audit), [E_899_CUT_DECISION](#e_899_cut_decision), [E_FIXED_SLOTS_CYCLIC_REPLAY](#e_fixed_slots_cyclic_replay).
**Last audit:** 2026-12-14, Linden with Rowan and Hazel evidence, [W560](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708); W560 replays protected choices before writing an explicit resequenced alternative. Both shifted G19 models remain under review..

<a id="p04"></a>
### P04 — Qualify seam chemistry and native interpretation

Make a representation seam remain a continuous backbone where chemistry says it is continuous.

**Delivered:** W63 reuses authenticated Cedar source-native links to expose existing bonds crossing the proposed ASU, exact image geometry, missing declared-graph coverage and source P/OP1/OP2. Optional viewer text is read-only; no chemistry or model change. W66 projects declared directed backbone continuation, representation/chemical/unknown boundaries and existing phosphate inventory from replayed packets. Unresolved partners retain P/OP1/OP2 intent; OP3 conflicts are scoped to continuation, with terminal phosphate consent separate. Exact route-image transport, optional view and preference context are read-only; no new edge or native enforcement. W67 resolves explicitly declared directed representation-boundary partners through existing graph and schema-2 proposal owners. Strict endpoint/capacity/intent checks, exact images and winding survive replay; no partner inference, atom editing or native enforcement. W68 observes eight existing source-native crossing angles per explicit cut: exact image energies, rotated gradients and native energies path agree. Live source symmetry/slack are verified; native proxy pickle loses sym_ops. This narrows lifecycle qualification without enabling restraints. A follow-up native angular manager omits cell context before serialization; subset/reindexing retains images, generic deepcopy does not. W71 freezes complete live angle metadata and rebuilds private image-bearing proxies with explicit unit-cell evaluation. JSON/deepcopy/pickle and a fresh native interpreter preserve two complete 1467-angle cut evaluations. Source-manager behavior and complete seam chemistry remain unchanged. W72 observes complete source-frame objective transport, changed-neighbor cache rebuilds and mmtbx normalization/shared-gradient-buffer agreement. Identity selection drops the local facade mapping and remains a negative control; no runtime activation. W73 adds a complete immutable source/image binding and explicit full reindexing.36 local mmtbx entry controls preserve geometry through identity/reverse/cyclic orders; partial selection and changed cell refuse. This is a numerical backend component, not an installed native selection hook. W74 native synthetic diffraction and geometry targets agree with all855 anisotropic tensors transported in memory; source work/test values and derivatives are invariant across both cuts. Actual model copy/selection reveals an unsupported pair_proxies protocol. No ordinary refinement or tensor serialization is qualified. W75 observes the stock source-only dry-run and coordinate-cycle consumer path; geometry, weight regularization and reports bypass a model-energy-only hook. Matched profiling controls agree; complete frame-aware native integration remains open. W76 adds source-bound representative native contact reports preserving exact image operations, directed membership and native multiplicity; native pair-table/report consumers remain unqualified. W77 binds representative contact reports through the immutable native-preview context, preserving old link/view defaults and proving source/cell/proposed-coordinate correspondence; native copy/refinement integration remains open. W78 distinguishes exact source identity/model copies from generic geometry deepcopy that drops nonbonded policy despite retaining contact rows. Isolated native parameter-object control reproduces table loss; complete live policy/copy ownership stays unqualified. W79 observes actual native outlier-query frame mixing despite correct scalar geometry; explicit local callback remapping restores source outlier identities. Source-frame geo records compare semantically, with raw presentation differences preserved. W239 composes the existing registered preview, continuation-phosphate observer and saved ReferenceFrame in a synthetic one-pair stagger across both strands, with P43/R3:H coordinate/tensor round trips. Explicit intent only; no automatic duplex choice or native writer. W240 provides an installed opt-in native-phosphate route through existing Cedar image chemistry. Complete preflight/one-cycle fit preserves fixed source-frame context and data;261 source/261 installed checks. Chemical recovery remains unaccepted. W243 removes reciprocal U* round-off false failures with a six-component Cartesian comparison, unchanged native frame/modes/Uiso and exact source ANISOU/BQ export.293 source/293 installed; both real anisotropic failures and12 real-change refusals replay cold. No whole-ASU or new live-fit qualification. W244 audits four Cedar-coordinated real-data fits on initially healthy cuts: all eight seam terms within 1.82 sigma, complete anisotropic return and reopened source-byte-preserving export, 84 frozen-input hashes. This closes the W243 fresh local return gate; general damaged-seam repair and whole-ASU scattering remain open. W299 binds a complete freshly Cedar-inspected phosphate group to an exactly replayed preview, preserving logical/coordinate sites, strand IDs and separate native/display operators. Genuine two-link parent correspondence, 111 source/111 relocated checks and full Willow regression pass; no new force, fit or checkpoint authority. W300 completes ordinary refine-003 to refine-004 with both inherited phosphate groups, exact child descent and freshly bound unreviewed recut. All862 atom identities and original parent survive, child unselected. Local geometry remains mixed; bounded restart evidence only. W301 maintains exact parent/direct refinement-child cut refresh through existing owners, preserving all declared connections and explicit/forest choices with fresh UNREVIEWED state. Genuine W300 replay reproduces862 atoms and both links; 177 source/installed checks and full Willow regression pass. No new fit or chemical acceptance. W302 rederives saved refreshes and every packet byte through the existing producer before graphical consumption. Real child inspector preserves862 atoms/edges, physical/image movement distinction and fresh-review status. Forged claims, substituted valid cuts and stale contexts refuse; no fit or selection. W303 compares two cuts of the same genuine refined child with the existing preference owner;862 atoms/two connections retained, no physical movement or invented review. Image-cycle limitation made explicit. W304 extends genuine ordinary recovery to3 cycles with both complete image force groups;862 identities/Q and124 Free retained. Both bonds/worst angles improve; mixed torsion/map evidence remains explicit. Fresh cut and density/ChimeraX comparisons remain unselected. W305 composes verified-child context, existing same-child alternatives and saved preference intake. Retained cut versus alternative explicit; context/packet/preference drift refuses. Current Cedar read-only compatibility checked; no selection or native admission. W306 quantifies fixed-anchor radial reach from saved native targets before another fit. D7 exact epsilon is reachable radially; B7 exact target is not, though one-width alternatives exist. No candidate or refinement; full orientation/chemistry separate. W307/W308 distinguish radial reach from severe fixed-sugar orientation strain; W309 identifies the absent registered two-group masked-force boundary before any fit. Both native links remain required; no experimental outcome or scientific closure is inferred. W310 qualifies a read-only full-native baseline inside both registered image-force groups; raw versus order-corrected differences on fixed bases do not affect the proposed five/six backbone masks. Explicit PDB/MTZ frame distinction, unchanged native packing/state and hook restoration verified; no motion or optimizer admission. W311 checks every variable in both five/six masks at 1e-4 and 1e-5 Angstrom. Both pass; worst shared C8 C5-prime y errors 4.912e-5/4.529e-7. All142 full native calls visit both groups; state/packing and hooks preserved. No movement yet. W312 matched five/six-atom geometry trials shorten D7/C8 O3-P to1.6101/1.6098 Angstrom but both reach50 iterations without convergence and leave epsilon near its periodic maximum. Six sugar hands/fixed atoms/other junction survive; one existing OP2-image-C2-prime contact worsens. Native term read confirms retained-force opposition, not missing epsilon force. W313 binds existing19-atom coupled-sugar scope to actual W304 D7/C8 source:23 bonds,4 fixed boundaries,6 sugar hands,20 held base atoms,6 held outer-phosphate atoms and6 C1-dependent planes.36 scope/10 cold checks; no movement/admission. Prior B1/B7 scope not inherited. W314 qualifies all57 derivatives of the actual19-atom D7/C8 mask with both registered groups. Worst errors7.800e-5/7.447e-7 pass; selected raw/corrected gradient difference22.09996 at D7 C1-prime shows plane correction is necessary.236 full calls, source/packing restored;20 cold checks. No motion. W315 completes one19-atom coupled-sugar trial: bond1.60677 Angstrom, max motion0.46310 Angstrom, six hands/fixed bases/other seam preserved.50-iteration cap, no convergence; epsilon circular error improves0.03049 degrees, failing predeclared35-degree progress. Five directed contacts newly positive; no scientific acceptance.25 cold science checks plus manifest repair, three-model/eight-control ChimeraX check. W558 checked seven saved bond tables. The 332 cut left only 158 of 159 intended bonds, even though the inspection command completed normally. W560 finds a 1.613 Å O3′–P despite a 4.262 Å carbon attachment in a shifted G19 seed. W563 reopens the written seed, distinguishes the two crossings per junction and checks the whole end across the same crystal mate.

**Closure audit:**

- Keep true termini/nicks distinct from ASU seams; preserve continuation phosphates and forbid automatic terminal OP3 chemistry caused only by serialization.
- Qualify native bonds, angles, planes and nonbonded behavior at the seam. Separate any required coordinate repair into a new S-track child; successful recutting itself cannot deform the crystal.
- Retain declared periodic P/OP1/OP2 chemistry independently of partner resolution. Fit verified continuations with the complete registered bond, angle, torsion and exclusion checks. A display break alone cannot authorize a symmetry bond.

**Next action:** Use autorefine --junctions for verified Birch and Pine declarations in the original frame. Qualify new sources and topologies explicitly. Check P enclosure and oxygen order, adjoining sugars, stacking, all periodic neighbours and the movement allowance. Keep W414/W417 display checks separate from chemistry.
**Evidence:** [E_PINE_TEST_BANK](#e_pine_test_bank), [E_NATIVE_REPRESENTATION_SEAMS](#e_native_representation_seams), [E_BACKBONE_INTENT](#e_backbone_intent), [E_EXPLICIT_CONTINUATIONS](#e_explicit_continuations), [E_SEAM_ANGLE_LIFECYCLE](#e_seam_angle_lifecycle), [E_ANGLE_SNAPSHOT](#e_angle_snapshot), [E_REFERENCE_FRAME_GEOMETRY](#e_reference_frame_geometry), [E_REFERENCE_FRAME_BINDING](#e_reference_frame_binding), [E_JOINT_FRAME_TARGET](#e_joint_frame_target), [E_NATIVE_CONSUMER_PROTOCOL](#e_native_consumer_protocol), [E_REPRESENTATIVE_PACKING](#e_representative_packing), [E_PREVIEW_PACKING_BINDING](#e_preview_packing_binding), [E_NATIVE_SOURCE_COPY](#e_native_source_copy), [E_NATIVE_REPORT_FRAMES](#e_native_report_frames), [E_COMBINED_FULL_AUDIT](#e_combined_full_audit), [E_C325_INSTALLED_COMPOSITION](#e_c325_installed_composition), [E_STAGGERED_DUPLEX_RECUT](#e_staggered_duplex_recut), [E_REGISTERED_PHOSPHATE_ENTRY](#e_registered_phosphate_entry), [E_CARTESIAN_ADP_RETURN](#e_cartesian_adp_return), [E_LIVE_ANISOTROPIC_RETURN](#e_live_anisotropic_return), [E_JOINT_RECUT_BINDING](#e_joint_recut_binding), [E_ORDINARY_CHILD_RECUT](#e_ordinary_child_recut), [E_CHECKPOINT_RECUT_REFRESH](#e_checkpoint_recut_refresh), [E_SAVED_RECUT_READBACK](#e_saved_recut_readback), [E_SAME_CHILD_CUT_CHOICE](#e_same_child_cut_choice), [E_THREE_CYCLE_ORDINARY_RECOVERY](#e_three_cycle_ordinary_recovery), [E_CHECKPOINT_CUT_CHOICE](#e_checkpoint_cut_choice), [E_FIXED_ANCHOR_PHOSPHATE_REACH](#e_fixed_anchor_phosphate_reach), [E_FIXED_SUGAR_AND_MASKED_BOUNDARY](#e_fixed_sugar_and_masked_boundary), [E_REGISTERED_ZERO_OBSERVATION](#e_registered_zero_observation), [E_REGISTERED_DERIVATIVES](#e_registered_derivatives), [E_HELD_FREE_NATIVE_MOVEMENT](#e_held_free_native_movement), [E_D7_C8_COUPLED_SCOPE](#e_d7_c8_coupled_scope), [E_D7_C8_COUPLED_DERIVATIVES](#e_d7_c8_coupled_derivatives), [E_D7_C8_COUPLED_MOVEMENT](#e_d7_c8_coupled_movement), [E_PHYSICAL_LAYOUT_REPLAY](#e_physical_layout_replay), [E_FIXED_SLOTS_CYCLIC_REPLAY](#e_fixed_slots_cyclic_replay), [E_CHECKED_SEED_JUNCTIONS](#e_checked_seed_junctions).
**Last audit:** 2026-12-14, Linden with Rowan and Hazel evidence, [W563](https://github.com/vecchioni-lab/NASolve/commit/0bc979e71cd2b729ab0260481cd77b734f2cb88c); W563 reopens the written seed, distinguishes the two crossings per junction and checks the whole end across the same crystal mate..

<a id="p05"></a>
### P05 — Complete the persistent Pine surgery/refine GUI loop

Keep cut, preview, child creation, refinement and review in one usable workbench.

**Delivered:** W300 completes ordinary refine-003 to refine-004 with both inherited phosphate groups, exact child descent and freshly bound unreviewed recut. All862 atom identities and original parent survive, child unselected. Local geometry remains mixed; bounded restart evidence only. W301 maintains exact parent/direct refinement-child cut refresh through existing owners, preserving all declared connections and explicit/forest choices with fresh UNREVIEWED state. Genuine W300 replay reproduces862 atoms and both links; 177 source/installed checks and full Willow regression pass. No new fit or chemical acceptance. W302 rederives saved refreshes and every packet byte through the existing producer before graphical consumption. Real child inspector preserves862 atoms/edges, physical/image movement distinction and fresh-review status. Forged claims, substituted valid cuts and stale contexts refuse; no fit or selection. W303 compares two cuts of the same genuine refined child with the existing preference owner;862 atoms/two connections retained, no physical movement or invented review. Image-cycle limitation made explicit. W304 extends genuine ordinary recovery to3 cycles with both complete image force groups;862 identities/Q and124 Free retained. Both bonds/worst angles improve; mixed torsion/map evidence remains explicit. Fresh cut and density/ChimeraX comparisons remain unselected. W305 composes verified-child context, existing same-child alternatives and saved preference intake. Retained cut versus alternative explicit; context/packet/preference drift refuses. Current Cedar read-only compatibility checked; no selection or native admission. W316 installed Willow/Cedar compatibility smoke reproduces the genuine W301 child refresh, compares two cuts, saves explicitly synthetic review input and reopens byte-identically after staged inputs and installations move. Current postmr stays unchanged; stale review and implicit-current/explicit-child mismatch refuse. 20 preparation / 25 cold-reopen checks. No deployed verified-child caller exists yet; branch-specific map_origin/preparation_attempt remain separate. W318 qualifies composed Cedar authenticated history/image owners, distinct Coot map_origin/preparation_attempt fields, all Willow commands and exact historical worker bytes against published main. Full14738/328subtests and installed/focused checks pass with scoped skips. No production caller or scientific gate is claimed. W319 exposes the existing verified-child/cut/preference API through nasolve-topostitch-view with installed authenticated owners. Explicit viewed/current labels and fresh-review state survive relocation.123 source/123 installed checks and13 declared real-case checks pass. No model selection or native refinement. W320 audits the actual Alder858→859 added-Hg hypothesis and unchanged original parent. Placement is not checkpoint/refinement descent; explicit admitted metal parent must precede a fresh cut and same-inventory child. No new run or capability claimed. W324 lets the read-only checkpoint observer receive authenticated checked histories in schemas 3–5 without widening motion/restart. Real C642 source/relocated readback preserves exact context and 413 files under its recorded compiler. Schema 7 and scientific adoption remain separately gated. W337 qualifies the current published-main composition and its installed/relocated consumers. Old W304/C642 contexts remain unchanged; no additional motion or selection authority. W409 binds the frozen locked assembly and installed motion owners; no finite motion authority. Corrected GUI boundary retains delivered child/history inspection and the open human interaction gate. W411 exposes declared protected spans, amber outlines and focus controls in the installed inspector, using existing scene fields. Cut clearance remains explicitly unassessed; no planner or browser-review qualification. W413 reads the real canonical refine-005/refine-007 return through the existing observer with an explicitly pinned newer Birch history reader. The unchanged installed Willow v14 refusal is retained; no restart, recut or chemical admission is added. W415 resolves the sole runtime conflict in an isolated exact-parent source union while preserving both frozen worker snapshots. Twenty focused policy tests and the existing ordinary archive read pass; no installed/full-merge qualification or public runtime change. W416 qualifies the prospective combined installation:431 source-identical files, installed Birch preparation and Willow view commands, five focused tests and unchanged real relocated cut scenes. Final integration/full regression and human review remain open.

**Closure audit:**

- Use the shared model tree and exact selection/Coot APIs; keep inspect, select and approve distinct, preserve current choice and return refinement diagnostics to the same session.
- Graphical actions bind source hashes and show actual nicks/seams/mates. Test stale views, competing choices, interrupted actions, manual imports and relocation without duplicating campaign/checkpoint machinery.
- Expose editable Pine periodic connectivity beyond the ASU, preserving prior user choices and exact logical/image mappings across reslicing or explicitly marking unresolved mappings. Keep intent, proximity and enforcement support separate.

**Next action:** Reuse W415/W416 prospective install and W417 authenticated combined8c3aff88 regression/browser evidence. Choose a concrete genuine repair child for persistent edit/recover/refine review; distinguish human nick/seam recognition from completed automated viewer controls. Run full regression on the eventual changed integration target, not again on unchanged evidence.
**Evidence:** [E_WILLOW_PINE_DOC_AUDIT](#e_willow_pine_doc_audit), [E_ORDINARY_CHILD_RECUT](#e_ordinary_child_recut), [E_CHECKPOINT_RECUT_REFRESH](#e_checkpoint_recut_refresh), [E_SAVED_RECUT_READBACK](#e_saved_recut_readback), [E_SAME_CHILD_CUT_CHOICE](#e_same_child_cut_choice), [E_THREE_CYCLE_ORDINARY_RECOVERY](#e_three_cycle_ordinary_recovery), [E_CHECKPOINT_CUT_CHOICE](#e_checkpoint_cut_choice), [E_INSTALLED_CHILD_REVIEW_REOPEN](#e_installed_child_review_reopen), [E_CEDAR_RELEASE_COMPATIBILITY](#e_cedar_release_compatibility), [E_INSTALLED_CHILD_VIEW_CLI](#e_installed_child_view_cli), [E_METAL_RECUT_PARENT_BOUNDARY](#e_metal_recut_parent_boundary), [E_CHECKED_HISTORY_OBSERVER](#e_checked_history_observer), [E_PUBLISHED_MAIN_COMPATIBILITY_W337](#e_published_main_compatibility_w337), [E_LOCKED_ASSEMBLY_MOTION_INTAKE](#e_locked_assembly_motion_intake), [E_PROTECTED_SPAN_INSPECTOR](#e_protected_span_inspector), [E_ORDINARY_RETURN_READER_COMPOSITION](#e_ordinary_return_reader_composition), [E_JOINT_VERSIONED_READER_CONFLICT](#e_joint_versioned_reader_conflict), [E_JOINT_INSTALLED_PREPARATION_INSPECTION](#e_joint_installed_preparation_inspection).
**Last audit:** 2026-12-09, Linden / Rowan, [W508](https://github.com/vecchioni-lab/NASolve/commit/99bbee4e7bdb256745fd94f9bb06cf2a99f992e5); Current-stage reassessment after sealed W507; statuses and acceptance unchanged.

<a id="p06"></a>
### P06 — Pass blind, multiplicity and ordinary-workflow controls

Prove ASU slicing is useful beyond a single convenient representation.

**Delivered:** No implemented capability is claimed.

**Closure audit:**

- Run blind 8D93-to-3GBI-style slicing without giving the transformer 3GBI coordinates; independently compare cut/topology afterward. Scattering invariance compares 8D93 with its own recut, not two different crystals.
- Pass extra/partial-copy, repeated-root, wrong-cut and healthy no-op controls through the ordinary Pine GUI/workflow; finish human review and supported-scope integration validation.

**Next action:** Use the existing Pine live-check bank, then add held-out cases only for genuinely untested behavior.
**Evidence:** [E_PINE_TEST_BANK](#e_pine_test_bank), [E_3T18_FRAGMENT_OVERLAP](#e_3t18_fragment_overlap).
**Last audit:** 2026-11-13, Linden, [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69); Backend implementation and documented evidence; no new scientific approval.

## Benchmark register

Private input/result bindings stay in local frozen receipts; these labels are not
operational paths or proof that an arbitrary model/dataset combination is solvable.

| Case | State | Jobs | Remaining evidence |
| --- | --- | --- | --- |
| B01 — Public 8D93 coordinate and native controls | PARTIAL_DIAGNOSTIC | S04, S05 | Qualify surrounding periodic packing and individual geometry under an explicit native masked policy; broad bend cleanup fixes its added angle but worsens collateral contacts. |
| B02 — 8D93 and 5W6W into user-supplied hex_data | MR_PREFLIGHT_COMPLETE_REPAIR_PENDING | S04, S06 | Resolve one-copy/composition and ASU-cut assumptions; qualify a repair before matched no-repair refinement. Original PDF/MTZ/CIF and native results stay local. |
| B03 — Straight/bent architectural controls: 3GBI→7R96 and bent 8CS1/7R96→DOHU/DT | REFERENCE_GUIDED_WORK_SIGNAL | S04, S06 | W418/W419 give a reference-guided bend and fixed-pose work signal. W420 retains actual periodic context and central nick alternatives. W421–W423 qualify and compare conditional outer chemical recovery, improving gap and exterior links with local sugar strain remaining. Resolve convergence/anchor question from saved states; no density-inferred bend, actual target-routing selection or ordinary diffraction recovery is established. |
| B04 — Blind 8D93-to-3GBI-style ASU cut | PLANNED | P03, P04, P06 | Withhold reference coordinates during surgery; use same-crystal before/after scattering invariance and independent later topology/cut comparison. |
| B05 — Healthy, wrong/ambiguous, impossible and representation controls | PARTIAL_SYNTHETIC | F02, S02, S03, S04, P01, P06 | Extend current synthetic controls to physically qualified and held-out structures; include special positions, partial copies and winding. |
| B06 — Density-guided and nonuniform/strand-specific relaxation | PLANNED_EXTENSION | S04, S06 | AutoRefine and Refine Doctor helix reports now pair a whole-model periodic density view with the local contours and connected negative P stretches. Keep PNG export on both canvases, the two 0.2× radii, density fade and atom brightness as the default controls in future solve reports where full map coefficients and image provenance are available. For local meshes or incomplete inputs, show only the supported scene. A declared paired window can cross a translated tip without creating a bond. Its guide and geometry keep other atoms fixed. Review both rails after all-site release, including any factor rounding warning. A separate, explicit P1 same-register comparison supports work-only heavy DNA with one B and qualified paired images. Preserve both controls and open-start refusals. See docs/paired-motion.md. Next, qualify the detector across resolutions and distinguish displaced winding from disorder before considering a campaign trigger. Calibrate with Simon against healthy/noisy and displaced controls across resolution, occupancy/ADP and map-processing conditions before proposing motion. Then consider nonuniform/strand-specific density-guided fitting; a red voxel or universal sigma cutoff is not a displacement instruction. Also qualify bend center/width and localized, distributed or distal curvature variants using support before and after refinement. Construct 4T28/PDB 8SJW at 7.64 A is a user-proposed localized B:11 bend control; entry identity verified, residue/density interpretation pending. Predeclare search budgets and retain all attempts; avoid repeated Rfree-guided tuning. Reuse Hazel's maintained nasolve.metal.map_diagnostics and saved-coefficient provenance/periodic-sampling checks through a shared owner; keep own-endpoint versus common-reference sampling distinct. Hg sigma/radius and occupancy/scattering assumptions are not phosphate calibration; no new map reader or density decision implementation is authorized by this reuse note. Before density-guided search, bind coefficient generation including work/free selection, missing-data fill, filtering/isotropization/sharpening. Ordinary display maps are not implicitly work-only; exact coefficient membership does not alone establish use of observed amplitudes. W153 adds an experimental counterexample to geometry-only acceptance: no-op/reference drift, more ideal planes and persistent B2P negative density with fixed B/occupancy. Preserve original raw observations/Free and explicitly record adaptive effective-work filtering. Common endpoint R arithmetic does not retroactively equalize trajectories. W155 now records prescribed known-phase displacement/Q/B scattering counterexamples, not an experimental/model-assisted/noisy attribution matrix. Its original version-API capture is unavailable and explicitly retained. Hazel's matched global-scale and own/common-position controls remain separate precedents. W160 adds the declared noiseless model-assisted zero/position/B panel and near-zero normalization caveat; noisy/experimental attribution and detector calibration remain open. W480 fixed-flank core searches remain unselected; resume local source-measured paired-step/taper construction from the corrected placed bridge. |
| B07 — 9PGR designed blunt single-base stacking | PLANNED_EXTENSION | S02, S04, S05, S06 | Reconstruct labelled contact frames/operators and signed-twist convention; qualify density-supported single-pair contact and healthy/wrong-mate controls without coaxial or covalent closure. Local SI table inspected; no fit/refinement executed. |
| B08 — 7U3O, 9ZYW physical-nick control and user-supplied asymmetric-triangle datasets | FIXED_SITE_REPLAY_INTACT_CONTROL_OPEN | S04, S06, S07, S08 | W566 and W567 cover public fixed sites and a matched three-way a2T7 refit. The intact-body control remains open. Bind chosen examples, sequences, motif/copy mapping, molecular pivot/axis and common Free-R data. User confirms available three examples suffice; third local AlphaFold source is optional follow-up. Compare independently bent 0/120/240-degree placed siblings strictly after PostMR and first refinement, with no MR rerun, fixed data and per-model maps. Retain ambiguous/duplicate/failed states; blinded known-answer and degraded-resolution controls before unresolved benchmarks. 2 December clarification: rotate the entire chemically defined molecule, including physical nicks and terminal phosphate chemistry, with an explicit proper rotation/pivot/translation in the measured cell. Baseline plus two immutable cyclic siblings receive matched native settings and relaxation; compare nick-local maps/geometry, contacts, packing and global fit, allowing indistinguishability. Separate-part reassignment and the lowest fixed-coordinate work CC/Rfree do not qualify this feature. W393 reuses historical sticky declarations on three matched refined placements: rank3 has smaller aggregate contact mismatch, but two edges remain open and Rfree prefers rank1. Bind authoritative end/interior-pair/nick roles before fuller local scoring; no selection or canonical B08 closure. Separately check [full cyclic repartition](campaign-model-roadmap.md#rotate-the-strand-assignment-on-fixed-sites-b08-queued) with no rigid-body motion. W560 covers assignments on fixed slots. Hold unequal-rail reconstruction and shifted seed recovery separately. |
| B09 — Final geotest altered-arm alignment: X11_18 (P4_3), X11_22 and frozen related members | READ_ONLY_INVENTORY_BOUND_REPAIR_PENDING | S04, S05, S06, S07 | Nine historical members inventoried locally with 204 recorded hash/size comparisons passing. Named seeds bound: X11_18 dataset2/P4_3/refine-002 (REVIEW, current checkpoint remains postmr) and X11_22/refine-001. X11_18 input MTZ is labelled P4_1; preserve exact saved model/data setting lineage before repair. Raw Free-R columns are bound, not a complete workflow audit. Remaining panel selection, independent sequence/arm/symmetry-partner mapping, coupled geometry and matched refinement/human review remain open. No new solve or adoption; see docs/topostitch.md#final-geotest-alignment-gate-planned. |
| B10 — Explicit opt-in sticky-end enforcement, independent of automatic placement | PLANNED_NOT_IMPLEMENTED | S05, S06 | Reuse registered inputs where appropriate: declared canonical 8D93 contacts first, independent 5W6W/DOHU next, then 7R96 user-proposed mismatches after exact sequence/contact inventory and separate plane-only qualification. Include healthy/displaced, wrong partner/image/register, missing-atom and duplicate-native controls; compare matched enabled/disabled refinement, geometry/packing and original data/Free-R where available. No new inputs, execution or validated geometry result from this plan. W37 first-guessed5W6W identity-image pairs are numerical fixtures, not reviewed healthy sticky ends; retain their175.96degree-angle/large-step DERIVATIVE_REVIEW and audit exact contact/image identity before reuse. Local W-catalogue identity/terminal inventory is now recorded through the existing sequence-family owner; actual C_G and noPO4 variants differ from seq_base and have distinct D1 phosphate content. These are derived search models, not automatically healthy deposited controls. No inference, mutation, native fit or geometry qualification; bind exact actual inventory/terminal intent before use. |
| B11 — Maximally fragmented ASU: blocks and one whole nucleotide per symmetry image | PLANNED_NOT_RUN | P03, P04, P05, P06 | PUB05, planning only. After scoped mixed-image export, complete chemistry and restart gates, compare original, predeclared 2-or-3-nt blocks and individual-nucleotide images on one frozen source/data/Free-R panel. Prefer a preserved computational-frame workflow first; direct all-seam native refinement is a separate claim requiring term/exclusion/gradient qualification. Preserve deposited ADPs, original shared TLS meaning, atom inventory and unresolved true nicks. Preflight scattering equivalence before matched refinement; record mapped geometry, maps, R statistics and failures. Reuse W246/W249 and W256-W275, not another benchmark bank. Protocol and figure: docs/topostitch.md#maximally-fragmented-asu-refinement-stress-test-planned. Revisit at relevant P03/P04/P05 scoped audits; current P03/P04/P05 and release priorities unchanged. Later extensions: LNA chemistry remains planned; metal B/occupancy/fdp recovery is DEFERRED until Hazel/Alder has a qualified nonzero-fdp case and scoped recovery/identifiability tools. Query Hazel at that later milestone, not now. The fixed-zero-fdp FT_Hg original is historical only, not a selected substitute. No case selected or recovery claimed. See docs/topostitch.md#chemistry-extensions-hg-and-lna-planned. |
| B12 — Eight-bp-centre 8DAG/P63 and candidate cubic13DG/P4132 | PLANNED_NOT_RUN | F01, F02, S04, S05, S06 | Keep accessions distinct:8DAG is P63,13DG is a22-bp P4132 triangle and only a candidate for the investigator intended cubic case. Confirm accession before execution. Independently bind sequences, lengths, physical ends/junctions, original work/free and joint crystal images; use the existing staged reference-guided then data-guided bend/recovery protocol, not independently nearest partners or copied target geometry. No current run or parameter sweep. |

## Evidence and limits

<a id="e_software"></a>
### E_SOFTWARE — software_validation

[Evidence contract](topostitch-periodic.md#current-validation-receipt--2026-11-14) at [W38](https://github.com/vecchioni-lab/NASolve/commit/5f7aad230eb04728de4211e69c496fa75948eef2).
W38 explicit mask/direct native composition: 45 focused source tests; full Willow checkout 1,323 tests + 229 subtests. Five sandbox-only /bin/ps failures in campaign process tests clear in the full rerun with required access. Installed wheel from separate test tree: 410 tests + 18 subtests (all TopoStitch plus construct-registration/run-context/AutoRefine/Doctor); relocated original-copied-path-absent selection: 107. Lean imports/mask arithmetic and isolated installed native source/perturbed targets pass. This is the Pine-derived Willow suite, not Cedar or a combined integration.
**Limit:** Current installed check is focused, not a platform matrix. Native compatibility is the tested read-only capture/review path, not a combined Cedar/Willow build or scientific acceptance.

<a id="e_registration"></a>
### E_REGISTRATION — existing_backend

[Evidence contract](construct-registration.md) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69).
Existing explicit logical/copy registration is reused; focused existing registration tests pass.
**Limit:** No new authoritative Scout wiring, symmetry-dependent registration or recut execution is implied.

<a id="e_native_8d93"></a>
### E_NATIVE_8D93 — native_diagnostic

[Evidence contract](topostitch-preview.md#public-8d93-native-interpretation-comparison--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69).
Public source, explicit preview and fitted candidate complete Phenix 2.2.1-6174 interpretation via Cedar ecafc98: REVIEW, 855 atoms and unchanged inputs. Fitted contact target improves but one additional severe captured angle deviation remains.
**Limit:** No diffraction refinement, density-aware fit, full periodic geometry approval or scientific acceptance; raw diagnostic artifacts remain local.

<a id="e_nar_review"></a>
### E_NAR_REVIEW — source_review

[Evidence contract](topostitch.md#implementation-sequence-and-benchmark-gates) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69).
NARestraints v1.1.3 guesser source matches the local checkout: geometric seeds, antiparallel runs and repeated weak edge rescue; raw traversal uses chain/integer adjacency and greedy selection.
**Limit:** Review only; no TopoStitch integration or complete-topology authority.

<a id="e_pine_test_bank"></a>
### E_PINE_TEST_BANK — planned_acceptance_bank

[Evidence contract](construct-registration-live-checks.md) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/ce0a1bfee9d9d63edd09be84fe7a3117c65a6c69).
Existing blind recut, seam, multiplicity, repeat and persistent-GUI controls are retained as the acceptance bank.
**Limit:** Unchecked planned tests are not execution evidence.

<a id="e_image_audit"></a>
### E_IMAGE_AUDIT — Selected present-atom image observations

[Evidence contract](topostitch-periodic.md#selected-atom-image-audit) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/2d7544bb5fa6902e667039c6c9b090e5299bb301).
Exact operator/lattice records, metric-bounded orbit coincidences, source-label ambiguity and selected-image overlap are inspected with finite work/output bounds. Public 8D93: 240 selected atoms and 274,916 tests; no orbit coincidences or selected overlaps. Sources unchanged.
**Limit:** Coordinate coincidence is tolerance-bound evidence, not an identity merge. Periodic fitting now refuses ambiguous selected source coordinates before optimization; missing/unselected atoms, global capacity and Pine cut/scattering invariance remain unqualified.

<a id="e_mr_local"></a>
### E_MR_LOCAL — Local native MR placement preflight

[Evidence contract](topostitch-periodic.md#local-diffraction-benchmark-preflight--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/fe4388facbd3450086f16c645db09de918931a1c).
Five serial single-job Phenix 2.2.1-6174 MR executions completed for the supplied hexagonal and basic-dataset controls. Exact scientific results, source bindings and outputs remain in local frozen receipts; no scientific data committed.
**Limit:** One-copy/source-chemistry assumptions and different ASU cuts remain relevant. This is placement preflight, not TopoStitch deformation, matched refinement, PDF-discovery support or scientific acceptance.

<a id="e_tighter_native"></a>
### E_TIGHTER_NATIVE — Matched native tighter-backbone controls

[Evidence contract](topostitch-preview.md#stricter-backbone-controls--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/84cb847a493654cca8a0ae79f28e000615d5afc3).
Three predeclared public 8D93 backbone-penalty controls improve the pair target with less source-relative strain. Complete Phenix 2.2.1-6174 read-only captures, Cedar cd744e2 mechanics checks, exact named proxy multisets and matched scalar identities show no new nominal >=5 bond/angle/chirality outliers; the original fit adds one angle outlier.
**Limit:** Source outliers remain. This is a local descriptive tradeoff, not closure, torsion/packing/native residual qualification or diffraction improvement. Native inputs and derived models remain local; no new product default is calibrated.

<a id="e_extended_backbone"></a>
### E_EXTENDED_BACKBONE — Extended source-change geometry and native diagnostic

[Evidence contract](topostitch-preview.md#extended-backbone-checks--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/6fc48984b5170a2411f576ab3262826963384226).
Schema 2 audits four junction angles and circular epsilon/zeta/alpha changes in fitting and serialized previews. Public 8D93 extended fit improves the contact target; complete Phenix 2.2.1-6174 capture, bound Cedar cd744e2 receipts, contexts and named proxies match; no new nominal >=5 captured scalar outliers. Schema 1 remains replayable.
**Limit:** Source-relative change only: no torsion ideal/pucker, phosphate valence, full packing, atomic closure or diffraction qualification. Source outliers remain; scientific artifacts stay local.

<a id="e_post_image"></a>
### E_POST_IMAGE — Post-transform exact image audit

[Evidence contract](topostitch-preview.md#periodic-source-and-candidate-image-checks) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/a3e497825be1b7983739b35af83fb280897559c2).
An improving serialized fit is rechecked against the original exact selected image and atom identities. The demonstrated source-clear/candidate-colliding regression now returns TRANSFORMED_IMAGE_REVIEW_REQUIRED with no trial. New evidence binds candidate bytes and source selection; no partner re-search.
**Limit:** Selected present-atom coincidence evidence only; no full van der Waals packing, physical capacity, native closure or approval.

<a id="e_native_transport_relax"></a>
### E_NATIVE_TRANSPORT_RELAX — Native symmetry gradients and fixed-base relaxation controls

[Evidence contract](topostitch-preview.md#native-transport-and-backbone-only-relaxation-diagnostics--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/a3e497825be1b7983739b35af83fb280897559c2).
Complete local Phenix 2.2.1-6174 probes match 5 periodic bond and 8 angle values/ASU gradients. Source and placed models separately relax 107 sugar/phosphate atoms with fixed bases/anchors; fresh captures match contexts/proxies, lower native targets and resolve three severe angles each without new severe scalar outliers. All 321 endpoint coordinates pass finite-difference checks.
**Limit:** Local diagnostic only, no new production native policy. Both stop at 200 iterations; some geometry components increase. No contact, dictionary or chemical-link edits, plane transport qualification, diffraction refinement or adoption. Reuse Cedar lifecycle at integration; artifacts remain local.

<a id="e_native_planes"></a>
### E_NATIVE_PLANES — Reproducible native plane integration gate

[Evidence contract](topostitch-preview.md#reproducible-native-plane-gate) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/7255bfd70e4ffa84068bd008ca1b3360b72848af).
A committed synthetic probe reproduces Phenix 2.2.1-6174 raw symmetry-planarity and Cartesian-parallelity derivative failures. Explicit Cartesian image pullback passes for planarity and, reusing Cedar both-first-planes correction, parallelity. Public 8D93 two-plane controls also pass the corrected composition; raw negatives remain.
**Limit:** No production native adapter, manager attachment, optimization or blanket API qualification. Native symmetry-parallelity constructor is unsupported. Existing Cedar correction/lifecycle remain owners; no native installation or Cedar files modified.

<a id="e_view"></a>
### E_VIEW — Verified read-only coordinate comparison

[Evidence contract](topostitch-preview.md#offline-originalcandidate-view) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/0f176a965223af7aafbc433939d2d054f608524a).
Standalone offline view replays frozen previews, displays actual source/candidate and optional exact mate, and exposes points, traces, contact distances, geometry changes and unrefined/unreviewed state. Public 8D93 installed artifact has 404 atom instances, 204 moved.
**Limit:** No Apply/Refine/Approve or campaign/checkpoint state; no Pine cut choices or recut graph. Browser visual/interaction validation blocked by local-file automation policy; mock-DOM checks are not rendered-browser evidence.

<a id="e_transport"></a>
### E_TRANSPORT — Shared image-coordinate and ASU-gradient transport

[Evidence contract](topostitch-preview.md#shared-image-coordinate-transport) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/3cb9723a4effa6cb58ea97c1972b369c77e154fd).
The viewer and committed native probe share proper Cartesian images and accumulated transpose-gradient pullback. Tests compare independent fractional paths, inverses, repeated shared ASU indices and finite-difference derivatives. Phenix 2.2.1-6174 corrected Cartesian plane checks pass using the shared core; raw negative controls remain.
**Limit:** Numerical arithmetic only; explicit matrices alone do not prove crystallographic membership. No production native optimizer, new chemical topology, symmetry equivalence/packing proof or scientific acceptance.

<a id="e_masked_native"></a>
### E_MASKED_NATIVE — Local masked native and contact-preservation controls

[Evidence contract](topostitch-preview.md#complete-recipes-native-exclusions-and-broader-bend-controls--2026-11-13) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/7f4d334713479b26eee26fb6e2208ad42d9c3f50).
Complete Phenix 2.2.1-6174 local masked trials validate every movable ASU derivative before/after optimization and PDB rounding. Complete NAR recipes and matched core-pair controls pass readback; broader bend plus fixed-base cleanup removes its added angle and three inherited ones with all base coordinates fixed. Native bond edits alter exclusions; collateral periodic overlap and individual geometry regressions remain.
**Limit:** All trials hit 200 iterations. Additive and native-edit objectives are different physics. Better intended contacts, lower total energy and fewer severe scalar outliers do not qualify surrounding packing. No production masked adapter, diffraction comparison or scientific acceptance. Local scientific files/workers excluded from Git.

<a id="e_packing"></a>
### E_PACKING — Authenticated native directed packing comparison

[Evidence contract](topostitch-preview.md#captured-native-packing-comparison) at [earlier work](https://github.com/vecchioni-lab/NASolve/commit/7f4d334713479b26eee26fb6e2208ad42d9c3f50).
Thin comparison reuses Cedar capture/authentication and directed pair replay. Exact relative-image matching preserves multiplicity and separates new overlap from neighbor-list change. Real original/broad-cleanup captures confirm 20 directed rows newly overlap and 103 worsen despite lower total native nonbonded energy; relocated copied evidence produces byte-identical output with original reads blocked.
**Limit:** Read-only unchanged-policy scope. Directed counts are not unique physical contacts, a clashscore or chemical acceptance. No independent neighbor enumeration, torsion/plane comparison, native optimizer or model promotion.

<a id="e_public_reference"></a>
### E_PUBLIC_REFERENCE — Matched public-reference diffraction pilot

[Evidence contract](topostitch-preview.md#w34--matched-public-reference-diffraction-control) at [W34](https://github.com/vecchioni-lab/NASolve/commit/50e82386b0b8d8e91d3c3c4f93bc1a4fdf8b2c6b).
Three complete Phenix 2.2.1-6174 coordinate-only runs preserve the same 3,333 observations and 176 free reflections. Final Rwork/Rfree: original .1776/.2284; cleanup .1779/.2274; bend+cleanup .1772/.2276. Selected contacts remain better with bending, but no meaningful additional held-out benefit is established. Native geometry/packing tradeoffs and exact readbacks are retained.
**Limit:** One already-refined public reference, no artificial MR damage or broader scientific acceptance. No added pair restraints, density inspection, weight tuning, campaign publication or adoption. S05 remains partial; generated artifacts stay local.

<a id="e_native_callback"></a>
### E_NATIVE_CALLBACK — native_api_diagnostic

[Evidence contract](topostitch-preview.md#w36--native-restraint-callback-useful-arithmetic-incomplete-lifecycle) at [W36](https://github.com/vecchioni-lab/NASolve/commit/a890fffacc12e62046b7ecac96b60a2cf101c23b).
Complete Phenix 2.2.1-6174 read-only energy/derivative/lifecycle probe: added two-atom image-term derivative error <5.4e-10, wrapper and energy-only calls pass; all-atom selection and symmetry discard drop the callback, normalized target count is unchanged, ordinary geometry flags do not disable it. Original 855 atoms and native definitions unchanged.
**Limit:** Artificial term, no full DNA recipe, optimizer/refinement or production callback integration. No generic normal-CLI callback loader demonstrated; captures remain local. Existing raw plane-gradient failures and bond-edit exclusion semantics still apply.

<a id="e_pair_recipe"></a>
### E_PAIR_RECIPE — complete_native_pair_recipe_binding

[Evidence contract](topostitch-preview.md#w37--complete-canonical-pair-recipe-backend) at [W37](https://github.com/vecchioni-lab/NASolve/commit/8653b96f6b79bb1c66b12afb59261ceb4b6ef9be).
Complete Phenix 2.2.1-6174 energy/derivative probes bind actual NARestraints full planes/contacts using Cedar correction and shared exact image transport. 8D93 14-pair/798-coordinate, independent 7R96/114-coordinate, synthetic P43 and P21 controls pass. Independent 5W6W and strained P1 retain DERIVATIVE_REVIEW at larger step; per-coordinate step convergence is recorded. Eight negative controls pass throughout; native atom sorting is explicitly disabled after an independent fixture exposed changed order.
**Limit:** Unnormalized additive pair energies only, no native exclusions/bond edits, movement mask, optimization, callback/lifecycle integration, density or scientific acceptance. General input-driven backend; fixture identities never enter algorithm rules. Scientific inputs and receipts stay local.

<a id="e_masked_composition"></a>
### E_MASKED_COMPOSITION — direct_masked_native_composition

[Evidence contract](topostitch-preview.md#w38--explicit-movable-coordinates-and-direct-native-composition) at [W38](https://github.com/vecchioni-lab/NASolve/commit/5f7aad230eb04728de4211e69c496fa75948eef2).
Complete Phenix 2.2.1-6174 checks of all 321 fixed-base and 612 whole-window variables on the prior exact-source-bound control, plus all 246 variables of an independent 7R96 canonical-pair mask, pass at source and declared nonuniform perturbations. Ten negative controls reject identity/reference/definition/callback changes, invalid masks, motion/weight failures and budget exhaustion. Exact fixed coordinates and native/pair/tether component sums reproduce; installed native targets match.
**Limit:** Direct unnormalized evaluator only. Native construction/context and complete nonbonded/exclusion-policy authentication remain caller-owned; Cedar fixed_signature does not cover that entire policy. No optimizer, manager rebuild/continuation, refinement, packing acceptance or model promotion. Artifacts stay local.

<a id="e_captured_composition"></a>
### E_CAPTURED_COMPOSITION — authenticated_initial_native_reconstruction

[Evidence contract](topostitch-preview.md#w39--reconstruct-the-observed-native-starting-context) at [W39](https://github.com/vecchioni-lab/NASolve/commit/9cfd5e1c1bed50a89b815c53014dc156195f10d6).
Cedar-authenticated captures rebuild through fresh trusted workers and exactly match complete initial observed monomer/geometry/energy/ASU inventories. Phenix 2.2.1-6174 107-atom, 204-atom and independent 82-atom controls exactly reproduce W38 source/nonuniform composed energies. Request-hash and resealed-worker negatives reject before execution. Installed and relocated reconstruction pass; full Willow 1338 tests plus 229 subtests.
**Limit:** Developer-only initial reconstruction/evaluation. No complete exclusion/neighbor-generation authentication, optimizer, candidate, refinement or adoption. Native capture and numerical owners remain Cedar; scientific artifacts stay local. No combined Cedar/Willow build is claimed.

<a id="e_endpoint_review"></a>
### E_ENDPOINT_REVIEW — masked_endpoint_capture_review

[Evidence contract](topostitch-preview.md#w40--bind-endpoint-review-to-movement-and-serialized-bytes) at [W40](https://github.com/vecchioni-lab/NASolve/commit/a2382bcad6043cdd3441ccd6c4f2f5231ef9a110).
Exact source/full-precision/mask/PDB binding and Cedar-owned mechanics/environment review pass three complete Phenix 2.2.1-6174 endpoint captures. Default ANISOU rejection is retained before explicit Cartesian preservation. Lower aggregate repulsion coexists with 38 worsened directed contacts in one control. Legacy packing content is unchanged; wrong request hashes reject. Installed audits match; relocated review is byte-identical with original reads blocked. Full Willow 1358 tests plus 229 subtests.
**Limit:** Nonuniform perturbation controls, not optimized repairs. Full-precision native energies/packing and endpoint derivatives are not evaluated by the read-only reviewer. Native scalar deferrals, pucker/absolute stereochemistry, ADP and diffraction qualification remain open. No adoption or combined Cedar build; scientific files remain local.

<a id="e_bounded_trial"></a>
### E_BOUNDED_TRIAL — bounded_native_trial_and_endpoint_derivatives

[Evidence contract](topostitch-preview.md#w41--bounded-native-trials-and-matched-cleanup-controls) at [W41](https://github.com/vecchioni-lab/NASolve/commit/84e1c3092e4c4bc7a36a6cd0a77ab8ff3a028bc5).
Five complete Phenix 2.2.1-6174 trials pass all source/full-precision/serialized derivative checks and fresh rounded native target readback. Paired/cleanup controls expose constant fixed-base pair terms and whole-window geometry/packing tradeoffs. Budget and authenticated preexisting-edit negatives reject. Full Willow 1364 tests plus 229 subtests; 107 installed/relocated focused tests and a complete installed/relocated native trial plus default read-only compatibility pass.
**Limit:** Every 200-iteration control remains NOT_CONVERGED_LIMIT with individual packing regressions. No complete chemistry, full-precision fresh packing, diffraction, repair or adoption qualification. Diagnostic reports only, not resumable campaign runs; scientific files remain local. No Cedar edits/merge.

<a id="e_captured_job_api"></a>
### E_CAPTURED_JOB_API — installed_captured_native_job_boundary

[Evidence contract](topostitch-preview.md#w42--one-installed-captured-job-boundary) at [W42](https://github.com/vecchioni-lab/NASolve/commit/25ca9d6ac76f72e1f670096a76a6dcee87b7f416).
Installed API and thin compatible CLI reuse Cedar capture, observation layering and owned execution. Complete Phenix 2.2.1-6174 source readonly/trial content matches W41 exactly. Installed/relocated Willow and temporary Cedar 948a7860 plus explicit Willow modules complete native evaluation, including injected runner. Three actual-owner failure controls preserve receipts and exception semantics without native launch. Full Willow 1372 tests plus 229 subtests; installed focused 74; temporary combined focused 244 plus 19 subtests.
**Limit:** Temporary adapter compatibility only, not a branch merge or full combined suite. Willow alone retains explicit trusted Cedar source requirement for execution. No new chemistry/packing qualification, diffraction, campaign registration, checkpoint or adoption authority. Scientific captures and combined artifacts stay local.

<a id="e_endpoint_observations"></a>
### E_ENDPOINT_OBSERVATIONS — full_precision_and_rounded_native_endpoint_observations

[Evidence contract](topostitch-preview.md#w43--full-precision-endpoint-observations) at [W43](https://github.com/vecchioni-lab/NASolve/commit/ab48c235e463bfbc3d97ec0f55a8025be106ebcb).
Five complete Phenix 2.2.1-6174 source/full-precision/rounded observations replay through Cedar ASU and selected-environment owners. Rounded observations agree with independent W41 PDB captures in full native energy/gradient and matched pair residuals; changed neighbor rows contribute zero in these controls. Binary displacement roundtrip failure is retained and covered explicitly. Full Willow 1384 tests plus 229 subtests; installed/relocated focused 127 and byte-identical complete endpoint review. Wrong hashes and fixed motion reject before launch; default native behavior reproduces W41.
**Limit:** Fixed-manager coordinate observations, not ordinary full-precision model reinterpretation or universal exclusion/neighbor completeness. Capped trials and per-contact regressions remain; no broader chemistry, diffraction, physical repair or adoption qualification. Scientific files stay local; no Cedar edits/merge.

<a id="e_pair_attribution"></a>
### E_PAIR_ATTRIBUTION — native_selected_and_core_pair_attribution

[Evidence contract](topostitch-preview.md#w44--individual-pair-attribution) at [W44](https://github.com/vecchioni-lab/NASolve/commit/f448549b96a90d4035e3479c297212bbb5a339e5).
Five complete Phenix 2.2.1-6174 endpoint controls reproduce native container sums and expose individual pair changes. Whole-window paired improves all pair totals; cleanup worsens one selected and two core pairs. Full Willow 1397 plus 229 subtests; focused 50; installed/relocated 140 and byte-identical native report. Existing review dictionaries remain identical after removing only the new field; compact JSON reduces size about 55%.
**Limit:** Read-only diagnostic attribution, not calibrated chemistry acceptance. Original trials remain capped with packing regressions and imperfect contacts. No objective changes, ordinary refinement-consumer qualification, Cedar edits/merge or campaign adoption. Scientific files stay local.

<a id="e_core_control"></a>
### E_CORE_CONTROL — matched_retained_core_native_control

[Evidence contract](topostitch-preview.md#w45--matched-retained-core-control) at [W45](https://github.com/vecchioni-lab/NASolve/commit/a8531f5958a9d3c8857ed4e2f224b1a8a4f3c108).
One complete Phenix 2.2.1-6174 core-only trial uses the same source, mask, tether and caps as W41 paired trial. All 612-variable initial/full/rounded derivative checks pass, as do complete endpoint observations and independent rounded target/gradient/packing parity. All core pair totals improve; one selected pair worsens without its terms, while both improve with them. Existing APIs suffice; W44 full/installed validation remains applicable.
**Limit:** Both trials remain NOT_CONVERGED_LIMIT; per-contact regressions, imperfect contacts, broader chemistry and ordinary refinement enforcement remain open. No runtime/schema change, new chemical policy, Cedar edits, diffraction or adoption. Generated scientific evidence stays local.

<a id="e_native_terms"></a>
### E_NATIVE_TERMS — native_torsion_and_plane_endpoint_observations

[Evidence contract](topostitch-preview.md#w46--native-torsion-and-monomer-plane-observations) at [W46](https://github.com/vecchioni-lab/NASolve/commit/17d0efe6df451f22535db9253c1588dd4e248896).
Maintained Cedar kernels match original live proxies and complete native family targets/gradients in six Phenix 2.2.1-6174 endpoint controls. Live missing/nondefault torsion policy and nonidentity images reject. Per-term scope/measurements retain local regressions hidden by aggregates. Full Willow 1416 plus 229 subtests; focused 40; installed/relocated 159 plus exact native report. Temporary installed Cedar 7e843af7 composition passes 159 focused tests and byte-identical native review via its owned runner.
**Limit:** Fixed-point identity-only torsion/plane observations, not new derivative or chemical qualification. Other families remain deferred; no pucker assignment, ordinary corrected refinement, Cedar edits, branch merge, complete combined suite or adoption. Initial sandbox permission and temporary missing-wrapper failures are retained. Scientific evidence remains local.

<a id="e_single_edge_capacity"></a>
### E_SINGLE_EDGE_CAPACITY — selected_single_periodic_edge_capacity

[Evidence contract](topostitch-preview.md#w47--one-periodic-edge-and-its-reciprocal-partners) at [W47](https://github.com/vecchioni-lab/NASolve/commit/c887c65ea966b3a7107a1220289fde646587e875).
Shared exact reciprocal incidence retains lattice translations for selected source/transformed audits. P1/P2/C2/P43 controls distinguish one versus two self-image partners; ambiguity stays under review. Periodic fitter consumes scoped capacity. Full Willow 1424 plus 229 subtests; focused/installed-relocated 68. Public 8D93 numerical report exactly reproduces apart from added capacity metadata and algorithm v5, including after relocation with old paths blocked.
**Limit:** One declared edge under present selected-coordinate/tolerance assumptions; full molecular identity, special-position equivalence, global scheme, sequence/orientation, geometry and connection acceptance remain unqualified. No native Phenix/Coot execution, chemical link, recut, Cedar edits or adoption. Generated evidence stays local.

<a id="e_declared_graph"></a>
### E_DECLARED_GRAPH — declared_periodic_graph_and_registered_scope

[Evidence contract](topostitch-periodic.md#w48--declared-periodic-graph-for-pine) at [W48](https://github.com/vecchioni-lab/NASolve/commit/a542ea8dc375faeab85cc6196cf5e400603bccc8).
20 new graph regressions pass and fail on the pre-patch checkout. Full Willow: 1444 plus 229 subtests. Installed/relocated graph and owner tests: 113. Public 8D93 registered graph reproduces exactly with original paths blocked and original temporary checkout absent; all input bytes preserved. Five installed entrypoint helps, lean import and Python 3.10 syntax checks pass.
**Limit:** Declared one-copy scope only; other copies, unrepresented coordinates, unknown boundaries and missing sites remain explicit. No physical orbit quotient, complete molecular graph, covalent seam creation, coordinate materialization, scattering invariance, Phenix/Coot run or Cedar changes. Scientific artifacts stay local.

<a id="e_graph_relabel"></a>
### E_GRAPH_RELABEL — exact_periodic_graph_representative_relabeling

[Evidence contract](topostitch-periodic.md#w49--preview-a-change-of-graph-representatives) at [W49](https://github.com/vecchioni-lab/NASolve/commit/a46c15008f790e86c0194f2ef6d734f6df55f420).
34 graph tests pass, including 14 new regressions that fail against installed W48. Full Willow: 1458 plus 229 subtests. Installed/relocated shared-owner tests: 127. Complete public registered graph and relabel preview reproduce exactly with original paths blocked; selected pairing edges become identity-image edges, loop conjugacy and inverse graph recovery pass. Five entrypoint helps, lean import and Python 3.10 syntax pass.
**Limit:** Exact graph algebra only; no physical orbit or scattering proof, coordinate materialization, chemistry authorization, persistent cut choice or graphical review. Low-level graph binding does not replace the registered source/atom ownership audit. No Phenix/Coot runs or Cedar changes; scientific artifacts stay local.

<a id="e_present_model_orbits"></a>
### E_PRESENT_MODEL_ORBITS — all_present_atom_orbit_observation

[Evidence contract](topostitch-periodic.md#w50--observe-all-present-model-atom-orbits) at [W50](https://github.com/vecchioni-lab/NASolve/commit/19a58a2ee08cb0ed33b18b821b0bab02d61f1ed9).
10 new regressions fail against W49 and pass now; focused graph/image tests 76. Full Willow 1468 plus 229 subtests. Installed/relocated shared-owner tests 155; two public-derived 855-atom source reports reproduce exactly with old paths blocked and the original temporary checkout absent. Both show no present-coordinate orbit coincidences at the recorded tolerance. Five command helps, lean import and Python 3.10 syntax pass.
**Limit:** Present-coordinate observations only, not chemical identity, molecular multiplicity, complete deposited-entry inventory, ASU-cut or scattering qualification. Occupancy/alternate/TER ambiguity stays visible. No filtering or identity merging, native execution or Cedar changes. All scientific inputs/results stay local.

<a id="e_native_stopping_limit"></a>
### E_NATIVE_STOPPING_LIMIT — predeclared_500_iteration_native_controls

[Evidence contract](topostitch-preview.md#w51--native-convergence-ceiling-control) at [W51](https://github.com/vecchioni-lab/NASolve/commit/6ff9eb874bc3f07cd64231f52cf21e3485f657ec).
Two complete Phenix 2.2.1-6174 executions retain FAILED line-search rounding outcomes at358/351 accepted steps. Initial derivative gates pass and both old200-iteration traces reproduce exactly. Source/input bytes preserved. Last accepted coordinate changes beyond200 are below0.000105 Å, but no post-exception endpoint derivative gate or candidate emission occurs.
**Limit:** Negative evidence only; no convergence, scientific acceptance, stopping tolerance relaxation, ordinary refinement or Cedar change. Runtime code remains W50, whose full/installed validation applies; roadmap/doc checks pass. Generated runs/traces stay local.

<a id="e_registered_relabel_preview"></a>
### E_REGISTERED_RELABEL_PREVIEW — registered_source_atom_image_preview

[Evidence contract](topostitch-periodic.md#w52--bind-an-image-preview-to-registered-source-atoms) at [W52](https://github.com/vecchioni-lab/NASolve/commit/9deb105da5c0cf769cdba7046175b6e330f3cf24).
Nine regressions pass; the prior package fails to import the absent module. Full Willow 1477 plus 229 subtests; installed/relocated shared-owner tests178. Public source:36 atoms in2 requested residues,819 exact fixed atoms,38 edge arithmetic checks; legacy graph/relabel/orbit reports reproduce exactly. Installed preview is identical after relocation with original paths blocked. Five command helps, lean import and Python3.10 syntax pass. Subsequent temporary installed Cedar C295 c7414919 plus23 Willow modules passes264 focused owner/API tests and exact public preview replay; no merge, full combined-suite or combined CLI metadata claim.
**Limit:** In-memory whole-residue representative preview only. Missing/ambiguous requested coordinates refuse; other scope/occupancy uncertainty remains. No coordinate serialization, ANISOU transport, native seam restraints, graphical approval, physical/scattering acceptance or Cedar changes. Scientific outputs stay local.

<a id="e_native_precision"></a>
### E_NATIVE_PRECISION — predeclared_failed_trial_precision_observation

[Evidence contract](topostitch-preview.md#w53--measure-precision-at-the-last-accepted-failed-trial-points) at [W53](https://github.com/vecchioni-lab/NASolve/commit/5cecbb513264c2f534db759a5822fa8d36eea444).
Two complete Phenix2.2.1-6174 read-only probes reproduce last accepted target components and gradient norms exactly. Both complete612-variable derivative checks pass unchanged1e-3 bounds at1e-4/1e-5 Angstrom. Eight fixed directions at nine scales retain score quantization; local quadratic decrease estimates6.60e-13/7.31e-13 are below9.095e-13 score ULP. Baselines repeat exactly.
**Limit:** Numerical diagnostic only, not native convergence, geometry acceptance or a new stopping policy. No optimizer/candidate emission/SDK or Cedar edits. Product code unchanged from W52; prior full/installed tests apply. Generated inputs and observations remain local.

<a id="e_failed_endpoint_diagnostic"></a>
### E_FAILED_ENDPOINT_DIAGNOSTIC — last_accepted_failed_trial_observation

[Evidence contract](topostitch-preview.md#w54--audit-last-accepted-points-without-recovering-failed-trials) at [W54](https://github.com/vecchioni-lab/NASolve/commit/6bdc16884bbd9a5c47450d67f3f08743c56e7992).
11 new capability regressions fail against preceding runtime; all33 focused trial/job tests pass. Full Willow1489 plus229 subtests; installed/relocated276,5helps,lean import and3.10syntax. Both complete Phenix2.2.1-6174 controls reproduce W51 traces,accepted history and errors exactly. Nested full/rounded612-variable checks pass; full samples match independentW53. Failed jobs return2, sources remain unchanged.
**Limit:** Additive diagnostic metadata only. Original FAILED/error preserved; no rejected-trial fallback, candidate emission, tolerance change or scientific acceptance. Native observations remain local; no Cedar/runtime SDK change, schema migration or full combined-branch qualification.

<a id="e_representative_scattering"></a>
### E_REPRESENTATIVE_SCATTERING — sampled_complex_scattering_observation

[Evidence contract](topostitch-periodic.md#w55--observe-sampled-scattering-before-and-after-representative-relabeling) at [W55](https://github.com/vecchioni-lab/NASolve/commit/52fb6d471df249546518f70bdb2021794336fa70).
22 synthetic tests; focused107, full1511 plus229 subtests, installed/relocated298,5helps,lean import,3.10syntax and exact public/legacy replay. Public855 atoms,36 transported tensors,343 reflections: Gemmi maximum difference8.24e-7; coordinate-only negative106.36. Independent complete Phenix2.2.1-6174/cctbx direct calculation on115 allowed indices gives3.05e-12 with the same negative control. Source bytes preserved. Temporary installed Cedar C297 fe7e9fd73988fc2ffb5501c3740fd9e06da0b45d plus24 Willow modules passes298 focused owner/API checks and exact public preview/scattering replay; no merge or full combined-suite/CLI metadata claim.
**Limit:** Finite sampled observation only; no acceptance threshold, coordinate serialization, whole-object/multiplicity/scattering proof or chemistry/refinement approval. NCS and unsupported scattering inputs refuse. Initial unsupported centering-absence native output and failed launch evidence retained locally. No SDK/Cedar changes or scientific data committed.

<a id="e_representative_bundle"></a>
### E_REPRESENTATIVE_BUNDLE — immutable_representative_proposal

[Evidence contract](topostitch-periodic.md#w56--freeze-and-replay-an-explicit-representative-proposal) at [W56](https://github.com/vecchioni-lab/NASolve/commit/73642f5fd1309c75b2986659c106f4a53db83d61).
22 new regressions,67focused,full1533 plus229subtests,320installed/relocated,6helps,lean import,3.10syntax. Original inputs absent; exact public855-atom/36-image replay and installed CLI packet. Existing preview/scattering replay unchanged.
**Limit:** New additive schema1 proposal/receipt only; no model, chemical intent edit, GUI review, refinement or checkpoint. Exact algorithm/Gemmi replay required; no silent migration. Scientific artifacts excluded from Git; no Cedar/runtime-native changes.

<a id="e_representative_view"></a>
### E_REPRESENTATIVE_VIEW — read_only_periodic_view

[Evidence contract](topostitch-periodic.md#w57--inspect-periodic-representative-proposals-in-the-shared-viewer) at [W57](https://github.com/vecchioni-lab/NASolve/commit/295482ad78e0959f415a2397a3a384012a29ebee).
11 new regressions; focused40,full1544 plus229subtests,installed/relocated338,6helps,lean import,3.10syntax. Public855 atoms/42nodes/38edges and legacy replay exact. Actual packaged JS runs with DOM/canvas doubles through edge selection/focus, atom inspection, modes, cell and missing anchors.
**Limit:** No rendered-browser or human visual approval, bounded cut alternatives, persistent review, materialized ASU or chemical link. Existing schemas/commands remain compatible. Scientific artifacts local only; no Cedar or native-tool changes.

<a id="e_view_package_boundary"></a>
### E_VIEW_PACKAGE_BOUNDARY — installed_package_compatibility

[Evidence contract](topostitch-periodic.md#w58--qualify-the-installed-viewer-boundary-with-cedar) at [W58](https://github.com/vecchioni-lab/NASolve/commit/fa170e21e33bd6740790072e83524545601fd606).
Missing-asset regression fails before fix; focused41,full1545 plus229subtests,installed/relocated339,6helps. Temporary package union with C299 passes339Willow and162Cedar plus19subtests and exact public replay after original source removal.
**Limit:** Initial unchanged-Cedar metadata omitted the HTML asset:335passed/3failed retained. No merge, combined human-doc/full-suite/native qualification or rendered visual review. Scientific evidence local. Zero-parallelity W34 recipes were not rerun.

<a id="e_explicit_forest"></a>
### E_EXPLICIT_FOREST — explicit_forest_image_proposal

[Evidence contract](topostitch-periodic.md#w59--calculate-representatives-along-explicitly-chosen-links) at [W59](https://github.com/vecchioni-lab/NASolve/commit/1b4d79134331f8777c2a7f3ba53efed5f8cca410).
21forest cases plus typed replay regression; focused78,full1567 plus229subtests,installed/relocated361,6helps. P43/R3/P21/unwrapped/reversed/disconnected/winding and source packet/view controls. Two predeclared public anchors move282/286 atoms and preserve sampled scattering within stated raw differences.
**Limit:** No inferred partner/tree/cut, saved forest edit intent, model, chemistry or graphical approval. Partial public graph is not a full molecular object. No native execution; all scientific data local only.

<a id="e_saved_forest_intent"></a>
### E_SAVED_FOREST_INTENT — saved_forest_proposal_intent

[Evidence contract](topostitch-periodic.md#w60--preserve-selected-link-and-anchor-intent-in-saved-proposals) at [W60](https://github.com/vecchioni-lab/NASolve/commit/f4d27cc06cad0c7d3f1f228a3815b61a72a341fd).
9 new regressions; focused71,full1576 plus229subtests,installed/relocated370,6helps. Both public alternatives reproduce exact prior observations while retaining graph-link/anchor choice; installed forest and legacy commands pass. JS intent display/interactions checked with doubles.
**Limit:** Proposal intent is not human approval; no GUI editing, automatic cut, coordinate writer, chemical seam or native execution. Browser visual review open. Old direct-image packets unchanged; new kind requires compatible reader. Scientific artifacts local only.

<a id="e_failed_endpoint_chemistry"></a>
### E_FAILED_ENDPOINT_CHEMISTRY — failed_endpoint_chemistry_observations

[Evidence contract](topostitch-preview.md#w61--read-only-chemistry-at-failed-last-accepted-points) at [W61](https://github.com/vecchioni-lab/NASolve/commit/27878592c8d06975fa9c8a6dc11272ff5d7ef3c2).
Two complete Phenix2.2.1-6174 fixed-manager controls using frozen Cedar f2345a8. Exact source equality/input preservation and all receipt inventories verified. Both selected/core target effects, scalar geometry, ordinary torsions/planes and8316 native contacts reviewed at full/rounded precision.
**Limit:** Original FAILED outcomes retained. No candidate model, fresh candidate reinterpretation, geometry threshold, optimization, ordinary refinement or scientific acceptance. Zero-weight constant inventory is not a missing positive force. Runtime unchanged; W60 tests/install remain applicable. Scientific data local only.

<a id="e_orbit_permutations"></a>
### E_ORBIT_PERMUTATIONS — exact_labelled_orbit_permutations

[Evidence contract](topostitch-periodic.md#w62--exact-labelled-orbit-permutations-for-a-proposed-cut) at [W62](https://github.com/vecchioni-lab/NASolve/commit/ea27b49bdbb08f4806eb9b200d223050c46e3164).
16 regressions; independent rational checks across65 Sohncke groups; focused47,full1592 plus229subtests,installed/relocated386,6helps,lean/3.10. Both public proposals preserve855 labelled atoms and7695 cell-image incidences; exact replay and old outputs preserved.
**Limit:** No special-position weighting, unique physical atom/molecule identity, tensor serialization, model writer, chemical connection, native execution or graphical approval. Source data and scientific outputs stay local; schema additive.

<a id="e_native_representation_seams"></a>
### E_NATIVE_REPRESENTATION_SEAMS — native_source_link_representation_observation

[Evidence contract](topostitch-periodic.md#w63--show-existing-source-bonds-at-proposed-asu-seams) at [W63](https://github.com/vecchioni-lab/NASolve/commit/23939692f20f16ffaecc0352d4e3060e47f6ed20).
11 regressions; focused52,full1603 plus229subtests,installed/relocated397,six helps. Complete Phenix2.2.1-6174 source capture:855 atoms/956simple/0ASU/38interresidue links. Both explicit public cuts expose two source-native seams outside the declared backbone graph, retaining P/OP1/OP2 and exact-image geometry. Temporary installed C302 composition passes397Willow/238Cedar plus19subtests and exact default-owner native/old replay.
**Limit:** Observation only: source interpretation is not complete intent; existing symmetry bonds/angles/exclusions unqualified. No new bond, atom edit, model, native refinement, graphical approval or scientific acceptance. Scientific artifacts local; original setup refusal preserved.

<a id="e_cut_comparison"></a>
### E_CUT_COMPARISON — explicit_cut_comparison_view

[Evidence contract](topostitch-periodic.md#w64--compare-explicit-cuts-in-one-shared-view) at [W64](https://github.com/vecchioni-lab/NASolve/commit/9375440e401ae04ecfa1b5dcb3611eba7e39013e).
12 regressions; focused42,full1615 plus229subtests. Public explicit alternatives preserve exact W63 scenes and relocate with source paths blocked. Actual JavaScript checks shared camera, repeated cut switching, refreshed seam details, stale selection clearing and legacy controls. Installed/relocated409,six helps,lean/3.10 and exact installed comparison/legacy replay pass.
**Limit:** No automatic alternatives, saved human choice/approval, model or chemistry action. Browser rendering/user review still open. Stale installed-wheel refusal retained; scientific artifacts local only.

<a id="e_cut_preference"></a>
### E_CUT_PREFERENCE — source_bound_cut_preference

[Evidence contract](topostitch-periodic.md#w65--save-and-reopen-a-source-bound-cut-preference) at [W65](https://github.com/vecchioni-lab/NASolve/commit/3993bb3abce5ef64157e08a07658d7698fc4b652).
15 regressions; focused57,full1630 plus229subtests. Actual JavaScript exports all three choices; backend validates those requests after public packet/capture relocation with old paths blocked. Reopened note and legacy interactions pass doubles; old comparison remains exact. Installed/relocated424,six helps,lean/3.10 and exact installed preference/comparison/legacy readback pass. Temporary installed C303 composition passes424Willow/221Cedar plus6subtests and exact default-owner capture/preference/legacy replay.
**Limit:** Preference is caller-supplied evidence, not authenticated human or scientific approval; no model/checkpoint action or separate campaign history. Real browser/download/human review remains open. Scientific artifacts local only.

<a id="e_backbone_intent"></a>
### E_BACKBONE_INTENT — declared_backbone_intent_observation

[Evidence contract](topostitch-periodic.md#w66--observe-declared-backbone-intent-across-a-cut) at [W66](https://github.com/vecchioni-lab/NASolve/commit/d042f586e7ea2427cbfc7d34b3e079a2bafecfca).
18 new regressions; full1648 plus229subtests; installed/relocated442,six helps,lean import,3.10syntax. Exact public and old comparison replay; three JavaScript-exported preferences validate after relocation. Public partial graph has24 declared continuations and0 route seams while the independent native observer retains2 source-native out-of-route seams. Actual viewer logic passes DOM/canvas controls. Temporary installed C303 composition passes442 Willow and221 Cedar tests plus6 subtests, six helps and exact default-owner public/legacy/native/intent replay.
**Limit:** No inferred partner, chemistry change, atom edit, native enforcement or scientific acceptance. Browser URL policy again refused local-file opening; no bypass and no rendered/download/human review claim. Scientific artifacts local only. Scoped installed owner/package compatibility only; no merge or complete combined-suite qualification.

<a id="e_explicit_continuations"></a>
### E_EXPLICIT_CONTINUATIONS — explicit_representation_boundary_partners

[Evidence contract](topostitch-periodic.md#w67--resolve-explicitly-declared-boundary-partners) at [W67](https://github.com/vecchioni-lab/NASolve/commit/baac9850e2a8df086fd6cbe236c5ff31e00930aa).
26 new regressions; full1674 plus229subtests; installed/relocated468,six helps,lean/3.10. Exact old/new public and three JavaScript preference replay after relocation. Two public controls preserve855 proposed coordinates exactly; one of two source-native seams gains declared coverage, other stays outside routes. Temporary installed Cedar a2e73603 composition passes468 Willow/221 Cedar plus6subtests and exact default-owner replay.
**Limit:** No inferred topology, chemistry approval, native enforcement or model materialization. Schema2 requests required for new declarations; old readers refuse. Scientific outputs local only; real browser/download/human review remains open.

<a id="e_seam_angle_lifecycle"></a>
### E_SEAM_ANGLE_LIFECYCLE — source_native_seam_angle_lifecycle_diagnostic

[Evidence contract](topostitch-periodic.md#w68--inspect-source-seam-angles-and-proxy-persistence) at [W68](https://github.com/vecchioni-lab/NASolve/commit/98302b2b901318db9d81f1bc683d7474ac5c716b).
Complete Phenix2.2.1-6174 reconstruction matches the authenticated855-atom context. All1467 live source angle sym_ops/slack inspected. Each cut has8crossing terms/12atoms; energy, rotated gradient and native energies path agree. Finite-difference maxima3.08e-7/3.35e-7. Selection retains operators; native angle/shared-array pickle loses them, changing residual20.3688 to5631.8498 and11.6365 to5458.7742. Frozen inputs and dispatcher match. Follow-up subset/reindexing preserves operators, but an isolated native angular manager omits unit-cell context and returns the same wrong residuals before pickle; generic deepcopy also loses image metadata.
**Limit:** Experimental local scaffold and three setup failures preserved; no public API, optimization, refinement, native activation or Cedar/cctbx patch. Does not establish ordinary refinement uses pickle. Complete terms/exclusions and supported lifecycle remain unqualified; code validation remains W67.

<a id="e_virtual_cedar_integration"></a>
### E_VIRTUAL_CEDAR_INTEGRATION — installed_virtual_merge_compatibility

[Evidence contract](topostitch-periodic.md#w69--audit-the-virtual-willowcedar-integration) at [W69](https://github.com/vecchioni-lab/NASolve/commit/6cfe42e967fb7680e5596a112d126d69c8622689).
Virtual Willow6cfe42e9/Cedar a2e73603 tree has0source conflicts and7documentation conflicts. Runtime equals W67 composition except the existing11-line autorefine final-PDB RMSD fallback. Installed relocated combined autorefine/refinement runtime/parallelity controls pass76 tests plus16 subtests; six helps pass.
**Limit:** No actual merge/ref change or conflict resolution; no full combined-suite, native execution or scientific qualification. Shared parser gap audited only. All generated evidence local.

<a id="e_graph_description"></a>
### E_GRAPH_DESCRIPTION — read_only_registered_graph_cli

[Evidence contract](topostitch-periodic.md#w70--describe-the-registered-graph-before-choosing-a-cut) at [W70](https://github.com/vecchioni-lab/NASolve/commit/01069fe01e005bb5e53a4d29ad8bc3dd8c59b31a).
14 added cases; focused115; full1688 plus229subtests; installed/relocated482,six helps,lean import,3.10syntax and exact old/new public replay. Source-bound graph IDs/hash and optional request MATCH/MISMATCH are read-only; stale builder rejection remains. Current Cedar dca8ee82 installed virtual composition passes558 plus16subtests, six helps and exact default-owner native/packet/graph replay.
**Limit:** Graph description is not cut selection/geometry validation or approval; no request rebinding, new registry or model/chemistry edit. Initial sandboxed full run had5 process-permission failures; unfiltered permission-enabled rerun passed. Seven documentation conflicts remain; no real merge/full combined-suite/native execution. Scientific evidence local.

<a id="e_angle_snapshot"></a>
### E_ANGLE_SNAPSHOT — native_angle_snapshot_reconstruction

[Evidence contract](topostitch-periodic.md#w71--reconstruct-image-bearing-angle-diagnostics-explicitly) at [W71](https://github.com/vecchioni-lab/NASolve/commit/0e8e62986158f8b4373506c5ea34baece223621f).
Checked complete live angle records preserve operators/slack/scalars and explicitly reconstruct private proxies with unit-cell evaluation. Phenix 2.2.1-6174 synthetic and two 1467-angle public cuts pass JSON/deepcopy/pickle and fresh installed-interpreter reload; source energy/rotated gradients and directional derivatives agree. Full Willow 1715 +229 subtests; installed509; virtual Cedar dca8ee82 composition585 +16 subtests, six helps and exact old/new default-owner replay.
**Limit:** Read-only numerical family observer, not an additive correction, manager patch or refinement integration. Raw native pickle/cell-omission negative controls remain failures. Complete seam terms/exclusions, supported lifecycle and physical identity remain open. Scientific artifacts local; seven doc conflicts and no actual merge/full combined suite.

<a id="e_reference_frame_geometry"></a>
### E_REFERENCE_FRAME_GEOMETRY — complete_native_reference_frame_diagnostic

[Evidence contract](topostitch-periodic.md#w72--evaluate-complete-geometry-in-a-retained-reference-frame) at [W72](https://github.com/vecchioni-lab/NASolve/commit/0e8e62986158f8b4373506c5ea34baece223621f).
Two cuts cross2 bonds/8 angles/6 torsions. Complete Phenix2.2.1-6174 source-frame objective/gradient transport agrees through perturbations and forced neighbor rebuilds with changed membership. Actual mmtbx energy entry passes12 gradient/normalization/shared-buffer cases; source definitions unchanged.
**Limit:** Local diagnostic facade only; identity selection demonstrably drops mapping. No installed/runtime change, ordinary refinement, ADP/NCS/rebuild qualification, missing-link repair, materialization or diffraction improvement. W71 remains code/test baseline; scientific evidence local.

<a id="e_reference_frame_binding"></a>
### E_REFERENCE_FRAME_BINDING — complete_frame_binding_and_native_reindex_diagnostic

[Evidence contract](topostitch-periodic.md#w73--retain-complete-frame-bindings-through-explicit-reindexing) at [W73](https://github.com/vecchioni-lab/NASolve/commit/c4add34c3cdee0582e50efbf9f104e6b63de7698).
Immutable ReferenceFrame retains complete source labels/images/context and full permutations.12 new regressions; focused113; full1727 +229; installed521. Actual local mmtbx facade passes36 identity/reverse/cyclic entry cases and refuses partial/duplicate selection and cell drift before evaluation. Installed fresh-native reload survives relocation. Virtual Cedar393aea60 composition640 +16 passes including43 new Cedar reference tests.
**Limit:** Caller authenticates/recomputes context and verifies crystal operations; numerical matrices are not standalone crystallographic proof. No native selection hook, subset/rebuild/ADP/NCS support, ordinary refinement, model materialization or complete scientific acceptance. Seven doc conflicts; no actual merge/full combined suite. Generated science local.

<a id="e_joint_frame_target"></a>
### E_JOINT_FRAME_TARGET — native_synthetic_joint_target_and_model_boundary_diagnostic

[Evidence contract](topostitch-periodic.md#w74--check-diffraction-agreement-and-deeper-model-boundaries) at [W74](https://github.com/vecchioni-lab/NASolve/commit/c4add34c3cdee0582e50efbf9f104e6b63de7698).
Phenix2.2.1-6174 direct synthetic1008-reflection target with855 transported anisotropic tensors preserves Fcalc, target, work/test R and rotated gradients across both cuts. Joint geometry/data directional derivatives pass. Actual model energy entry matches; identity selection/deep_copy explicitly refuse the missing pair_proxies protocol.
**Limit:** First isotropic-only guard failure and omitted-tensor negative control retained. No experimental reflection/Free-R changes, ADP refinement, serialization, optimization or ordinary refinement. Partial selections, model-copy/pair-table reporting, ADP/NCS/callback/rebuild protocols remain open. W73 runtime/test baseline unchanged; science local.

<a id="e_native_consumer_protocol"></a>
### E_NATIVE_CONSUMER_PROTOCOL — stock_source_only_native_consumer_observation

[Evidence contract](topostitch-periodic.md#w75--observe-stock-native-consumers-before-choosing-an-integration-hook) at [W75](https://github.com/vecchioni-lab/NASolve/commit/c4add34c3cdee0582e50efbf9f104e6b63de7698).
Stock Phenix 2.2.1-6174 source-only synthetic dry-run and one individual_sites cycle complete. Call/state tracing identifies copies, pair tables, geometry L-BFGS, weight-shaking dynamics, statistics and mmCIF link exports beyond the model energy entry. Matched unprofiled and caller-aware runs preserve saved coordinate/tensor/cell records and .geo bytes.
**Limit:** Five-module Python-call inventory is a lower bound, not a complete native protocol or ordinary recut-refinement qualification. Disabled ADP/NCS entries are distinguished from active calculations. No adapter, source chemistry change, experimental input or scientific adoption. W73 runtime and full/install/composition checks unchanged; generated outputs and initial setup failures local.

<a id="e_representative_packing"></a>
### E_REPRESENTATIVE_PACKING — captured_native_contact_representation

[Evidence contract](topostitch-periodic.md#w76--represent-captured-native-contacts-in-chosen-crystal-images) at [W76](https://github.com/vecchioni-lab/NASolve/commit/4ef71008f1a654816bde10ff24f334ab8bb720f2).
Exact g_i h g_j^-1 contact operations preserve source directed rows, weights/multiplicity and distances. Focused118 and installed/relocated564 pass; 22 new packing controls. Authenticated saved Phenix2.2.1-6174 replay preserves8305 directed rows in each cut, max distance error1.69e-14 Angstrom.
**Limit:** Read-only captured-coordinate report, not native pair-table reconstruction, new neighbors/exclusions, physical identity or refinement support. W77 final full1756 +229 includes the finite-output guard; generated reports stay local and Cedar owns authentication.

<a id="e_preview_packing_binding"></a>
### E_PREVIEW_PACKING_BINDING — saved_preview_authenticated_native_contact_binding

[Evidence contract](topostitch-periodic.md#w77--bind-contact-reports-to-immutable-saved-previews) at [W77](https://github.com/vecchioni-lab/NASolve/commit/78ecdc54c28775364e1e9cf3641bdd208f2ffe3c).
Shared immutable native-preview context preserves old link observations and binds complete native order, cell, source/proposed points and receipt bytes to W76 packing.7 new regressions; focused167; full1756 +229; installed/relocated571. Both saved cuts exactly reproduce W76 packing reports, preserving8305 rows each; proposed-coordinate error<=1.43e-14 Angstrom.
**Limit:** Read-only saved evidence, not fresh native execution, native table reconstruction, model copying, live neighbor policy, output serialization or refinement. Existing CLI/view defaults and packet formats unchanged; source/capture APIs remain Cedar-owned; science local.

<a id="e_native_source_copy"></a>
### E_NATIVE_SOURCE_COPY — source_native_copy_policy_and_installed_composition_diagnostic

[Evidence contract](topostitch-periodic.md#w78--distinguish-source-manager-copying-from-policy-preservation) at [W78](https://github.com/vecchioni-lab/NASolve/commit/78ecdc54c28775364e1e9cf3641bdd208f2ffe3c).
Phenix2.2.1-6174 source identity geometry/model selection and model.deep_copy preserve target/gradients at three coordinate controls. Generic geometry deepcopy retains8305 rows but loses1115.631 nonbonded residual; isolated parameter-object control reproduces dropped tables with scalar preservation. Current Cedar794e0d7b installed virtual composition passes782 +16, six helps and exact old/new plus W77 packing replay.
**Limit:** Source-only diagnostics; inspected proxy inventory is not a complete policy fingerprint. Successful identity selection shares nonbonded parameters. No recut copy/ordinary refinement, SDK/runtime change or complete exclusion qualification. Initial failure preserved; science local. Seven doc conflicts, no actual merge/full combined suite. W77 runtime full1756 +229 and installed571 unchanged.

<a id="e_native_report_frames"></a>
### E_NATIVE_REPORT_FRAMES — native_statistics_and_source_geo_frame_diagnostic

[Evidence contract](topostitch-periodic.md#w79--keep-outlier-queries-in-the-same-frame-as-the-energy) at [W79](https://github.com/vecchioni-lab/NASolve/commit/78ecdc54c28775364e1e9cf3641bdd208f2ffe3c).
Actual Phenix2.2.1-6174 statistics retain scalar geometry but lose/substitute torsion-outlier quartets under an energy-only representative facade. Explicit callback coordinate remapping restores all measured source lists and scalar statistics within3.55e-11 across two cuts/two coordinate controls. Source-frame geo semantic comparisons agree after explicit +/-180 ideal display and directed-record ordering treatment.
**Limit:** Local diagnostic only; no runtime hook, arbitrary reorder, representative export or ordinary refinement. Raw geo bytes differ and cached contact counts are not forced-rebuild evidence. Optional-Gemmi setup failure retained. Existing W77/W78 full/install/composition validation unchanged; science local.

<a id="e_bound_tensor_transport"></a>
### E_BOUND_TENSOR_TRANSPORT — bound_Cartesian_tensor_transport_and_installed_native_scattering

[Evidence contract](topostitch-periodic.md#w80--bind-cartesian-displacement-tensors-to-the-coordinate-frame) at [W80](https://github.com/vecchioni-lab/NASolve/commit/cc9fe96d456f9c3fbbf819e9afe7541f03aec361).
Shared Cartesian R U R^T and complete ReferenceFrame forward/inverse tensor transport retain labels/context/full permutation; existing preview ANISOU writer reuses rotation.13 fail-before regressions; focused184; full1769 +229; installed/relocated668. Installed Phenix2.2.1-6174:855 tensors,2cuts×3orders,1008 Fcalc values maxerror4.43e-11; independent native fractional tensor comparison and omitted-rotation negative control pass.
**Limit:** Arithmetic and complete in-memory diagnostic only; caller owns fractional conversion, ADP presence/flags and physical validation. No new writer/schema, ADP optimization, experimental data, model materialization or ordinary recut refinement. Scientific evidence local; P03/P04 remain partial.

<a id="e_combined_full_audit"></a>
### E_COMBINED_FULL_AUDIT — installed_combined_audit_with_explicit_limitations

[Evidence contract](topostitch-periodic.md#w81--audit-the-combined-installation-and-narrow-the-pine-boundary) at [W81](https://github.com/vecchioni-lab/NASolve/commit/cc9fe96d456f9c3fbbf819e9afe7541f03aec361).
Frozen Willow2a76967c + Cedar dc82aee1 full installed virtual audit:4failed,11109passed+284subtests. Two source-test assumptions and two default historical-reader resource failures diagnosed. Affected source modules90+20pass; explicit historical runtime-source installed C62/C63 replay passes with originals/processes blocked. Exact old/new graph/native-link/packing replay and six helps pass. Eight separate installed Phenix2.2.1-6174 cross-setting Fcalc/tensor cases pass.
**Limit:** Default installed canonical-frame resource gap remains Cedar-owned. Original full failures retained; no full combined rerun or green full claim. C323/W82 excluded from pin; seven documentation conflicts and no actual merge. No native workflow activation, writer, physical repair or recut-refinement qualification. Later C325/W84 repairs and verifies the default reader at a new pin; this original full result remains unchanged.

<a id="e_saved_frame_binding"></a>
### E_SAVED_FRAME_BINDING — replayed_preview_to_complete_numerical_reference_frame

[Evidence contract](topostitch-periodic.md#w82--bind-numerical-frames-to-immutable-saved-previews) at [W82](https://github.com/vecchioni-lab/NASolve/commit/e570d15f308ec46a0b2bc6f62c43c3346e17abb5).
Exactly pinned immutable preview compiles complete identity/image frame including unchanged context.12 fail-before regressions; focused99; full1781 +229; installed/relocated680; six helps/lean imports/Python3.10 syntax. Both855-atom old/new packets reproduce exactly in three orders with original paths blocked.
**Limit:** Receipt context is preview identity, not native policy/checkpoint lineage. No writer, changed-child rebind, edit import, chemistry/refinement activation or new packet schema. Physical/scattering and P02/P03/P04 gates remain. W81 combined full build predates this runtime and retains the installed historical-reader limitation.

<a id="e_special_position_scattering"></a>
### E_SPECIAL_POSITION_SCATTERING — native_fresh_symmetry_table_scattering_preservation

[Evidence contract](topostitch-periodic.md#w83--preserve-the-labelled-scattering-object-at-special-positions) at [W83](https://github.com/vecchioni-lab/NASolve/commit/e570d15f308ec46a0b2bc6f62c43c3346e17abb5).
Installed Phenix2.2.1-6174 complete synthetic C2/R3:H/P4 diagnostic:five mixed-ADP/partial/zero-occupancy scatterers, coincident separately labelled special-position atoms, three orders. Nine cases preserve native multiplicity/weights/flags and Fcalc<=7.62e-13 with freshly reconstructed target symmetry tables. Dropped-label, omitted-tensor and overwritten-occupancy controls fail strongly; source unchanged.
**Limit:** Full-precision in-memory supplied-scattering-object preservation only; no source physical/chemical validity, unique molecular identity, classification-tolerance boundary, serialization, refinement or writer. Source runtime/schema unchanged; W82full/install baseline. P02/P03/P04 remain partial; science stays local.

<a id="e_c325_installed_composition"></a>
### E_C325_INSTALLED_COMPOSITION — focused_installed_virtual_composition_after_C325

[Evidence contract](topostitch-periodic.md#w84--verify-the-repaired-installed-composition) at [W84](https://github.com/vecchioni-lab/NASolve/commit/e570d15f308ec46a0b2bc6f62c43c3346e17abb5).
Willow29723067dff6e3ad12bac5dd15e8a51e46105091 plus Cedar cad829a60a6ecc97643e220d4f5d16496bca39e6, resolved virtual tree b61a58636501a86b6aef4d969d5baf9f74eb9ce5: 873 tests and16 subtests pass in a fresh installation with original source path absent. Exactly28 TopoStitch modules plus seven shared/Cedar modules, six entrypoint helps, saved old/new graph/native-link/packing/frame replay and both packaged resources checked. C325 repairs default historical readers.
**Limit:** No full combined rerun or native execution; original W81 failures remain recorded. Zero source conflicts, seven documentation conflicts and one package-data conflict resolved only in the virtual tree by retaining both HTML and replay PDB resources. No actual branch merge, runtime/schema changes, source writer or refinement qualification.

<a id="e_coarse_native_derivatives"></a>
### E_COARSE_NATIVE_DERIVATIVES — local_coarse_motion_native_derivatives_and_forced_contact_rebuild

[Evidence contract](topostitch-periodic.md#w85--check-coarse-motion-derivatives-against-native-geometry) at [W85](https://github.com/vecchioni-lab/NASolve/commit/e570d15f308ec46a0b2bc6f62c43c3346e17abb5).
Complete Phenix2.2.1-6174 local diagnostic reuses authenticated W38/W41 source,204-atom mask,14-pair recipe and existing NativeMaskedObjective.60 independent motion controls pass. Five declared six-parameter controls, two finite-difference steps, cached and forced-reset evaluations:270 native objective calls, max derivative discrepancy9.98e-7 below predeclared1e-3. Cached/rebuilt energy and Cartesian gradients match exactly; changed directed buffered rows have zero repulsion residual and common multiplicities are unchanged.
**Limit:** Local probe only, no installed coarse optimizer, new runtime/schema, model output, density or refinement. Maximum tested physical displacement0.064 Angstrom; fixed taper and one window do not qualify large bending/window expansion. A lower total repulsion still worsens48 individual directed overlaps in one control. The complete live nonbonded/exclusion guard remains open, separate from CedarQ06 refinement chemistry; source chemistry and original failed/capped optimizers remain unaccepted.

<a id="e_bounded_native_motion"></a>
### E_BOUNDED_NATIVE_MOTION — installed_bounded_tapered_motion_and_native_chain_rule

[Evidence contract](topostitch-periodic.md#w86--expose-bounded-tapered-motion-through-the-existing-native-objective) at [W86](https://github.com/vecchioni-lab/NASolve/commit/82ac2b3f695fe81bdb09b4347d2f6e6b0adfd782).
Immutable TaperedMotion reuses preview rotation and exact CoordinateMask bounds/order; NativeMaskedObjective.evaluate_motion preserves native/pair/tether target and Cartesian gradient, adding six physical-unit derivatives.21 fail-before controls; focused156; full1802+229; installed/relocated712; six helps, lean imports, Python3.10 syntax and exact saved replay. Complete Phenix2.2.1-6174 installed replay: five controls,270 calls, two derivative steps and forced contact rebuilds pass; W85 targets/gradients reproduce within9.1e-13/5.8e-13.
**Limit:** No optimizer/CLI/packet schema/model writer/tensor/scattering changes or physical acceptance. Caller owns weight/pivot provenance; current 3N optimizer protocol is unchanged. Full live nonbonded/exclusion policy remains Cedar-owned. Sandbox process-list failures and a host reviewer import correction are retained; no native rerun, actual branch merge or full combined-suite claim.

<a id="e_matched_coarse_trials"></a>
### E_MATCHED_COARSE_TRIALS — complete_native_matched_coarse_failure_observations

[Evidence contract](topostitch-periodic.md#w87--compare-matched-six-variable-placements-without-promoting-failures) at [W87](https://github.com/vecchioni-lab/NASolve/commit/82ac2b3f695fe81bdb09b4347d2f6e6b0adfd782).
Phenix2.2.1-6174 paired/core-only trials both FAILED rounding after11/10 accepted steps; exact callback replay and full/rounded Cartesian derivative checks pass. Common14-recipe observers complete: selected-pair target -7.122/-5.318, nonbonded1077.722→1055.746/1059.585, retained pairs invariant, motions .0538/.0444 Angstrom. Individual packing/AT component regressions retained with severity, not count-based rejection.
**Limit:** No success endpoint, candidate, refinement, scientific acceptance, runtime/schema changes or new full-suite run. Host/native arithmetic mismatch preserved and resolved through exact same-interpreter replay; the live-policy guard remains open, separate from CedarQ06 refinement chemistry. Geometry-only observations do not close S04/S05.

<a id="e_saved_bend_motion"></a>
### E_SAVED_BEND_MOTION — source_bound_saved_preview_motion

[Evidence contract](topostitch-periodic.md#w88--compile-source-bound-motions-from-saved-bend-previews) at [W88](https://github.com/vecchioni-lab/NASolve/commit/109ee1f8e6a61f466b1c4d2659ed0c80f2c25e5f).
Pinned preview replay compiles exact source-order mask, registered pair weights and pivot; full-precision bound/exact coordinate fields/input snapshots checked. Native view rejects changed source bytes.19 fail-before,111 focused,1821 full+229 subtests,731 installed/relocated,6 helps,lean imports,Python3.10 syntax and public saved motion/frame replay pass.
**Limit:** No schema migration, optimizer, writer, tensor transport or native policy change. Existing numerical callers remain supported. Conservatively rejects unrounded bound or exact-serialization mismatch; other parameters need fresh audits. No native rerun or actual branch merge; W87 remains FAILED.

<a id="e_coarse_resolution"></a>
### E_COARSE_RESOLUTION — native_read_only_coarse_resolution_observation

[Evidence contract](topostitch-periodic.md#w89--separate-coarse-step-resolution-from-atomic-cleanup) at [W89](https://github.com/vecchioni-lab/NASolve/commit/82ac2b3f695fe81bdb09b4347d2f6e6b0adfd782).
Two240-call Phenix2.2.1-6174 probes exactly replay W87 points/gradients and rebuilt contexts. Stable positive local six-variable Hessians; estimated additional motions8.05e-9/2.70e-8 Angstrom and decreases .52/3.80 scoreULPs. Actual sampled scores rise4/6ULPs while coarse gradients drop~1e-10.
**Limit:** OriginalW86/C325 pins, no optimizer/restart/relaxed tolerance/new candidate/current-combined qualification. Supports numerical-resolution explanation, not convergence or atomic geometry. W87 remains FAILED; no new source tests for evidence-only update.

<a id="e_atomic_diagnostic_start"></a>
### E_ATOMIC_DIAGNOSTIC_START — explicit_original_source_atomic_initialization

[Evidence contract](topostitch-periodic.md#w90--add-explicit-diagnostic-starts-to-the-existing-atomic-trial) at [W90](https://github.com/vecchioni-lab/NASolve/commit/5965d8588984c6991f587bdaec049639264d03e4).
Existing atomic trial accepts frozen explicit mask displacements, records diagnostic initialization and audits that start without rebasing source/tether or modifying stopping/failure policy. Remaining-budget preflight now includes prior calls.14 fail-before,75 focused,1835 full+229 subtests,745 installed/relocated,6 helps,lean import,syntax and saved replay pass.
**Limit:** Additive low-level API and optional initialization observation only; no CLI/candidate/writer/campaign promotion or native-policy change. Caller authenticates parent/failure provenance. W91 matched native validation pending; no actual branch merge.

<a id="e_matched_atomic_starts"></a>
### E_MATCHED_ATOMIC_STARTS — complete_native_matched_atomic_initialization

[Evidence contract](topostitch-periodic.md#w91--compare-cold-and-explicitly-coarse-seeded-atomic-cleanup) at [W91](https://github.com/vecchioni-lab/NASolve/commit/5965d8588984c6991f587bdaec049639264d03e4).
Two complete Phenix2.2.1-6174 trials use installedW90 and pinnedC325 owners. Cold/seeded FAILED rounding at358/363 accepted steps,390/401 optimizercalls; both failed-point full/rounded derivatives pass. Common-recipe observers complete. Max endpoint difference2.65e-7 Angstrom; all855 rounded triplets identical; no demonstrated seed benefit. Active bond/angle nominal>=3 counts9/14→0, boundary angle1→0; packing severity retained.
**Limit:** No parent failure promotion, numerical/scientific acceptance, model/checkpoint/refinement or default change. One small coarse polish is not large-shape qualification. Live-policy mutation guard is distinct from CedarQ06 chemistry survival. Evidence-only update; W90 software checks retained.

<a id="e_live_nonbonded_contract"></a>
### E_LIVE_NONBONDED_CONTRACT — proposed_shared_live_native_policy_contract

[Evidence contract](topostitch-periodic.md#w92--shared-live-nonbonded-policy-contract-qualification-pending) at [W92](https://github.com/vecchioni-lab/NASolve/commit/5965d8588984c6991f587bdaec049639264d03e4).
Cedar owner/Willow consumer contract records full supported parameter/assignment/exclusion/symmetry and invocation scope, cache-state separation, unchanged defaults and mandatory equal-energy hidden-mutation controls.
**Limit:** Historical W92 contract/C330 preparation; W96 direct and W97 explicit captured-diagnostic consumers now qualify with C331. Automatic adoption and scientific/chemistry gates remain open; Q06 separate.

<a id="e_blunt_asym_plan"></a>
### E_BLUNT_ASYM_PLAN — requirements_and_read_only_inventory

[Evidence contract](topostitch.md#designed-blunt-contacts-and-single-base-stacking-w93-planned) at [W93](https://github.com/vecchioni-lab/NASolve/commit/5965d8588984c6991f587bdaec049639264d03e4).
Paper/local SI inspected; 9PGR single-base stacking and 7U3O molecular-axis orientation controls distinguished from covalent closure and representative recuts. Three private dataset triplets inventoried locally, two top-level model sources present. Three matched sequence-labelled orientation siblings and uncertain outcomes specified in campaign-model-roadmap.md.
**Limit:** Design only: no CLI, runtime schema, guard, benchmark solve, operator rederivation or scientific adoption. Copy/motif and selected sequence mapping must be bound before execution; user confirms missing third local AlphaFold model is not a gate. Local SI not verified identical to publisher supplement; private paths/hashes/inputs excluded from Git.

<a id="e_pivot_rotation"></a>
### E_PIVOT_ROTATION — software_regression_and_installation

[Evidence contract](topostitch-preview.md#w94-validation--2026-11-16) at [W94](https://github.com/vecchioni-lab/NASolve/commit/eb8e5d6ed55a75ce33863c1fc4e6f37a95d23465).
Existing CartesianImage gains checked R(x-p)+p+t construction, reused for preview ANISOU without changing centered coordinate rounding. Nine fail-before cases; 139 focused, 1844 full plus 229 subtests, 139 installed/relocated tests, six CLI helps and pip check pass. Source/installed module bytes match; Python 3.10 syntax passes. PostMR/first-refinement-only orientation plan corrected, no re-MR; missing third local AlphaFold model is optional follow-up.
**Limit:** Numerical transform only; no axis inference, placement authorization, new schema, three-sibling campaign implementation, native Phenix/Coot execution or scientific acceptance. First install harness omitted relative-import test helpers; complete relocated test package passes against the unchanged fresh wheel. Shared Cedar live-policy consumer remains gated; no Cedar edits or combined-build qualification. Generated test/build artifacts stay local.

<a id="e_guard_integration_prep"></a>
### E_GUARD_INTEGRATION_PREP — implementation_boundary_review

[Evidence contract](topostitch-periodic.md#w95--prepare-the-qualified-guard-consumer) at [W95](https://github.com/vecchioni-lab/NASolve/commit/eb8e5d6ed55a75ce33863c1fc4e6f37a95d23465).
Reviewed actual NativeMaskedObjective and Cedar correction/static-signature paths. Plan checks before pair_proxies can rebuild, same flags/options on the real energy call, immutable primitive baseline, preserved failures, opt-in provenance and installed profile/resource closure. Direct consumer and later captured-worker adoption are separate acceptance steps.
**Limit:** Documentation only. C331 implementation is under Rowan qualification; uncommitted source/profile are not pinned dependencies. No Willow guard, new runtime/schema, native execution, scientific closure or automatic campaign adoption. W94 full/install validation remains current.

<a id="e_live_policy_consumer"></a>
### E_LIVE_POLICY_CONSUMER — software_and_bounded_native_qualification

[Evidence contract](topostitch-periodic.md#w96--optional-direct-live-policy-consumer) at [W96](https://github.com/vecchioni-lab/NASolve/commit/c6549408137f83b431f8519480702656bf9183c6).
Optional NativeMaskedObjective owner/expected-snapshot binding checks construction/static/energy boundaries, freezes caller data and records opt-in provenance. Nine fail-before cases; 84 focused, 1853 full plus 229 subtests, 84 fresh-wheel tests and six CLI helps pass. Eight complete Phenix 2.2.1-6174 source and installed-composition checks pass, including real construction, exact guarded/unguarded native values/gradients across movement/reset, full six-variable derivatives and hidden/mid-call mutation refusals.
**Limit:** Direct explicit consumer only. Synthetic three-atom native manager with zero additive-pair control; no canonical DNA/packing/physical-gap/diffraction acceptance. Captured worker, CLI and campaign defaults unchanged. No Cedar merge or full merged-branch regression. First installed-native harness mixed Python 3.12 dependencies with Phenix 3.11 and failed; corrected pure-Python wheel staging passes with native dependencies. Sequential checks do not prove concurrent/transient mutation protection.

<a id="e_guarded_captured_worker"></a>
### E_GUARDED_CAPTURED_WORKER — worker_software_native_and_installed_relocation_qualification

[Evidence contract](topostitch-periodic.md#w97--explicit-guarded-captured-diagnostics) at [W97](https://github.com/vecchioni-lab/NASolve/commit/1d6008791c730cc576d21fb7f7872f5c1eb36466).
Explicit boolean guard_live_policy on run_captured_objective stages C331 guard/profile with source hashes, freezes model/capture-bound fresh baseline only after reconstructed-context comparison, and verifies child identity/digest/binding before accepting success. Legacy worker and default metadata unchanged. Ten fail-before cases;84 focused,1864 full+229 subtests,84 fresh-wheel tests,six CLI helps,pip check pass. Complete Phenix 2.2.1-6174 capture and guarded/unguarded read-only workers on855 atoms/204 movable/14 pair recipes match exactly. Installed guarded worker after original input/capture paths are removed reproduces values,gradients,binding and anchored checksum references.
**Limit:** Explicit installed/developer Cedar route on the pinned native profile only, not a full merged build or universal portability. Fresh baseline does not authenticate unknown historical policy fields. No CLI/campaign-default activation, optimization, edited model, refinement or scientific acceptance. Long guarded trajectories, endpoint combinations and displaced/bent DNA/density qualification remain open. Scientific payload stays local.

<a id="e_captured_diagnostic_start"></a>
### E_CAPTURED_DIAGNOSTIC_START — captured_explicit_start_interface_and_displaced_recovery_diagnostic

[Evidence contract](topostitch-periodic.md#w98--declared-starts-through-captured-native-trials) at [W98](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Twelve fail-before cases; 96 focused, 1,876 full plus 229 subtests, 96 installed tests, six CLI help checks, pip check and Python 3.10 syntax pass. The frozen 3N start matches complete mask/radial bounds before allocation and reaches the unchanged W90 trial. Complete installed Phenix 2.2.1-6174 guarded controls with 41 atoms/123 variables at 25 and 300 iterations pass initial/full/rounded derivatives and baseline/source checks; all retain NOT_CONVERGED_LIMIT. Extended RMS from reference is 0.065399/0.064062 Angstrom with/without pair forces, from 1.150583. Three guarded endpoint observers pass consistency; the changing core pair penalty goes from 14.9391 to 10.6100/21.1327, but individual contacts, packing and torsions retain trade-offs and environment REVIEW. The full-window attempt was interrupted without a verdict; its original OWNERSHIP_ERROR is retained and process-group absence was independently verified.
**Limit:** The original 0.1 Angstrom tether biases toward the known source. No selected sticky-end change, full-window/broad recovery, convergence, density/refinement, Coot check, adoption or merged-build claim. PDB rounding alters stationarity despite passing derivatives. Scientific data remain local; the archive is forensic, not autonomous portable execution. Profile instrumentation and observed approximately 0.28 s/evaluation wall-rate are distinct; no guard optimization, new CLI/dependency or schema version.

<a id="e_full_window_native_control"></a>
### E_FULL_WINDOW_NATIVE_CONTROL — complete_full_window_native_control_and_endpoint_audit

[Evidence contract](topostitch-periodic.md#w99--complete-full-window-native-bend-controls) at [W99](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Both predeclared installed Phenix 2.2.1-6174 204-atom/612-variable controls pass initial/full/rounded derivatives and guards; initial components/points match. Both remain NOT_CONVERGED_LIMIT at 300 iterations, with 7661/7663 total evaluations. RMS from original source 0.074182/0.058718 A from 0.917496. Three common guarded endpoint observers pass; scalar affected screens improve, both selected contacts and core total improve with pair forces, but individual packing/torsion regressions persist.
**Limit:** Original-source 0.1 A tether favors known-reference recovery. PDB rounding changes stationarity; no convergence, broad or blind recovery, chemical acceptance, end closure, density/R statistics, adoption or merged-build qualification.

<a id="e_c338_installed_composition"></a>
### E_C338_INSTALLED_COMPOSITION — focused_installed_virtual_composition_with_C338

[Evidence contract](topostitch-periodic.md#installed-c338-compatibility-during-w100) at [W100](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Exact Willow06323002 plus Cedar80c10e2c virtual tree685811d0: 1062 tests +22 subtests in82.65s, exactly28 TopoStitch and11 shared modules, six CLI helps and saved old/new graph/frame/default-owner native-link/packing replay. Original build path absent; replay originals blocked. Viewer/replay package resources and legacy-v2 reader source pins verified.
**Limit:** No actual merge, full combined suite, native combined refinement or scientific acceptance. Zero source conflicts, seven documentation conflicts and one package-data union resolved only temporarily. Retain scheduling refusal and incorrect local packaged-v2 assertion; corrected read-only validation needs no product change. C340 not included; W100 native trials completed separately, pinned to C331; no ordinary combined refinement is implied.

<a id="e_source_displaced_native"></a>
### E_SOURCE_DISPLACED_NATIVE — complete_actual_input_tether_controls

[Evidence contract](topostitch-periodic.md#w100--source-displaced-controls) at [W100](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Three complete installed Phenix2.2.1-6174 source controls and common full-recipe observers pass all initial/full/rounded derivatives and input/policy guards. Matched displaced initial points/components are exact. Paired/unpaired reference RMS0.698233/0.942609 A from0.917427; raw pair333.793/1292.302 from835.308. Reference control itself moves0.421001 A. Affected230 bonds/356 angles fall below nominal3;39 chiral signs remain. Individual packing/torsion/plane tradeoffs persist.
**Limit:** All300-iteration NOT_CONVERGED_LIMIT; no stationary solution, blind repair, physical end closure, density/R statistics, adoption or ordinary-refinement qualification. Actual-input tethers differ across source models; do not rank their total objectives. Reference source is already native geometry REVIEW. ADPs stay unchanged.

<a id="e_pair_kernel_composition"></a>
### E_PAIR_KERNEL_COMPOSITION — native_pair_kernel_composition_microprobe

[Evidence contract](topostitch-periodic.md#w101--pair-kernel-composition-before-ordinary-refinement) at [W101](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Two exact W100 source recipes × raw/global-Cedar-corrected kernel contexts:4 cases each20/20 directions,162 evaluations and unchanged context/repeat. Baseline targets/gradients exactly equal; existing subtraction/replacement is idempotent here, so no fix needed. Complete owned Phenix2.2.1-6174 execution,18.04s,600s cap; native profile verified; original binding restored; inputs/software fixed.
**Limit:** Pair arithmetic only, not ordinary manager attachment/rebuild, combined normalization/exclusions, native full refinement or scientific acceptance. Retain initial Python3.12→3.11 NumPy ABI launcher failure; V2 package-only import isolation and old-process absence check do not change numerical policy. No runtime/schema change.

<a id="e_pair_model_entry"></a>
### E_PAIR_MODEL_ENTRY — native_actual_model_entry_diagnostic

[Evidence contract](topostitch-periodic.md#w102--complete-pair-arithmetic-through-actual-model-entry) at [W102](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Two sources × original/select-all actual model managers × native-only/pair-active objectives: eight cases each20/20 directions and162 evaluations, unchanged context and baseline repeat. Zero-valued callback leaves target/all gradients exact. Pair residual/forces share native normalization without increasing count; counts11389healthy/11263displaced. Twelve unsupported-setting controls reject. Complete owned Phenix2.2.1-6174 execution168.92s under900s cap; bindings restored and inputs/software fixed.
**Limit:** Explicit checked per-call binding, not automatic manager reconstruction/selection interception or ordinary refinement. C331 snapshots are idle callback-free/default energy-only observations, not qualification of internal shared buffers/custom callback. Static fingerprint does not independently inventory every angle/plane symmetry field. No exclusion changes, diffraction/optimizer/final writer/adoption or runtime/schema change.

<a id="e_pair_native_inventory"></a>
### E_PAIR_NATIVE_INVENTORY — native_pair_support_and_exclusion_diagnostic

[Evidence contract](topostitch-periodic.md#w103--actual-pair-membership-and-ordinary-phil-exclusions) at [W103](https://github.com/vecchioni-lab/NASolve/commit/7faff1a1247e78de1c48adb4ca620a93307660f4).
Six actual original/select-all/selected-reinterpreted managers preserve956bonds,1467angles,42planes; all124 requested terms absent from native supports, all36 requested Hbond contacts retain39 directed repulsion rows and no shell exclusion. Two ordinary identity-core PHIL controls instead install107 matching terms with verified targets/weights, preserve prior definitions, exclude31core contacts and remove117 directed nonbonded rows; native normalization count changes by-10. Independent Gemmi exact-image matching and Cedar pair-residual replay pass; observations leave each manager target/forces/sites exact.
**Limit:** Read-only local diagnostic, not a production observer or runtime activation. General-position atoms only. Initial rt_mx operator API failure retained; corrected multiplication leaves inputs/policy unchanged. Reinterpretation changes cell/coordinates by1.42e-14 and therefore exact policy SHA; retain/requalify rather than weaken C331. No callback-aware guard, duplicate/missing/stale activation rejection, periodic exclusion policy, diffraction/refinement or scientific acceptance.

<a id="e_pair_coverage"></a>
### E_PAIR_COVERAGE — read_only_declared_pair_coverage_checker

[Evidence contract](topostitch-periodic.md#w104--explicit-nativeadditive-term-coverage) at [W104](https://github.com/vecchioni-lab/NASolve/commit/97f5bbec3b410338586481893855c635ef684831).
New optional pure review_pair_coverage API requires exact frozen context/inventory digests, explicit providers, complete score parameters and unwrapped rational images.35new regressions,1911full+229subtests,204installed/relocated tests,sixhelps,pipcheck,leanimport,Python3.10syntax pass. Eight retained W103 native inventories replay exactly from installed wheel;12actual-derived negatives reject, including107duplicate native core terms,missing/changed terms,wrongimages andtinyreconstructed-context drift.
**Limit:** Checks caller-authenticated declarations only; cannot discover omitted native observations or establish valid group/general-position scope. No native producer, callback, exclusion/force/normalization qualification, lifecycle/finalwriter integration or scientific acceptance. Initial installed-test harness omitted an existing developer-script fixture;203passed/1failed retained,fixture-only correction passes204 with unchangedwheel. No new native execution or combined Cedar runtime test.

<a id="e_compiled_pair_declarations"></a>
### E_COMPILED_PAIR_DECLARATIONS — optional_compiled_recipe_declaration_exporter

[Evidence contract](topostitch-periodic.md#w105--declarations-from-the-existing-compiled-recipe) at [W105](https://github.com/vecchioni-lab/NASolve/commit/4253e378cc353cf26f1c2ae93b46c359e6f636aa).
Twelve new regressions;47 focused,1923 full+229 subtests,216 installed tests,six CLI helps,pipcheck,leanimport,Python3.10syntax pass. Existing compiler/worker bytes unchanged. Installed Phenix2.2.1-6174 exporter exactly matches124 independently derived terms in four healthy/displaced raw/Cedar-kernel cases; energies/fullgradients/bindings unchanged.18 native negatives reject drift.
**Limit:** Requested compiled recipe only, not complete actual-manager observation, exclusion approval or runtime activation. Initial native harness read-only C++ property failure preserved; separate V2 corrects harness with unchanged package. No refinement,density,scientific acceptance or latest-Cedar combined execution.

<a id="e_native_pair_observer"></a>
### E_NATIVE_PAIR_OBSERVER — callback_free_actual_manager_pair_observer

[Evidence contract](topostitch-periodic.md#w106--complete-callback-free-native-inventory-observation) at [W106](https://github.com/vecchioni-lab/NASolve/commit/ff0059f9a0cdf274636a2fcf84f2a697ea2da52f).
Optional native observer reuses checksum-bound C331 policy owner.13new regressions,60focused,1936full+229subtests,229installed,sixhelps,pipcheck,leanimport,Py3.10syntax pass. Eight native managers match independent2465/2572term inventories,bind107native+17additive coverage,andpreserve energies/gradients/sites.12negativecontrols reject callbacks,stale rebuiltpolicy andchangednative targets. Separatefive-rowC++codec/Gemmi audit covers actualASU denominators andretainedlattice offsets.
**Limit:** Callback-free general-position native-profile scope only. Caller owns source/recipe provenance and helper lifetime. Pair-cache refresh possible; no energy evaluation byobserver,noactivation,wholeobjective normalization,frozenlifecycle/finalwriter orscientificacceptance. Nativeparallelity constructorrejectssym_ops;virtualexpandedrecipe remainsowner. Preserve bothfailedcodec attempts:unsupportedparallelity argument anddenominator-sensitive native membershipassertion; exactrational productfixpassesV3 andrerunmanagerpanel.

<a id="e_missing_pair_arithmetic"></a>
### E_MISSING_PAIR_ARITHMETIC — actual_model_core_plus_missing_periodic_arithmetic

[Evidence contract](topostitch-periodic.md#w107--native-core-plus-only-the-missing-periodic-terms) at [W107](https://github.com/vecchioni-lab/NASolve/commit/ff0059f9a0cdf274636a2fcf84f2a697ea2da52f).
Complete107native+17additive coverage before/after explicit all-atomrebinding;8x20/20derivative controls,1296objectivecalls,12unsupported-settingrefusals. Zero callback exactlypreserves target/fullgradients; addedenergy/forces useactualnative N11379healthy/N11253displaced. Maxforcecompositionerror1.39e-17;192.80s Phenix2.2.1-6174 completeexecution. Sourceinputs/software/definitions/exclusions/kernelbindings preserved. Independentreviewreplaypasses;6Cedarowners/profilefilesmatch162ffe1d.
**Limit:** Bounded diagnostic with explicitly declared whole-pair split, not a general provider selector. C331 guards restored idle policy, not activecallback/internalgradientbuffers. Existing periodicrepulsion retained; noexclusionapproval,automaticlifecycle/refinement/density/geometryacceptance ormergedruntime. Initialpreparationwrongimport andarchiveprefixfailure retained/corrected; productioncodeunchanged.

<a id="e_pair_provider_selection"></a>
### E_PAIR_PROVIDER_SELECTION — frozen_term_level_provider_selection

[Evidence contract](topostitch-periodic.md#w108--frozen-term-level-provider-selection) at [W108](https://github.com/vecchioni-lab/NASolve/commit/9b7f8b17511a62af2e062f3c8790734a5e9ea103).
Optional selector handles partial individual pairs using exact support and score matching. 15 fail-before tests; 76 focused, 1952 full +229 subtests, 245 installed tests, fresh sdist/wheel relocation, six helps and lean import pass. Six complete Phenix 2.2.1-6174 cases change 107 native/17 additive to 104/20 after three within-pair removals; select-all replay and twelve negative controls pass. Complete native energies/gradients and coordinates unchanged; independent installed replay passes. Native execution51.20s.
**Limit:** Read-only planning from caller-authenticated complete declarations. No selected-subset evaluator, callback activation, active-policy/buffer qualification, exclusion approval, ordinary refinement or scientific acceptance. C331 pinned composition, not merged current Cedar. Existing image/general-position scope unchanged.

<a id="e_selected_pair_forces"></a>
### E_SELECTED_PAIR_FORCES — frozen_selected_native_pair_evaluation

[Evidence contract](topostitch-periodic.md#w109--evaluate-the-exact-frozen-additive-subset) at [W109](https://github.com/vecchioni-lab/NASolve/commit/f732f2ed4f25b703d232d390df265cf80918a843).
Optional evaluate_terms revalidates the complete compiled binding and exact ordered selected declarations before using the same kernel/correction/pullback path. Twelve fail-before regressions; 117 focused,1964 full+229 subtests,257 installed, fresh sdist/wheel relocation,six helps,pip check,lean import,Python3.10 syntax pass. Six native20/20 directional cases(972 evaluations),12 complement/full/empty/energy-only controls and12 negatives pass on two retained sources plus independent P43 screw fixture. Default target/full gradients exactly match W108; complement gradient maxerror7.11e-15.
**Limit:** Numerical subset evaluator only; no actual-manager callback, active policy/buffer or automatic lifetime, exclusions, ordinary refinement or scientific acceptance. First native attempt remains FAILED after four passing cases because the harness sorted the synthetic source; only synthetic fixture rerun with original atom order passes. Compiler behavior and captured worker remain unchanged; shared evaluation implementation changes.

<a id="e_provider_normalization"></a>
### E_PROVIDER_NORMALIZATION — actual_model_provider_normalization_and_shared_protocol

[Evidence contract](topostitch-periodic.md#w110--provider-normalization-and-active-contribution-contract) at [W110](https://github.com/vecchioni-lab/NASolve/commit/f732f2ed4f25b703d232d390df265cf80918a843).
Six complete actual-manager cases preserve raw energy/forces after moving three terms from native to W109 additions, but native restraint count falls by3 and normalized target shifts0.02637/0.02667%. Native energy-only, gradient, normalization-on/off and select-all controls pass; raw gradient maxerror1.14e-13. Twelve negatives pass;59.97s Phenix2.2.1-6174 execution and independent audit. Reviewed separate active-admission/lifetime contract reuses Cedar reader and existing frozen execution; process-local callback identity/restart, buffer ownership and conditional restoration explicit.
**Limit:** Native-N preservation is diagnostic, not provider-independent geometry/data weighting. Candidate complete counts are arithmetic only; no qualified counted runtime, active policy guard, automatic lifetime, exclusion change, ordinary refinement or scientific acceptance. No production change after W109. Configured-callback admission remains proposed; C331 stays callback-free. Native extension objects are not forwarded by the ordinary mmtbx manager.

<a id="e_counted_contribution"></a>
### E_COUNTED_CONTRIBUTION — local_actual_model_counted_contribution

[Evidence contract](topostitch-periodic.md#w111--counted-contributions-through-actual-model-entry) at [W111](https://github.com/vecchioni-lab/NASolve/commit/f732f2ed4f25b703d232d390df265cf80918a843).
Six actual-model full/partial/select-all cases give provider-invariant complete counts11396healthy/11270displaced and normalized target/fullgradients; max target error4.44e-16 and gradient1.39e-17. Four20/20 directional controls(648 calls),18negatives incl6C331facade refusals, empty-subset identity and energy-only/normalization controls pass.212.27s complete Phenix2.2.1-6174 execution. Independent roundtrip control restores both hierarchy and fractional scattering state exactly.
**Limit:** Local geometry-method facade forwards native energies_add; not installed/qualified active owner or automatic refinement lifecycle. Counting scope is four canonical proxy families with unchanged repulsion. Attempt1 wrong module/class reference and attempt2 exact-restoration failure remain failed; isolated controls identify7.11e-15 force-site roundoff and dual restoration fixes harness without tolerance/product change. Production code stays W109; no ordinary refinement/density/scientific acceptance.

<a id="e_dual_native_state"></a>
### E_DUAL_NATIVE_STATE — opt_in_dual_native_state_observation

[Evidence contract](topostitch-periodic.md#w112--bind-both-hierarchy-and-scattering-coordinates) at [W112](https://github.com/vecchioni-lab/NASolve/commit/9c4529080e3558e2c0d0f8a98e0c934e38db554d).
Opt-in v2 reuses Cedar output readers and separately hashes hierarchy, scattering, original fractional and force coordinates.17 fail-before regressions;105 focused,1981 full+229 subtests,274 installed checks pass with relocated sdist/wheel,six helps,pip check,lean import and Python3.10 syntax. Six native cases and12 negatives pass in53.46s Phenix2.2.1-6174 complete execution. Four no-motion roundtrips alter scattering fingerprints while legacy v1 stays exact; dual restoration and native target/gradient/count preservation verified.
**Limit:** Read-only callback-free observation, not active owner or lifetime authority. No setters, ADP synchronization, force activation, exclusion or refinement change. Caller authenticates source/helper and single-owner access; double-read does not establish concurrency safety. Existing v1 result remains default; v2 requires explicit state owner/source digest.

<a id="e_frozen_pair_contribution"></a>
### E_FROZEN_PAIR_CONTRIBUTION — fresh_frozen_selected_pair_contribution

[Evidence contract](topostitch-periodic.md#w113--freeze-the-selected-pair-contribution-factory) at [W113](https://github.com/vecchioni-lab/NASolve/commit/3f5806106bdb233e648ad3c8442d878998c846da).
NativePairContribution freshly compiles exact inputs, freezes existing W108 selection and revalidates via W104/W105.19 fail-before regressions;153focused,2000full+229subtests,293final-installed checks pass. Eight actual native full/partial/select-all/all-native-core cases and16negatives pass87.59s in Phenix2.2.1-6174. All16 energy/gradient outputs exactly match old subset evaluator; source arrays/native target/gradients/counts unchanged. Prior public class/function AST unchanged; final source and relocated wheel match.
**Limit:** No active owner, callback, correction installer, persistent runtime schema or refinement activation. Cedar must authenticate factory/modules/native sources, supply complete admitted native terms/context and revalidate entry/exit. Count policy applies only to four supported canonical families. Full suite precedes only exported source-tuple naming change; final installed/native checks use final code. Separate W112/C366 full-source composition remains independent.

<a id="e_counted_owner_lifetime"></a>
### E_COUNTED_OWNER_LIFETIME — cross_branch_direct_counted_owner_lifecycle

[Evidence contract](topostitch-periodic.md#w114--qualify-the-shared-counted-owner-lifetime) at [W114](https://github.com/vecchioni-lab/NASolve/commit/fb6475ff5b2e52e47278f32a41b0348e2d4d578b).
Complete Phenix 2.2.1-6174 diagnostic: 8 cases, 16 fresh owners/compilers, 28 actual-model calls, 302.62s. Zero additions reproduce native exactly; scattering-only movement preserves stale hierarchy and binds force sites; exact fractional/state restoration, select-all rebinding and fresh restart pass. Provider switch17→20 preserves complete counts11396/11270; maximum target difference4.44e-16 and gradient difference1.39e-17. Exact source/input pins and clean closure independently audited. Rowan separately reports155 focused/155 relocated-installed/32 native owner controls.
**Limit:** Direct cross-branch calls only, no ordinary runtime/optimizer/refinement, exclusion change, new derivative panel or accepted repair. C368 candidate source/wheel is pinned independently of Willow; W114 changes docs only. Native usage wrapper and selected-copy report/weight/final-writer consumers still require qualification.

<a id="e_full_source_c366"></a>
### E_FULL_SOURCE_C366 — full_source_virtual_branch_composition

[Evidence contract](topostitch-periodic.md#separate-full-source-compatibility-baseline) at [W114](https://github.com/vecchioni-lab/NASolve/commit/fb6475ff5b2e52e47278f32a41b0348e2d4d578b).
Unfiltered source suite:12138 passed,284 subtests passed,1 opt-in native module skipped,2982.99s. Exact W112 e005b0da/C366 09303e80 and NARestraints a9264f9 source/Git metadata. No source/test/script conflicts; package-data union only; clean source afterward. Raw logs, controller receipt and source archives verified.
**Limit:** Not an actual branch merge, complete installed suite, current W113/C367/C368 qualification or native refinement. Eight documentation conflicts remain. Earlier W81 installed-context failures stay preserved. Local Git alternates and forensic archives do not establish portable campaign execution.

<a id="e_actual_prepared_state"></a>
### E_ACTUAL_PREPARED_STATE — ordinary_zero_cycle_prepared_state_observation

[Evidence contract](topostitch-periodic.md#w115--observe-the-actual-prepared-model) at [W115](https://github.com/vecchioni-lab/NASolve/commit/72962bf4c1f611a1b88d99efea0e2b635bb666da).
Four complete Phenix2.2.1-6174 zero-cycle preflights: first inspection refuses source/native cell mismatch, second records full observation while refusing selection, third explicit-frame control passes, fourth installed C371 reader exactly reproduces independent records.855 ordered atoms and anisotropic scatterers,3333 reflections/176 original Free-R selections unchanged;2572 native supported-family proxies,124 requested terms=107native+17missing. Each native preflight2energy-only calls/0gradient calls. Saved readers and independent audit pass; all processes stopped.
**Limit:** Diagnostic returned-model entry reuses current runtime API; not the normal command-line entry, durable admission, owner activation, coordinate optimization or accepted repair. Default MTZ cell differs by2.93e-6Å; unchanged1e-10 frame gate refuses. Explicit source-cell control matches2.84e-14, not a production default. Current healthy geometry input is prior0.17855Å bend preview, not original deposited model. No new Willow API/schema/install or full-suite repeat.

<a id="e_bounded_ordinary_lifecycle"></a>
### E_BOUNDED_ORDINARY_LIFECYCLE — bounded_actual_ordinary_counted_lifecycle

[Evidence contract](topostitch-periodic.md#w116--qualify-one-bounded-ordinary-refinement-cycle) at [W116](https://github.com/vecchioni-lab/NASolve/commit/eb98c6f1ab4fa9dbce97d9133642a97545d1528d).
Phenix2.2.1-6174:3actual1cycle coordinate refinements plus3zero-cycle preflights. Actual fixedwx=wx_scale=wc=1,10iterations/12functions,nproc1,seed2679941. Native-only versus zero owner full states/statistics/geometry scores EXACT. Full17-added recipe gives distinct max0.033571Å/RMS0.002797Å endpoint. Both owners16successful calls, same model through final writer, checked identities before cleanup/restored; original3333data/176FreeR and non-coordinate scattering preserved. finish/validate_execution and independent audit pass. All processes stopped.
**Limit:** Diagnostic module-level driver.run/optimizer observer with immutable preflight records; no production admission/schema/default or branch merge. Full recipe changes requested chemistry; Rfree .25991557 versus core .25989801, both worse than preflight .25919212. No repair/diffraction benefit/adoption. Native-family reports omit additions. Standalone Cedar lacks existing Willow W35 PDB RMSD fallback; both readouts retained. Historical v3 competing-hook recovery not tested. Native refine12.10s, zero78.14s, full83.21s;6.46x overhead needs measured optimization, not fewer checks.

<a id="e_exact_image_fastpath"></a>
### E_EXACT_IMAGE_FASTPATH — stateless_exact_image_arithmetic_optimization

[Evidence contract](topostitch-periodic.md#w117--cancel-identical-validated-images-without-repeated-matrix-products) at [W117](https://github.com/vecchioni-lab/NASolve/commit/89eccdf261e92efd0c67564ce2cae24a8432ff9c).
Equal validated full images cancel exactly without repeated matrix products; distinct images retain exact lattice arithmetic. Nine regression cases: four fail before, five retain refusals. 223 focused,2009 full +229 subtests,302 installed tests pass; relocated sdist/wheel,six CLI helps,pip check,lean import,Python3.10 syntax and old worker bytes pass. Saved2572-term inventory exact,26415 redundant products become zero. C373 Phenix2.2.1-6174 complete direct native old/new call4.6208s to1.5670s with exact full target/gradient/count/normalization,call statistics,prepared selection/binding; inventory/policy poisoning refusals retained,source/state restored,process stopped.
**Limit:** No cache, schema, tolerance, provider policy or physical objective change. Single native call timing is not whole-refinement speed or scientific acceptance; W116 remains historical at its original pins. Initial full-suite sandbox run had five /bin/ps permission failures, retained; one complete process-enabled rerun passes. Coordinated package ownership and production admission remain open.

<a id="e_same_frame_pair_rebind"></a>
### E_SAME_FRAME_PAIR_REBIND — data_only_same_frame_pair_recipe_rebind

[Evidence contract](topostitch-periodic.md#w118--rebind-frozen-pair-intent-to-a-compatible-child) at [W118](https://github.com/vecchioni-lab/NASolve/commit/c08f337024f8901c583c0988f652e9a1c3156a49).
Only source-model digest changes after original packet/source and destination hash checks. Ordered identities, element, charge, occupancy, internal chain breaks and conventional frame are preserved; coordinates/ADPs may change. Frozen pair/library/PHIL/image/purpose fields remain exact, without regeneration or inference. 24 new regressions (23 recorded fail-before), 237 focused, 2033 full +229 subtests, 326 installed tests pass. Three saved W116 parent replays pass. Phenix 2.2.1-6174 complete compiler/direct evaluation gives identical 124 terms/images, energy and full 855-atom gradients at the same child coordinates; 1.32s owned wall, sources/kernel unchanged, stopped verified.
**Limit:** Data API only: not complete native packet validation, parent-lineage authority, provider selection, admission or continued refinement. PDB/CRYST1 only; explicit chemistry/occupancy required. No recut, renaming, reordering or chemistry changes. S05/S06 remain PARTIAL.

<a id="e_c374_joined_package"></a>
### E_C374_JOINED_PACKAGE — coordinated_relocated_installed_package

[Evidence contract](development-handoff.md#validation-and-compatibility) at [W118](https://github.com/vecchioni-lab/NASolve/commit/c08f337024f8901c583c0988f652e9a1c3156a49).
Cedar C374: one temporary joined installed namespace at W117/C373 pins, no source/test conflicts; explicit package-data union. 308 focused tests pass; exactly 22 missing-Gemmi skips then pass in existing Gemmi environment. Actual Phenix 2.2.1-6174 consumer completes in 27.43s with exact target/gradient/count/normalization, prepared selection, current wrapper and mutation refusal controls. 305 Python/resource files verified; original source/install removed, native process stopped.
**Limit:** No branch merge, full suite, W118 qualification or ordinary activation. Eight documentation conflicts retained. Cedar joined_installed_counted_consumer_2026_11_17 is the authoritative exact receipt.

<a id="e_strong_prepared_phase"></a>
### E_STRONG_PREPARED_PHASE — actual_strong_preflight_to_driver_boundary

[Evidence contract](topostitch-periodic.md#w119--consume-strong-preflight-state-at-the-real-driver-boundary) at [W119](https://github.com/vecchioni-lab/NASolve/commit/574b43273b8706c62df4fd4b9f1701153cb1c9e2).
Installed W118/C375, Phenix 2.2.1-6174: genuine isolated zero-cycle preflight (7.93s), controller validation and sealed stronger state, then fresh non-dry preprocessing reaches actual driver.run (9.57s). Strong bonded/normalization/pair/dual-state checks pass without replanning. One checked full-gradient call, native 11392 +17 additions =11409, one inner/extension, native-owned buffer. Original 3333 observations/176 Free-R and all model state remain unchanged; phase diffraction is exact. All bindings restore and both processes stop; independent audit passes.
**Limit:** Actual runtime retains FAILED/BoundaryObserved for intentional stop before original driver/optimizer. Diagnostic BOUNDARY_OBSERVED is not completed refinement; no final model, successful execution receipt, usable checkpoint, production admission or scientific acceptance. W119 changes Willow docs only. Separate installs, not a newer joined-package claim.

<a id="e_strong_complete_cycle"></a>
### E_STRONG_COMPLETE_CYCLE — strong_prepared_complete_cycle_historical_replay

[Evidence contract](topostitch-periodic.md#w120--replay-the-complete-cycle-with-stronger-prepared-ownership) at [W120](https://github.com/vecchioni-lab/NASolve/commit/e2c8218bea2154711207413a5af0c0b1b748daec).
Installed W118/C375, Phenix 2.2.1-6174: original W116 full-recipe inputs, genuine sealed stronger preflight and complete fixed-weight 1-cycle/10-iteration refinement through final writing. Final full state, physical PDB records, optimizer trace, R statistics, counted score and owner statistics match historical W116 exactly. Original 3333 observations/176 Free-R and non-coordinate scattering remain unchanged. All bindings restore, both processes stop and independent saved-evidence audit passes. Current refinement phase 37.03s versus historical 83.21s, a single observed phase comparison.
**Limit:** Diagnostic module-level lifetime around explicit unchanged v4; separate installed packages, not maintained controller admission or newer joined-package qualification. No new physical improvement, accepted repair, campaign checkpoint selection, default/schema change or claim of general speedup. Fixed weights and one coordinate-only cycle; broader phases and failure injection remain separate. Willow docs-only update.

<a id="e_current_joined_installation"></a>
### E_CURRENT_JOINED_INSTALLATION — current_joined_relocated_installed_package

[Evidence contract](topostitch-periodic.md#w121--qualify-the-current-joined-installation-and-maintained-lifetime) at [W121](https://github.com/vecchioni-lab/NASolve/commit/77e3902be413f65c276c13a02efa90c5d966c62b).
One installed namespace at Willow dbb5ae24 (code W118) / Cedar C377 0aaec4bd: 556 focused tests, zero skips in 25.06s, all six CLI entry points and pip check pass after source and original installation removal. All 306 Python/resource files match qualified sources. No source/test conflicts; explicit package-data union. Independent saved evidence audit and 70-file archive readback pass.
**Limit:** Eight documentation conflicts retained as unresolved. No actual branch merge, current-source complete suite, actual native run of this joined package, production activation or scientific acceptance. C377 native proof remains separate installed composition.

<a id="e_c377_maintained_phase"></a>
### E_C377_MAINTAINED_PHASE — cedar_maintained_prepared_refinement_lifetime

[Evidence contract](topostitch-periodic.md#w121--qualify-the-current-joined-installation-and-maintained-lifetime) at [W121](https://github.com/vecchioni-lab/NASolve/commit/77e3902be413f65c276c13a02efa90c5d966c62b).
Cedar C377 supplies explicit PreparedCountedRefinement around unchanged v4, one source-qualified module-level driver entry through final writing, actual prepared-parameter scope, same-model checks, foreign-binding preservation and original-error retention. Phenix 2.2.1-6174 actual preflight 7.79s and full bounded cycle 34.92s exactly match W120 preparation, endpoint, physical PDB, optimizer trace and diffraction. 15 checked calls omit the diagnostic extra score; all bindings restore/jobs stop. Native foreign-driver refusal/preservation, 46 final helper tests and 230 relocated installed tests pass.
**Limit:** Separate installed Cedar/Willow packages; initial scope fixed unit weights, one process/cycle and at most 10 iterations of all-site coordinates. Two earlier representation failures remain stopped preflights. No durable original-request/admission/descendant controller, ordinary default activation, new joined native/full-suite proof or repair acceptance.

<a id="e_frozen_phase_and_failure"></a>
### E_FROZEN_PHASE_AND_FAILURE — cedar_isolated_frozen_phase_and_final_output_failure

[Evidence contract](topostitch-periodic.md#w121-follow-up--c378-failure-recovery-and-frozen-worker-code) at [W121](https://github.com/vecchioni-lab/NASolve/commit/d23ff8bcfab0e0b1c2dc3b07bdba087d8a4a1f08).
C378 runs a complete actual Phenix 2.2.1-6174 phase with 18 frozen modules and three profiles (342,556 bytes) from W121, all native imports under the owned directory and no live NASolve namespace. Preparation, full endpoint, physical records, trace and diffraction exactly match W120; 15 calls, restored bindings and stopped processes. A distinct deliberate MTZ collision fails during final writing after optimization, retaining the first native error, partial outputs, closed/poisoned owner and restored bindings; native return codes 0/1 and no usable execution.
**Limit:** Failure occurred later than planned and remains failed, not a successful refinement or campaign recovery test. The isolated native worker uses frozen code, but the installed outer controller remains separate. No production admission, ordinary activation, optional chemistry-site observations, arbitrary protocol, portable campaign, independent SDK, branch merge or new complete-suite claim.

<a id="e_explicit_sticky_refinement_plan"></a>
### E_EXPLICIT_STICKY_REFINEMENT_PLAN — planning_only_explicit_sticky_end_refinement

[Evidence contract](topostitch.md#explicit-sticky-end-enforcement-during-refinement-planned-w122) at [W122](https://github.com/vecchioni-lab/NASolve/commit/f72ee37404adced6502fbdecfaa1d2d4ecf38b3c).
User-requested feature is placed after durable saved-request/preflight/admission and continuation integration, before automatic inference and large-bend repair. First expose declared canonical full-pair enforcement; independently qualify explicitly requested plane-only mismatch hypotheses afterward. Define enabled/disabled controls using 8D93, independent 5W6W/DOHU and later inventoried 7R96 contacts, reusing existing inputs/owners.
**Limit:** Planning only: no implementation, available CLI flag, runtime schema/default change, new refinement run or scientific acceptance. General supported-model scope is not universal chemistry support. Plane-only geometry leaves register and in-plane motion unresolved and does not establish H-bonds, stacking or covalent closure.

<a id="e_ordinary_pair_attribution"></a>
### E_ORDINARY_PAIR_ATTRIBUTION — read_only_saved_ordinary_endpoint_pair_attribution

[Evidence contract](topostitch-periodic.md#w123--attribute-saved-ordinary-refinement-pair-geometry) at [W123](https://github.com/vecchioni-lab/NASolve/commit/7361cad48c9136661391494f21e3e74f1b9b00d2).
Read-only Phenix 2.2.1-6174 evaluation reuses the existing compiler/attribution API on verified W116 full-precision endpoints through the W121 installed package. All 124 terms/14 pairs reproduce complete native sums; native-only and zero endpoints are exact. Full vs native selected penalties decrease 23.486130; 12 retained-core pairs decrease 0.102301 in aggregate, with two small increases. Selected plane deviations improve modestly. Independent readback, input/source hashes, serialization sensitivity and stopped processes verified; successful analysis 1.42s, no new refinement.
**Limit:** Residual selected-pair defects remain (GC distance 2.207122 A; AT distances 3.401875/3.491959 A) and Rfree slightly worsens. First failed attempt retains inability to reconstruct exact prepared initial force sites; source comparisons explicitly use serialized PDB only. Raw pair penalties are not whole-model normalized geometry scores. No backbone/stacking/packing/density acceptance, retuning, new implementation or repaired checkpoint. S05/S06 remain PARTIAL.

<a id="e_package_owned_integration"></a>
### E_PACKAGE_OWNED_INTEGRATION — maintained_library_integration_and_refused_admission

[Evidence contract](topostitch-periodic.md#w124--audit-package-owned-integration-and-refused-admission) at [W124](https://github.com/vecchioni-lab/NASolve/commit/93600202f84d84be9394cf0988a5287e779268fa).
Cedar C379 preserves native preflight success plus separate refused admission/NOT_LAUNCHED outcome with immutable anchored raw evidence and unusable checkpoint. C380 integrates unchanged W118 library at original paths:18 modules,17 tests,one script/514308bytes, optional topology extra and early source qualification. 662 focused source tests and 887 relocated installed tests+13subtests pass. Linden independently verifies36 imported files, preserved shared files,296 installed source/resources against committed C380, wheel hash and saved test receipt. No duplicate peer tests. Separate existing installed campaign/Doctor caller panel:15 tests pass in4.24s, no skips, exact C380 fixture/package bytes unchanged and process stopped; no native execution.
**Limit:** No new native execution, full-suite qualification, whole-branch merge, positive counted admission, continuation or ordinary sticky-end activation. Schema2 refusal requires updated reader; original schema1/default native protocols unchanged. Source integration is exact maintained upstream, not a vendor fork; bounded worker closure remains separately qualified. S05/S06 remain PARTIAL.

<a id="e_durable_counted_admission"></a>
### E_DURABLE_COUNTED_ADMISSION — maintained_counted_admission_independent_audit

[Evidence contract](topostitch-periodic.md#w125--audit-durable-counted-admission-and-native-outcomes) at [W125](https://github.com/vecchioni-lab/NASolve/commit/e6eb1f4d56a4f784d78ca297702f9b984b356923).
W125 independently audits C381 saved original/current intent, actual native preflight, immutable admission and exact same-phase consumption. Success reproduces W120 preparation/final hierarchy/scattering/force sites/physical PDB; 15 owner calls,11379+17=11396. Unsupported scope preserves native0 with refusal/no refine; final-MTZ failure preserves native1/original error/partial outputs and closed poisoned owner. Final347 installed tests+13subtests pass; independent298-file committed-source equality and24 unchanged frozen-native-file checks pass. Final readers cold-read all three outcomes without launches/persistent writes; successful root relocated with original absent.
**Limit:** Explicit one-cycle/unit-weight/all-site programmatic scope only. Ordinary AutoRefine/Doctor refuse counted ancestry including manual descendants to prevent silent intent loss; positive registered continuation remains next. No new Willow runtime code, ordinary CLI activation, selected campaign checkpoint, broader protocols, current full suite or scientific repair. No independent full-precision R-stat comparison in this audit. Pending historical commands are not resumable after relocation; W122 feature stays planning-only.

<a id="e_registered_counted_continuation"></a>
### E_REGISTERED_COUNTED_CONTINUATION — registered_counted_continuation_independent_audit

[Evidence contract](topostitch-periodic.md#w126--audit-registered-continuation-and-inherited-input-adaptation) at [W126](https://github.com/vecchioni-lab/NASolve/commit/1b19d556996ef660ffa756a24b239a5dc35f52f1).
W126 independently audits C382 registered same-intent continuation through two complete Phenix 2.2.1-6174 cycles and C383 reuse of existing C278 namespace-only restraint copies. Exact parent outputs, original intent, fresh preparations and 24 frozen native files per round verify; both descendants stay unselected REVIEW. C382 has 360 installed tests +13 subtests; C383 has 62 installed tests. Independent 298-file committed-source checks and relocated cold reads pass. PDB G.C plane mismatch falls 18.69 to 17.77 to 16.77 degrees, while logged Rfree worsens .2599 to .2609 to .2611. C384 closes skipped intervening refinements without execution records: two negative-before regressions, 144 source/144 installed tests, independent 298-file/source equality and unchanged 117-file cold registry /24-file native payload checks.
**Limit:** No matched native-only continuation siblings, scientific repair, ordinary CLI activation, whole-branch merge or current full-suite claim. W122 remains planning-only. Rowan follow-up on a copied C382 registry found C383 accepts a checksum-valid previous model substituted as the latest output; actual outputs above are independently verified, but final-writer/checkpoint binding must close before ordinary ownership. Broader protocol/chemistry, terminal-source changes, periodic exclusions, physical geometry and density remain open.

<a id="e_native_written_model_binding"></a>
### E_NATIVE_WRITTEN_MODEL_BINDING — native_written_model_publication_independent_audit

[Evidence contract](topostitch-periodic.md#w127--bind-the-published-checkpoint-to-the-native-written-model) at [W127](https://github.com/vecchioni-lab/NASolve/commit/99da97d210d7c428fb4b07eee96e77c871de8adc).
W127 independently audits Cedar C385 explicit v6 final-writer provenance and usable checkpoint binding. One completed Phenix 2.2.1-6174 cycle exactly reproduces C382 first-cycle PDB bytes, output synchronization and counted-owner observation;15 calls,11392+17=11409. Checksum-valid previous-model substitution refuses. Peer197 source/282 installed tests pass; independent299-file committed-source equality,24-file current/historical payload checks and immutable cold reads of64 current/117 historical files pass.
**Limit:** Explicit v6 only; old v3/v4/v5 payload bytes and their narrower proof retain meaning. Inherited v5 continuation is not implicitly upgraded. No new geometry/Rfree benefit, scientific acceptance, native v6 descendant, ordinary AutoRefine/Doctor activation, whole-branch merge or current full-suite claim. Initial missing-Gemmi harness stopped before native allocation and remains retained. W122 stays planning-only; broader protocol, chemistry/terminal-source joins, periodic exclusions and density remain open.

<a id="e_ordinary_counted_owner"></a>
### E_ORDINARY_COUNTED_OWNER — ordinary_counted_owner_independent_audit

[Evidence contract](topostitch-periodic.md#w128--carry-explicit-pair-restraints-through-ordinary-autorefine) at [W128](https://github.com/vecchioni-lab/NASolve/commit/d5c2fb7be944aae5e048903e1de495c67baa4b05).
C386 explicit named bounded protocol joins existing AutoRefine input/process/publication ownership, preserves original intent and records frame choice. Actual Phenix 2.2.1-6174 ordinary cycle reproduces C385 PDB exactly,15 calls11392+17=11409,unselected REVIEW. Independent299-file committed/install equality,32 unchanged ordinary parameter/command cases,72 current/64 historical immutable cold reads and exact label-only data/Free-R adaptation pass. Peer345 installed+13 subtests.
**Limit:** Python API only, one XYZ cycle/process, fixed unit weights/seed1/10 iterations. No broad weighting/phases/chemistry/terminal-source qualification, CLI/Doctor activation, repair benefit or whole-branch merge. C386 full source suite is RUNNING separately; no full pass yet. Native fixture needs no C278 namespace copy; test coverage is separate. Geometry RMS parser fields unavailable, not zero. Actual native control starts from a fresh diagnostic PostMR import; ordinary counted-parent continuation has synthetic coverage, not a new native descendant run.

<a id="e_provider_geometry_summaries"></a>
### E_PROVIDER_GEOMETRY_SUMMARIES — passive_native_provider_geometry_statistics

[Evidence contract](topostitch-periodic.md#w129--measure-provider-dependent-geometry-summaries) at [W129](https://github.com/vecchioni-lab/NASolve/commit/d5c2fb7be944aae5e048903e1de495c67baa4b05).
One20.68s Phenix2.2.1-6174 passive full/partial comparison preserves coordinates, force sites and complete normalized score0.6756064118611885; target/gradient errors9.09e-13/4.55e-13. Native default angle RMS2.30831009→2.30892601deg(count1519→1518) while origin0 statistics remain identical. Independent304-software/5-input audit, pooled variance and direct removed-angle reconstruction pass; native proxies/kernel restored.
**Limit:** One retained reference, not accepted healthy geometry. No optimization, weight search, actual selector-decision change, new active runtime or repair benefit. Origin4 is edits, not blanket noncovalent classification. Initial optional-niceness setup refused before native launch and remains preserved. Production source/policies unchanged; C386 full regression separate and still running with failures pending traces.

<a id="e_counted_chemistry_coexistence"></a>
### E_COUNTED_CHEMISTRY_COEXISTENCE — independent_counted_chemistry_integration_audit

[Evidence contract](topostitch-periodic.md#w130--keep-chemistry-observation-beside-counted-pair-forces) at [W130](https://github.com/vecchioni-lab/NASolve/commit/a67df6b7a70dad94d0f14e3cdabea5f8f5a9c21e).
299 Git/wheel/installed sources match;125+126 relocated and57 historical files unchanged. Two actual matched Phenix2.2.1-6174 observer off/on pairs with10998+0 and10997+1 terms preserve exact within-pair writer/native-state/lifetime. Source projection/PHIL derivative verified.377 distinct installed passes+24subtests after12 missing-fixture retries.
**Limit:** Low-level native mechanics versus synthetic ordinary forwarding/continuation. Cross-provider full precision differs despite exact rounded PDB. Rwork/Rfree0.4230/0.8360, bond/angleRMS0.116A/4.368deg do not qualify scientific acceptance. Old C386 reader refuses new optional v6 chemistry combination; v5 remains excluded. C386 full suite separate and unfinished.

<a id="e_semantic_pair_geometry"></a>
### E_SEMANTIC_PAIR_GEOMETRY — cold_pair_geometry_adapter_and_native_qualification

[Evidence contract](topostitch-periodic.md#w131--report-complete-pair-geometry-across-force-providers) at [W131](https://github.com/vecchioni-lab/NASolve/commit/ead86be9f70280cb7c76e2df9416aadbea301463).
203 focused/relocated installed;2050 full+229subtests after5 sandbox /bin/ps failures, all retained. Pure optional reader joins full attribution/declarations/v2 exact force sites/coverage. One15.13s Phenix2.2.1-6174 report comparison107+17vs104+20 preserves complete pair metrics/energy and2465 unclassified native terms.305software+5inputs verified; cold report and physical RMS audit pass;9 frozen helpers unchanged.
**Limit:** Descriptive caller-authenticated evidence, not authentication of arbitrary records. Native remainder/covalent geometry unclassified. No optimizer, selector, covalent/terminal classification, global default, CLI or scientific approval. Separate frozen C386 full run unfinished. Initial install harness expected source-only notes and lacked test helpers; corrected closure without product change.

<a id="e_full_suite_prerequisites"></a>
### E_FULL_SUITE_PREREQUISITES — full_regression_and_exact_source_failure_diagnosis

[Evidence contract](topostitch-periodic.md#w132--resolve-full-suite-environment-and-source-prerequisites) at [W132](https://github.com/vecchioni-lab/NASolve/commit/d5c2fb7be944aae5e048903e1de495c67baa4b05).
Complete unfiltered C386 run11873pass/46fail/2skip/281subtests,3266.71s; owned process stopped,1405tracked files unchanged. Exact failed-node rerun with host process permission45pass/1fail; remaining ATL source-bundle test passes with Git source metadata at exact installed NAR a9264f9e revision.14 dependency library/resource files exact. All46 original failures resolve without production fix/test skip.
**Limit:** Original failed full attempt retained; this is not an uninterrupted full pass or qualification of later Cedar revisions. Existing2 pinned-native opt-in skips remain. Full source-bundle gate requires real Git metadata and explicit dependency source path; installed-wheel checks are separate. Next full run waits for final validated integration pin.

<a id="e_final_pair_geometry"></a>
### E_FINAL_PAIR_GEOMETRY — independent_actual_final_pair_geometry_audit

[Evidence contract](topostitch-periodic.md#w133--bind-complete-pair-measurements-to-the-actual-final-writer) at [W133](https://github.com/vecchioni-lab/NASolve/commit/8ccec55b862898667e1bfb9fbb3f2cb45fee3fd6).
303Git/wheel/installed files exact; actual52.84sPhenix2.2.1-6174 reproduces C386/C389 PDB/full native state and15counted calls. Cold reader and independent saved-measurement aggregation pass;77current/72baseline files unchanged. Complete14pairs,107native+17added;2465four-family remainder unclassified. One separate energy-only kernel call52to53;36gradient calls unchanged. Peer305installed+24subtests; complete suite running.
**Limit:** One explicit fixed-unit XYZcycle/10iterations/oneprocess only; no new structural or R benefit, no whole-model/covalent/packing/density acceptance, no CLI/Doctor activation. W131 passive original coordinates differ from actual starting model; no cross-table before/after claim. Raw science excluded from Git.

<a id="e_ordinary_pair_continuation"></a>
### E_ORDINARY_PAIR_CONTINUATION — actual_ordinary_native_continuation_and_cold_audit

[Evidence contract](topostitch-periodic.md#w134--continue-the-ordinary-run-with-final-pair-readback) at [W134](https://github.com/vecchioni-lab/NASolve/commit/8ccec55b862898667e1bfb9fbb3f2cb45fee3fd6).
One69.94s complete Phenix2.2.1-6174 ordinary descendant; exact C382 second PDB and15-call owner11382+17=11399. Original intent, prepared NAR PHIL, data/Free-R, ancestry and selected postmr retained. Independent cold audit:138descendant/77source/117historical files+mtimes unchanged,303installed sources exact; wrong parent PDB refused.
**Limit:** Ten-iteration fixed-unit XYZ canonical scope only; no additional extra-restraint files or chemistry observer. Pair RMS improves slightly but RW/RF .2251/.2609 to .2253/.2611 and clashscore31.53 to33.78 worsen. No matched native-only descendant efficacy control or accepted repair. Two setup failures before native launch retained; no production changes.

<a id="e_full_c391_and_coexistence"></a>
### E_FULL_C391_AND_COEXISTENCE — full_regression_and_native_coexistence_cold_audit

[Evidence contract](topostitch-periodic.md#w135--close-the-full-integration-regression-and-observer-coexistence) at [W135](https://github.com/vecchioni-lab/NASolve/commit/8ccec55b862898667e1bfb9fbb3f2cb45fee3fd6).
One complete unfiltered C391 suite11983pass/292subtests/2existingnativeoptinskips,3196.08s;1413tracked files unchanged,14exact NAR source resources,cleanGit,process stopped. C393 actual Phenix2.2.1-6174 preflight12.61s/refine42.78s,independent cold equality of old PDB/native state/common owner/chemistry/MTZ arrays;75current/126baseline files unchanged,303installed sources exact. C395 follow-up independently verifies48 actual reporting trials,141unique source matches,exact prior model/weight receipt/native calls/maps; unknown terms remain unclassified.
**Limit:** Frozen C391 only, not later source or whole-branch merge. C393 low-level coexistence is not ordinary chemistry continuation; poor RW/RF .423/.836 and pair geometry remain. Native opt-in skips retained; separate installed/native evidence keeps its scope. Canonical longer100-iteration control and normalization-history observation are planning only; no count/weight/force policy or scientific approval.

<a id="e_separate_screening_normalization"></a>
### E_SEPARATE_SCREENING_NORMALIZATION — independent_cold_review_of_private_diagnostics

[Evidence contract](topostitch-periodic.md#w136--separate-trial-screening-from-optimizer-normalization) at [W136](https://github.com/vecchioni-lab/NASolve/commit/8ccec55b862898667e1bfb9fbb3f2cb45fee3fd6).
C396:40actual trials, exact2559-term inventory/141source matches, retained956bonds+1468angles, native criteria/fallback/tie replay and3239HKL-FreeR assignments verified; RW/RF worsens .2125/.2265 to .2277/.2444. A85:matched inputs/A71 baseline/common27evaluator inputs, target+gradient scaling/21entrycounts/choices/stops audited;9stpmin+12rounding becomes16rounding+5limits, RF .314876 to .312645. Neither is accepted.
**Limit:** Private PDU and metal diagnostics, not canonical TopoStitch efficacy. Native remainder stays unclassified; actual reporting model is not W131 full force-site proof. A85 retains private A71 selector and dynamically normalized native summaries; final amplitudes differ by qualified common F/sigma scaling. No runtime policy, general classifier, convergence or repair adoption.

<a id="e_actual_state_and_lineage"></a>
### E_ACTUAL_STATE_AND_LINEAGE — independent_actual_state_and_lineage_review

[Evidence contract](topostitch-periodic.md#w137--audit-actual-state-derivatives-and-ordinary-chemistry-lineage) at [W137](https://github.com/vecchioni-lab/NASolve/commit/8ccec55b862898667e1bfb9fbb3f2cb45fee3fd6).
Exact2779-return state; FFT rawgeometry13/13,data0/13,combined0/13; direct13/13allcomponents at declared adjacent-step criterion. C398 retained full baseline/restored vectors repeat exactly. C303/C327 lineage and1.607versus1.470A target distinction independently verified.
**Limit:** Stopped private preADP diagnostics, no completed refinement/optimizer causality/production algorithm adoption. At W137, detached100-cap candidate d8656b22 had focused+installed passes with full/native gates pending; W138 subsequently qualifies those gates. Corrected standalone chemistry is not ordinary adoption.

<a id="e_longer_ordinary_control"></a>
### E_LONGER_ORDINARY_CONTROL — longer_ordinary_control_qualification

[Evidence contract](topostitch-periodic.md#w138--qualify-the-explicit-longer-coordinate-control) at [W138](https://github.com/vecchioni-lab/NASolve/commit/4f7aeb84b8762b3bd4ebcc1741c6b1116443632a).
334 focused +35 final pin checks;334 relocated installed tests;12008 passed, 2 skipped, 293 subtests passed in 3581.07s (0:59:41). Actual Phenix2.2.1-6174 ordinary280.319s; original intent/writer/final capture verified, child unselected REVIEW. Same-start GC17.775729→6.287164deg, Rfree.2609 unchanged, Rwork.2251→.2271 worse.
**Limit:** Mechanics only; both endpoints restrained. C400 matched native/core-only-zero/full and passive stopping history separately owned by Rowan. No convergence, density or whole-model repair acceptance. No default/CLI activation.

<a id="e_matched_canonical_long_control"></a>
### E_MATCHED_CANONICAL_LONG_CONTROL — matched_canonical_control_cold_review

[Evidence contract](topostitch-periodic.md#w139--measure-matched-sticky-end-benefit-without-claiming-repair) at [W139](https://github.com/vecchioni-lab/NASolve/commit/4f7aeb84b8762b3bd4ebcc1741c6b1116443632a).
Hazel82-checkunion PASS; native/zero exact history/model/MTZ and full W138 passive equivalence. Common14 rounded-PDB pairs: GC27.298448→6.298366deg, pairdistanceRMS.247180→.200020A. Final Rfree.2613→.2609, Rwork.2267→.2271 worse, finalPDBclash23.27→24.77 worse. Both stpmin at75/73iterations,86/82actualreturns; same-coordinate count-driven scalarjump independently reproduced.
**Limit:** Bounded local effect only; no convergence/overall repair/density/backbone acceptance. Initial zero refused stale effective library; corrected fresh compiler-built zero retained full/native. Log-only initialclash32.28 superseded only for finalstatistics by explicit model-bound amendment. No numerical-policy adoption.

<a id="e_backbone_saved_density"></a>
### E_BACKBONE_SAVED_DENSITY — read_only_backbone_and_saved_map_inspection

[Evidence contract](topostitch-periodic.md#w140--audit-backbone-response-and-saved-density) at [W140](https://github.com/vecchioni-lab/NASolve/commit/4f7aeb84b8762b3bd4ebcc1741c6b1116443632a).
1268native supports; independent3804printed-geometry/342torsion checks PASS;38existinglinks/126sugarsigns preserved. Near bondRMS .005764→.005993A; angleRMS2.748→2.765deg. Four saved ordinaryML maps×456atoms preserve signed own/common samples; C102P Fo-Fc -6.641→-6.677sigma persists. Headless ChimeraX viewer and10packet references pass.
**Limit:** No new fit, map coefficients, covalent connection, native weight policy or selected checkpoint. All176testindices included; model-assisted map phases and per-map sigma prevent independent validation claims. Sphere is uncalibrated; no displacement diagnosis, threshold, pucker/packing/whole-model acceptance.

<a id="e_shared_grid_sampler"></a>
### E_SHARED_GRID_SAMPLER — shared_sampler_installed_native_replay

[Evidence contract](topostitch-periodic.md#w141--qualify-the-shared-periodic-grid-sampler) at [W141](https://github.com/vecchioni-lab/NASolve/commit/9c4c3b050fedd42f6be1fd6f26aa03873709bd76).
Alder focused82PASS and independent source review. Exact191-file relocated wheel; CLI/package/bare imports pass. Both Phenix2.2.1-6174 read-only modes reproduce3648own/common samples exactly, four periodic checks each; original7source refs and191installed files unchanged.
**Limit:** Full Alder suite was pending at W141; W142 closes it at the same exact source pin. No new fitting, coefficient generation, metal full-capture repetition, map-reader/provenance adapter, density threshold or scientific acceptance. Willow does not import unmerged Alder.

<a id="e_shared_gates_map_boundary"></a>
### E_SHARED_GATES_MAP_BOUNDARY — shared_regression_and_cold_map_owner_audit

[Evidence contract](topostitch-periodic.md#w142--close-shared-qualification-and-map-the-density-boundary) at [W142](https://github.com/vecchioni-lab/NASolve/commit/4bfffbca068cfe74cc926ff68fefca5ba5c83c3a).
C402 full12016+293 passes/two native opt-in skips; installed143+19 joined pass/304resources. Alder full6406+276 passes/no skips,421independent sampler checks. Nine map-owner source files and seven science inputs unchanged; two model/map frames agree at reader-specific precision. Final C404 full 12032+293 passes/two existing native opt-in skips, 1416 tracked files unchanged; clean source/dependency and stopped process.
**Limit:** No new runtime source/schema/default, coefficient generation, native fit, detector, calibration, scientific acceptance or work-only search objective. Raw science excluded from Git.

<a id="e_backbone_density_presentation"></a>
### E_BACKBONE_DENSITY_PRESENTATION — local_scientific_display_study

[Evidence contract](topostitch-periodic.md#w143--make-backbone-density-inspectable-in-3d) at [W143](https://github.com/vecchioni-lab/NASolve/commit/081a532ce46a46ec67fbcd310e500e06ecd2ee8e).
Fixed-frame common/orthogonal 2D slices; 30 atoms and 32 native bonds from four saved C400 maps. User confirms v1 rotation and reviews v2 themes/dropoff. V3: 62 genuine contour meshes, 6,277 interpolation checks, 120 atom samples match W140, seven inputs and 30 prior meshes unchanged; 16 offline rendering/control checks pass. User subsequently approved v3 appearance and requested reuse throughout NASolve.
**Limit:** Human v3 visual approval recorded; no automated GPU/shader/browser qualification or general stage integration. Display-only FFT/triangulation, no fitting or new coefficients. Off-atom fade and contour levels are presentation settings, not noise classification. Prototype and scientific payloads stay local; no deployed GUI/schema or accepted repair.

<a id="e_map_frame_composition"></a>
### E_MAP_FRAME_COMPOSITION — cold_and_native_read_only_map_frame_composition

[Evidence contract](topostitch-periodic.md#w144--bind-saved-density-to-the-inspected-frame) at [W144](https://github.com/vecchioni-lab/NASolve/commit/0a398d15ee465b12ed44b7e749221e54a8e343a9).
Ordinary refine-002 and diagnostic full PDB bytes match; 8344x16 MTZ numeric entries/NaNs match. Inherited-map relocation and substitution/observation refusals pass. 16416 R3 image samples show up to 0.28 sigma interpolation variation; direct Fourier and existing complete source-frame sampling agree to numerical precision. Hazel independently passes 278 archive/frame/scalar checks without repeating native FFTs.
**Limit:** No maintained adapter, new coefficients, fitting, density threshold, force gradients, generalized origin proof or accepted repair. Existing viewing remains compatible. Separate C406 source qualification is recorded under E_SHARED_C406_COMPATIBILITY; local science excluded from Git.

<a id="e_shared_c406_compatibility"></a>
### E_SHARED_C406_COMPATIBILITY — full_source_and_cold_old_checkpoint_compatibility

[Evidence contract](topostitch-periodic.md#shared-c406-qualification) at [W144](https://github.com/vecchioni-lab/NASolve/commit/589659201a15b4284e93e2c4dcfc47cdefbdcb64).
12043 tests +293 subtests pass; two expected native opt-in collection skips; 3104.30s. All 1417 tracked files unchanged, source/dependency clean and process stopped. Cold genuine W138 v8 checkpoint/native output/map join remains compatible. Archive verified; owned source/test scratch retired on 2026-11-19 after archive/ownership rechecks.
**Limit:** Frozen Cedar source qualification and old-map continuity only. Separate installed/native and Alder integration evidence retain their scope. No active Willow/Alder merge, new sampling policy, browser qualification or scientific acceptance. Scientific payloads excluded from Git.

<a id="e_map_selection_origin"></a>
### E_MAP_SELECTION_ORIGIN — additive_view_map_selection_identity

[Evidence contract](topostitch-periodic.md#w145--expose-map-selection-ancestry-through-the-shared-view-owner) at [W145](https://github.com/vecchioni-lab/NASolve/commit/efbb0336e8cd9380fc12145e0ba4e26d7e54fbab).
MapOrigin exposes selected map stage/checkpoint and ordered consumers without parsing labels or requiring ancestor-model reads. Five new cases fail before; 114 focused+53 subtests, 2055 full+234 subtests and 114 relocated installed+53 subtests pass. 720 tracked source files and 89 installed files unchanged. Cedar adaptation passes 182+31 and preserves preparation/saved AutoSol contracts.
**Limit:** Navigation provenance only, not producing XYZ/ADPs, coefficient-generation policy or frame equivalence. No GUI launch, FFT, native fit, detector, schema migration or scientific acceptance. Combined Alder/Cedar gate pending; no active merge. Initial setup/test failures preserved and owned qualification scratch retired.

<a id="e_inspection_snapshot"></a>
### E_INSPECTION_SNAPSHOT — read_only_measured_inspection_projection

[Evidence contract](topostitch-periodic.md#w146--bind-a-read-only-model-and-map-inspection-snapshot) at [W146](https://github.com/vecchioni-lab/NASolve/commit/c3f52e2945f23ca77eb0c728a1353763a39c1a45).
W146 adds a read-only measured inspection snapshot over existing view/reference owners; 2061 full+234 subtests and 120 relocated installed+53 subtests pass. Genuine W138 compatibility over the installed combined owner preserves all inputs. Producer/frame evidence stays unassessed; W146 remains outside the frozen combined gate.
**Limit:** Freshly measured hashes are not producer evidence. No map parsing, generation, native fit, checkpoint selection or new frame/motion authority. Initial sandbox failures retained; combined integration separate; all owned qualification scratch retired after archival.

<a id="e_coefficient_selection_headers"></a>
### E_COEFFICIENT_SELECTION_HEADERS — native_coefficient_selection_and_header_description

[Evidence contract](topostitch-periodic.md#w147--share-exact-native-coefficient-selection-and-descriptive-headers) at [W147](https://github.com/vecchioni-lab/NASolve/commit/5319a870b92d82adbba2c817c3bdc1073aaae402).
W147 extracts exact native complex-array selection and descriptive headers:2070 full+234 subtests,129 relocated installed+53 subtests, source/installed native reads and exact19054-segment preview parity. Worker-v2 candidate binds executed helper bytes and passes2stale/change controls; it remains outside frozen combined integration.
**Limit:** Headers do not prove common origin, generation XYZ/ADPs or work/free policy. No new coefficients/refinement/threshold or accepted model. Prior adapter identity weakness retained with corrected executed-source binding; combined integration separate, owned scratch retired and scientific outputs local only.

<a id="e_matching_backbone_recovery"></a>
### E_MATCHING_BACKBONE_RECOVERY — idealized_matching_diffraction_backbone_recovery

[Evidence contract](topostitch-periodic.md#w148--recover-a-known-backbone-displacement-with-matching-diffraction) at [W148](https://github.com/vecchioni-lab/NASolve/commit/f83562b0c1f61eb5b696d1ba75ebb4578b22c7ad).
W148 reuses the exact W100 +5-degree canonical displacement with matching noiseless diffraction and fixed native refinement. Selected 204-atom RMS error falls 0.917427 to 0.029167 Å; endpoint-to-endpoint RMS is 0.026449 Å. Local covalent bonds recover, 126 sugar-volume signs survive, and Rowan independently reproduces the controls. Existing reference-link distortion remains explicit.
**Limit:** One idealized fixed-budget positive control, not experimental repair, density-noise calibration, new seam chemistry or a healthy whole-model qualification. No independent alignment, no fixed context during refinement, no convergence claim, no native-policy or runtime change. Raw science local; archival integrity is not portable executable lineage.

<a id="e_packaged_density_inspector"></a>
### E_PACKAGED_DENSITY_INSPECTOR — installed_readonly_scene_renderer

[Evidence contract](topostitch-periodic.md#w149--package-the-reusable-offline-density-inspector) at [W149](https://github.com/vecchioni-lab/NASolve/commit/04b6402a274f27b84da298d23ce5c0db58776438).
W149 packages the approved two-state offline inspector with bounded display geometry, explicit missing maps and caller-supplied source/frame notes. Final full Willow2091+234 subtests and source-free installed158+53 pass. Original W143 science/shaders and source/installed output match exactly; the same renderer displays actual W148 recovery coordinates. Rowan verifies corrected camera/work bounds; browser/GPU review remains separate.
**Limit:** Prepared-scene rendering only: no native map reader/generation, source authentication, frame proof, fitting, stage/CLI adapter or campaign adoption. No new scientific data or accepted repair. W146/W147/W149 remain outside shared integration; S07 remains partial.

<a id="e_shared_inspection_composition"></a>
### E_SHARED_INSPECTION_COMPOSITION — receiving_owner_compatibility

[Evidence contract](topostitch-periodic.md#w150--qualify-the-inspection-follow-on-against-shared-alder) at [W150](https://github.com/vecchioni-lab/NASolve/commit/04b6402a274f27b84da298d23ce5c0db58776438).
W150 exact shared-base composition passes192 focused+37 subtests and the same source-free installed profile.348 package files, genuine two-checkpoint reads, saved W143 HTML and19054 native preview segments remain exact. Candidate bundle is ready for receiving-owner review; no active merge or new full-pass claim.
**Limit:** No new runtime on active branches, stage adapter, inference, refinement or scientific acceptance. Focused/installed composition is not a new combined full pass; deposited adjacency is not geometry health.

<a id="e_reference_sequence_adjacency"></a>
### E_REFERENCE_SEQUENCE_ADJACENCY — deposited_sequence_reference_audit

[Evidence contract](topostitch-periodic.md#w151--separate-deposited-sequence-continuity-from-reference-geometry) at [W151](https://github.com/vecchioni-lab/NASolve/commit/04b6402a274f27b84da298d23ce5c0db58776438).
W151 deposited 8D93 polymer positions3/4 map to PDB B107/B111: the numbering jump is not three missing residues. The existing phosphate-angle distortion is already deposited. W115 unvalidated-preview lineage remains explicit; recovery is distinct from a healthy-reference qualification.
**Limit:** No new runtime on active branches, stage adapter, inference, refinement or scientific acceptance. Focused/installed composition is not a new combined full pass; deposited adjacency is not geometry health.

<a id="e_independent_opposite_recovery"></a>
### E_INDEPENDENT_OPPOSITE_RECOVERY — independent_matched_data_recovery

[Evidence contract](topostitch-periodic.md#w152--recover-opposite-backbone-displacements-in-an-independent-deposited-model) at [W152](https://github.com/vecchioni-lab/NASolve/commit/04b6402a274f27b84da298d23ce5c0db58776438).
W152 independent deposited5W6W opposite displacements recover from0.7641A RMS to0.05152/0.04653A; relaxed-reference drift0.01436A. Local232 bonds/363 angles,38 links,126 sugar signs and2569 common targets independently audited. Identical58 parallelity groups retain explicit source/boundary residuals; idealized matching data only.
**Limit:** Not experimental data, reciprocal straight/curved target recovery, general junction/stack health, larger bending, automatic window expansion or physical seam closure. Fixed budgets do not establish convergence; all XYZ active, B/occupancy fixed. No runtime/schema/default-policy change.

<a id="e_experimental_backbone_tradeoff"></a>
### E_EXPERIMENTAL_BACKBONE_TRADEOFF — experimental_adaptive_filtering_comparison

[Evidence contract](topostitch-periodic.md#w153--separate-experimental-backbone-recovery-from-geometry-driven-relaxation) at [W153](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W153 deposited5W6W experimental comparison preserves5137 raw observations/507originalFree, but positive native filtering drops one work reflection. Endpoints approach relaxed control0.21485/0.14566A; reference itself moves0.52152A and Rfree rises~0.019. Geometry improves, strong B2P negative density remains. Common4629work/507Free endpoint arithmetic reuses saved F-model without refit; mixed outcome, not accepted repair.
**Limit:** Not fixed-work-set trajectories, noise calibration or scientific repair. Maps include test reflections/model phases; fixed B/occupancy leave scattering/ADP alternatives. No weight retuning or accepted winner. Cold saved-coordinate decomposition leaves0.50357A all-atom RMS after diagnostic proper rigid fitting; no aligned XYZ exported. Broad covalent/plane RMS reductions are associations, not identification of the causal restraint family.

<a id="e_independent_map_labels"></a>
### E_INDEPENDENT_MAP_LABELS — independent_density_source_presentation

[Evidence contract](topostitch-periodic.md#w154--name-map-sources-independently-of-coordinate-states) at [W154](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W154 optional map_labels separates density provenance text from coordinate-state names while preserving defaults and science.30focused,2092full+234subtests,159relocatedinstalled+53subtests;93package files unchanged; exact saved-scene/source-installed HTML and17mock controls. Hazel reviews source and published payloads. Two owned scratch roots retired after archived verification:3956files/29020618bytes.
**Limit:** Presentation API only; no new source/frame proof, native policy, stage adapter, browser/GPU review or receiving-owner adoption. W150 remains frozen/deferred.

<a id="e_density_scattering_counterexamples"></a>
### E_DENSITY_SCATTERING_COUNTEREXAMPLES — prescribed_scattering_counterexamples

[Evidence contract](topostitch-periodic.md#w155--record-density-counterexamples-before-proposing-backbone-motion) at [W155](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W155 prescribed complex-F contrasts at identical7554HKLs/3.06A show negative modeledP from displacement, Q excess and B mismatch separately, with zero control. Only3scatterers vary; full/group additivity≤4.82e-12 and direct/FFT≤1.18e-14. Hazel cold review passes with explicit missing original version-API capture. Common reference normalization is not ML difference-map sigma; no detector or experimental attribution.
**Limit:** Known-phase noiseless complex differences, not measured/model-assisted ML maps or calibrated local attribution. Original native version API empty; separate installation identity does not retroactively capture that execution. No refinement, automatic motion, runtime/schema changes or accepted repair.

<a id="e_post_deformation_recovery_plan"></a>
### E_POST_DEFORMATION_RECOVERY_PLAN — user_clarified_planning_gate

[Evidence contract](topostitch.md#post-deformation-recovery-window-w156-planning) at [W156](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
User clarified that poor initial/early-cycle Rfree after deformation can recover with restraint-driven refinement. Separate parent, raw deformation, optional smoothing and post-Phenix trajectory; assess after a predeclared matched recovery window, without requiring monotonic early Rfree. Explicit required connectivity drives the search. User-declared post-recovery0.30 project gate does not require improved R statistics: worsened final Rfree even below0.30 requires maps; values above0.30 trigger named junction/connection/register/bulge/sequence/orientation/phosphate review with other causes retained.
**Limit:** Planning only. No runtime thresholds, schema, native run, automatic continuation or convergence claim. Budget exhaustion while still settling is unresolved, not proof of irrecoverability; no parameter search or repeated extension solely to improve held-out Rfree. Gate is planning, not a unique diagnosis, automatic approval or permission to rewrite sequence/topology.

<a id="e_native_recovery_stage_history"></a>
### E_NATIVE_RECOVERY_STAGE_HISTORY — archived_native_recovery_history

[Evidence contract](topostitch-periodic.md#w157--separate-scaling-and-coordinate-recovery-in-saved-histories) at [W157](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W157 reads84 archived native stages,15 minimizer records and18 scaling counts with independent Hazel review. Initial unscaled Rfree0.3207/0.3437/0.3376 becomes0.2413/0.2637/0.2624 at first bulk/scaling before XYZ; final0.2600/0.2579/0.2611. Reference hits100iterations in all5cycles. Existing report gains a verified inline stage plot; no new refinement.
**Limit:** No convergence or recovery acceptance. Stage totals do not identify per-stage HKL/Free membership; endpoint work exclusion remains separately audited. Native log-hit order is not a macrocycle trajectory. Original display wording and corrected identical numeric data are preserved. No production parser, source schema or runtime change.

<a id="e_discriminating_recovery_plan"></a>
### E_DISCRIMINATING_RECOVERY_PLAN — bounded_next_experiment_plan

[Evidence contract](topostitch.md#next-discriminating-experiments-w158-planning) at [W158](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
Audit completed controls and specify one undeformed fixed-unit versus ordinary recovery protocol comparison, followed conditionally by the existing opposite starts. Separately plan a three-case model-assisted density counterexample panel through the maintained map owner. Rowan confirms ordinary execution and parent/ancestry constraints; C403/W134 are precedents, not a same-source comparator.
**Limit:** Planning only; no new run, runtime authority, schema change or scientific closure. Ordinary parent/restraint/protocol qualification and explicit effective-reflection policy remain execution prerequisites. Model-assisted noiseless controls are not experimental/noise calibration or a detector.

<a id="e_ordinary_recovery_diagnostic"></a>
### E_ORDINARY_RECOVERY_DIAGNOSTIC — ordinary_recipe_diagnostic_comparison

[Evidence contract](topostitch-periodic.md#w159--compare-ordinary-recovery-with-the-fixed-unit-baseline) at [W159](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W159 completes one five-cycle ordinary-recipe diagnostic on the same undeformed5W6W source. Exact859atoms,2569initial bond/angle definitions,58pair/stack groups and5137effective observations/507originalFree survive;38links and126sugar signs remain. Selected drift0.591A versus0.522A; common Rwork/Rfree0.2264/0.2677 versus0.2392/0.2600. B2P B90.39→112.52 while own residual remains−8.38σ versus−8.09σ. This does not resolve the reference baseline; no opposite-start matrix or accepted repair.
**Limit:** Direct shared recipe/native owner, not complete ordinary PostMR lineage. Several policies change together; XYZ weight selection consults Free. Four selected-weight XYZ counts hit100, final90; stopping reasons/internal trial totals not qualified. No detector, causal attribution, runtime/schema change, general repair or scientific closure.

<a id="e_model_assisted_density_controls"></a>
### E_MODEL_ASSISTED_DENSITY_CONTROLS — model_assisted_synthetic_map_counterexamples

[Evidence contract](topostitch-periodic.md#w160--retain-ambiguity-and-normalization-context-in-model-assisted-maps) at [W160](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W160 closes the planned noiseless model-assisted three-case panel: one higher-B truth, 7554 common HKLs, 389 synthetic Free and 859 unchanged atom identities. Known position and B errors both give negative modeled-P density. Common truth-map samples are −3.11e−15/−0.804/−1.524 for zero/position/B; zero own-map normalization gives −1.624σ from numerical-scale residuals. Native formula/readback/direct-FFT checks and Hazel80-check cold review pass. No refinement, scale fitting, detector or experimental attribution.
**Limit:** Noiseless synthetic amplitudes and fixed unit scales/zero solvent. Native model phases and ML weights both change; synthetic Free participates in map weights and maps. Common truth normalization is available only because truth is known, not an experimental policy. No threshold, classifier, motion proposal or runtime/schema change.

<a id="e_saved_recovery_context"></a>
### E_SAVED_RECOVERY_CONTEXT — saved_recovery_context_and_screening_audit

[Evidence contract](topostitch-periodic.md#w161--locate-mixed-local-recovery-and-reuse-the-known-screening-diagnosis) at [W161](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W161 cold review covers42residues,459backbone atoms at3states in4held maps (5508samples),41P versus38existingO3-P links, and unchanged4bond/angle families. A10C5-prime moves2.543A into higher ordinary density in both held sources; D2OP1 moves2.520A into lower density. All76printed weight trials fail the.015A first bond screen, requiring native fallback; final51pair distances contribute99.11% of pooled squared bond deviations, not energy/force. Reuses C395/C396 diagnosis; one posthoc A9-11 viewer added. No refinement or selector change.
**Limit:** Posthoc description, not causal target attribution or accepted motion. Rounded trial tables prove the empty first screen, not full-precision tie replay or per-trial source inventory. No full-objective reconstruction, production policy, new refinement or browser/GPU qualification.

<a id="e_current_backbone_state"></a>
### E_CURRENT_BACKBONE_STATE — e_current_backbone_state

[Evidence contract](topostitch-periodic.md#w162--bind-the-selected-backbone-state-and-retain-the-derivative-limit) at [W162](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
Passive LS/ML observation reproduces all859 final atom records, both saved MTZ arrays and printed trials. Replay matches73returned states and the selected cycle5 weight7 frame. Geometry/combined local derivatives pass; data-only checks miss their prospective bound, so no finite profile runs. Both direct and FFT target/gradient restorations are exact. 194passive and120profile cold checks pass.
**Limit:** Private diagnostic, not ordinary PostMR ancestry, a complete generic state serializer or accepted motion. Historical dihedral limit/top_out/slack are omitted; no complete six-family state claim. No tolerance retuning or new numerical-policy sweep follows.

<a id="e_larger_declared_links"></a>
### E_LARGER_DECLARED_LINKS — e_larger_declared_links

[Evidence contract](topostitch-periodic.md#w163--retain-known-backbone-links-before-larger-displacement-recovery) at [W163](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
Signed15degree tapered starts move205atoms2.288A RMS, up to4.79A. Default3A interpretation drops one3.836A O3P bond and4angles; that first attempt is held without fitting. Matched private4A interpretation retains38links,58complete planes, captured proxy definitions and fixed nonbonded exclusions. Five-cycle recovery reaches.758/.279A RMS; unchanged reference reproduces W152 atoms/maps exactly.
**Limit:** Known canonical same-ASU links and noiseless matching diffraction only; no production cutoff change, automatic bond inference or symmetry-seam qualification. Original inherited torsion inventory is incomplete and explicitly qualified.

<a id="e_larger_recovery_window"></a>
### E_LARGER_RECOVERY_WINDOW — e_larger_recovery_window

[Evidence contract](topostitch-periodic.md#w164--measure-a-matched-recovery-window-and-retain-local-distortion) at [W164](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
One matched further5cycle restart reaches.25257/.03972A RMS from the generator; no-op remains.01436A. Final Rwork/Rfree .0211/.0259 and.0086/.0100. All859atoms,38links,126sugar signs and7554raw/effective endpoint F/SIGF/Free tuples survive. Positive B2O3-prime remains1.41A away and a local angle deviates31.32degrees. Nine reconstructed managers have identical explicit443torsion/62plane policies through the existing live owner. 601cold checks;51offline view checks and6-model ChimeraX1.12 headless load pass.
**Limit:** Five plus five cycles with a rounded-PDB restart, not uninterrupted10cycles or convergence proof. Low R values do not accept the positive distortion. Noiseless synthetic data and one target shape; reconstructed manager policy does not retroactively fill omitted optimizer fields. Browser/GPU/human review and broad repair remain open.

<a id="e_default_backbone_check_plan"></a>
### E_DEFAULT_BACKBONE_CHECK_PLAN — planned_default_backbone_fit_check

[Evidence contract](topostitch.md#planned-default-backbone-fit-check-w165) at [W165](https://github.com/vecchioni-lab/NASolve/commit/71dda01aecc616a8bc8f94506567ef3a3218842a).
W165 plans an enabled-by-default read-only backbone-fit check after usable refinement: high Rfree plus coherent atom-associated negative phosphate density or significant coherent positive backbone density. Separate detection, permissioned bounded trial and adoption; matched recovery/control and geometry/map/content review remain required.
**Limit:** Planning only: no detector, operational thresholds, CLI flag, automatic displacement or checkpoint replacement. Density ambiguity/noise calibration and source/frame binding remain gates; W164 synthetic recovery is not experimental acceptance.

<a id="e_parent_geometry_transport"></a>
### E_PARENT_GEOMETRY_TRANSPORT — same_asu_parent_geometry_transport

[Evidence contract](topostitch-periodic.md#w166--carry-known-parent-geometry-without-a-global-cutoff-change) at [W166](https://github.com/vecchioni-lab/NASolve/commit/7fb3b094a9fa2406d09f71b48bec6a847c8861df).
W166 retains 38 known same-ASU backbone links, the 3.8359 A bond and four flank angles using the default-cutoff parent manager with identity-mapped displaced sites. Complete geometry/planes/torsion policies and fixed exclusions agree with independent 4 A controls; raw energy/gradient comparisons pass and parent restoration is exact. Three qualified dry-runs, seven energy calls, 77 cold checks; no refinement.
**Limit:** Geometry-only returned-manager scope, not pre-fmodel integration, optimizer execution, automatic topology or accepted repair. Five setup refusals are preserved; native OP3 reordering requires exact atom mapping. No production source/schema/default change.

<a id="e_cluster_accommodation_plan"></a>
### E_CLUSTER_ACCOMMODATION_PLAN — shared_cluster_dna_accommodation_design

[Evidence contract](topostitch.md#cluster-accommodation-bounded-helix-opening-and-closing-w167-planned) at [W167](https://github.com/vecchioni-lab/NASolve/commit/f772132ae0e2933a5157fd61c2601f124f7e3d79).
W167 records user/Hazel/Rowan coordination: intact cluster rigid pose, then bounded coupled DNA opening/closing when needed, source chemical geometry/exclusions, neighboring-step/donor/width measurements and Alder A03/A07 recovery/assessment. Bridge linearity, cluster shape/local coordination/oxidation and count hypotheses remain distinct.
**Limit:** Planning only. No dedicated width mode, cluster experiment, new target/default or combined-runtime qualification; W166 signed-bend geometry transport and FT_Hg descriptive evidence cannot qualify cluster accommodation.

<a id="e_parent_preparation_recovery"></a>
### E_PARENT_PREPARATION_RECOVERY — same_asu_parent_chemistry_child_diffraction_recovery

[Evidence contract](topostitch-periodic.md#w168--retain-parent-chemistry-through-child-diffraction-and-recovery) at [W168](https://github.com/vecchioni-lab/NASolve/commit/da8794d779a04e9601a480f3eb8de3aee91bd0ae).
W168 carries parent-derived same-ASU chemistry through child-native diffraction preparation at the default 3 A cutoff. Two dry-runs pass 102 checks with exact initial Fcalc/Fmodel/masks and 7554 original tuples/389 Free; 38 links, the stretched bond/four angles and complete fixed geometry/policies remain. One admitted five-cycle native fit passes 39 cold checks and improves selected RMS 2.287991 to 0.271141 A (prior 4 A control 0.279044);RW/RF .0467/.0589. Local covalent RMS .007954 A/1.965877 deg, largest angle deviation 10.54 deg; all 126 sugar signs remain. Endpoints differ .008788 A RMS, not exact replay.
**Limit:** One canonical signed synthetic control, private process-local wrappers, not an installed/ordinary workflow, new link inference, modified chemistry, cluster widening, symmetry-seam qualification or accepted repair. Native diffraction is constructed before chemical interpretation, so the former pre-fmodel description is superseded for this entry. Complete source topology and input-admission/execution integration remain separate gates; no further fit queued.

<a id="e_existing_coordinate_admission"></a>
### E_EXISTING_COORDINATE_ADMISSION — existing_coordinate_only_owner_admission

[Evidence contract](topostitch-periodic.md#w169--reuse-the-existing-coordinate-only-admission-guard) at [W169](https://github.com/vecchioni-lab/NASolve/commit/cd05d4ec06a3e336009910cfc8c897f34d20244d).
W169 reuses audit_masked_endpoint and rebind_pair_recipe on actual W168 source/candidate bytes. Real displacement and no-op pass; eight altered children are refused by the endpoint owner, while generic rebinding keeps its intended B-change and unrestricted-coordinate scope. Source 27 / existing installed C407 29 checks pass with exact scientific readback; five owner modules are byte-identical. No missing fixed-B/Q helper was found, no product code changed and no native call or fit ran.
**Limit:** Cold byte/mask binding only. Supplied coordinates are saved three-decimal PDB points; the 5 A audit bound is declared posthoc and does not authenticate the original unrounded proposal or prospective admission. A fresh seven-pair recipe exercises binding only and does not replace executed native restraints. Existing installed-package replay is not a fresh installation qualification. Source chemistry/site symmetry, native topology/exclusions, fresh diffraction, callback lifetime and ordinary ancestry still require supported integration.

<a id="e_saved_residual_map_review"></a>
### E_SAVED_RESIDUAL_MAP_REVIEW — saved_matching_data_local_residual_maps

[Evidence contract](topostitch-periodic.md#w170--inspect-saved-maps-at-the-remaining-b2a13-distortion) at [W170](https://github.com/vecchioni-lab/NASolve/commit/42bf701be453b20673fa88bdda64c20db5c6411e).
W170 completes the queued saved-map review: six W164 arrays, 44 backbone atoms and four coordinate states per fixed map pass 108 checks. Both known positive-arm residual sites have negative difference samples at the recovered atom and positive samples at the generator. A13 C5-prime ordinary density is higher at the wrong point (3.812 vs 3.329 common reference-map sigma); its red centre is only -2.30 own-map sigma while the generating position is +7.35. Geometry deviations remain 31.32/23.06 degrees despite synthetic Rfree .0259. Common/own map scales, unchanged 7554 observations/389 Free, matched controls and a small static figure are retained. No new coefficients, coordinate change or fit.
**Limit:** Posthoc noiseless model-assisted maps include Free reflections; not independent validation, causal force diagnosis, an experimental threshold calibration or accepted repair. A single ordinary-map hill climb/red-only atom cutoff is insufficient in this example, without establishing a general detector. Three native parameter-reader setup stops are preserved; final read-only Phenix 2.2.1-6174 analysis passes. No product/default/schema or install change.

<a id="e_saved_parent_binding"></a>
### E_SAVED_PARENT_BINDING — optional_current_parent_snapshot_binding

[Evidence contract](topostitch-periodic.md#w171--bind-a-saved-motion-to-the-current-parent-snapshot) at [W171](https://github.com/vecchioni-lab/NASolve/commit/ab84322f6697fc29a25c170b1dbdbab11282c6c9).
Optional parent_model_bytes on load_bend_motion compares the admitting caller's immutable parent snapshot with the pinned preview source before returning the existing full-precision motion. Both preview schemas compose with the unchanged strict endpoint audit. Coordinate, B/Q, identity and metadata drift, mutable/non-byte input and sub-rounding bound violations are refused. Twelve new cases fail before; 118 focused and 118 source-free relocated installed tests pass, with 93 package-file hashes, pip check and six entry-point helps.
**Limit:** Snapshot binding only: caller still owns checkpoint identity, dispatch freshness and retained-parent/native lifecycle integration. Existing calls/returns and artifacts need no migration; no default, tensor policy, chemistry, CLI or native execution changes. Canonical registered-terminal-preview scope; no modified-metal opening, covalent closure, new refinement or scientific acceptance. No full-suite rerun for this isolated additive API change.

<a id="e_live_parent_topology"></a>
### E_LIVE_PARENT_TOPOLOGY — private_live_declared_topology_admission

[Evidence contract](topostitch-periodic.md#w172--require-declared-topology-before-parent-coordinate-transfer) at [W172](https://github.com/vecchioni-lab/NASolve/commit/a1df851398fd743b3d1723fdd5c0a31916bef15c).
W172 independently replays C345 declared two-link MATCH and C346 extra DA N6-DY C5T REVIEW. Inside actual Phenix parent preparation, legacy W168 stops before child restoration because SS-enabled soft membership is not C128-authorized. A separately declared C21 control consumes a prospectively bound W171 registered .25-degree motion (60 atoms; max0.048166 A;0.2 A bound). One completed dry-run retains38 declared backbone links,51 exact soft bonds,all213 supplied requests including20 original pair-planarity terms,complete bonded parameters,859 identities and phosphate oxygen inventory. Child diffraction is unchanged during parent interpretation.35 independent cold checks pass; two setup stops and one expected policy stop are preserved; zero optimization/refinement.
**Limit:** Private canonical same-ASU preparation/transfer only; no installed hook, ordinary selected-checkpoint ancestry, modified/metal motion, symmetry-covalent seam, independent child diffraction control or physical recovery qualification. The explicit policy is a distinct objective, not a continuation of W168. DY is a saved negative control, not a fresh live DY trial. No global milestone closes or raw science enters Git.

<a id="e_checkpoint_motion_binding"></a>
### E_CHECKPOINT_MOTION_BINDING — selected_checkpoint_input_binding

[Evidence contract](topostitch-periodic.md#w173--bind-motion-to-the-selected-checkpoint-inputs) at [W173](https://github.com/vecchioni-lab/NASolve/commit/16a5e13478a9fb4be9d559390bb65f3d084d3793).
W173 binds a saved canonical preview to an exact selected/current checkpoint and its anchored model, observations, ordered restraints and declared phases. It rechecks inputs around strict endpoint replay and supports a context pin for a fresh dispatch read. 138 focused plus 6 subtests and the same relocated/source-free installed suite pass; 25 added cases include selection drift, input races and old-path-gone relocation. Read-only admission only; no native hook, run lock, schema migration or scientific acceptance.
**Limit:** Canonical input admission only. No atomic dispatch, native chemical authority, ordinary retained-manager integration, modified/metal movement or scientific acceptance. Saved schema-2 complete references required; existing generic checkpoint APIs unchanged.

<a id="e_execution_motion_binding"></a>
### E_EXECUTION_MOTION_BINDING — read_only_execution_input_binding

[Evidence contract](topostitch-periodic.md#w174--join-checked-motion-to-the-frozen-child-request) at [W174](https://github.com/vecchioni-lab/NASolve/commit/02411806ad7d444672803a27e6699f68b11d888d).
W174 joins W173 to Cedar-owned frozen execution requests, distinguishing parent/candidate model roles and ordered inherited/adapted/extra restraints, phases and generated round parameters.159 focused+6 subtests and relocated installed tests pass;21 new cases,223 cold checks on real C412 v3/v7 requests and17 synthetic supported-reader checks in both source and installed contexts. No native call, chemical admission, lock or ordinary motion qualification.
**Limit:** Real C412 controls qualify request membership only; synthetic canonical fixtures qualify the composed preview API. Standalone Willow lacks Cedar readers; explicit trusted-owner compatibility is separate from combined-runtime support. No complete native chemical admission or accepted repair. Full Willow run:2145+234 passed,5 sandbox process failures; whole process module22+19 passes with required permissions.

<a id="e_private_whole_context_join"></a>
### E_PRIVATE_WHOLE_CONTEXT_JOIN — private_source_candidate_chemical_input_join

[Evidence contract](topostitch-periodic.md#w175--bind-the-private-candidate-and-check-its-untouched-remainder) at [W175](https://github.com/vecchioni-lab/NASolve/commit/3ac2a106d046e8bfad98eb544fd5df404aa2f908).
W175 reuses W172 source/candidate, original genuine v3 request and actual saved manager views.64 cold binding checks plus28 maintained named-proxy checks preserve60 moving/799 fixed atoms and all captured definitions across moving/boundary/fixed partitions; boundary2 bonds/8 angles/6 dihedrals/2 parallelities. A separate diagnostic request only tests standard round-parameter naming with all4 input hashes unchanged. No native call, new motion/refinement or fabricated ordinary history; C128 chemical qualification remains NOT_ESTABLISHED.
**Limit:** Captured private geometry scope only; full maintained capture/ordinary ancestry and complete chemical acceptance remain open. No source declaration inferred from observed inventory. Existing producers preserve pieces but do not yet join this canonical parent to ordinary retained-manager motion.

<a id="e_maintained_fixed_parent_capture"></a>
### E_MAINTAINED_FIXED_PARENT_CAPTURE — maintained_fixed_parent_native_capture

[Evidence contract](topostitch-periodic.md#w176--capture-the-complete-fixed-parent-through-the-maintained-native-owner) at [W176](https://github.com/vecchioni-lab/NASolve/commit/113ff61f1b2cde99f393ae07cfa344f8fbcaa5d5).
W176 completes one maintained Phenix2.2.1-6174 fixed-coordinate capture:859 atoms,42 complete effective monomer mappings,38 independently declared backbone links,51 explicit soft distances and213 custom requests. All8 named proxy families equal the W172 parent;17 cold checks pass. Explicit full-model mapping disables NCS restraint copying for this capture. No fit, motion, ordinary ancestry or chemical acceptance; C128 remains NOT_ESTABLISHED.
**Limit:** Fixed native observation with complete effective monomer mappings; no independent chemical approval, nonbonded force evidence, ordinary history, optimizer lifetime or cluster motion. One prelaunch layout refusal made no native call; one subsequent capture completed.

<a id="e_ordinary_preparation_availability"></a>
### E_ORDINARY_PREPARATION_AVAILABILITY — read_only_preparation_availability

[Evidence contract](topostitch-periodic.md#w177--read-existing-ordinary-preparation-authority-without-admitting-motion) at [W177](https://github.com/vecchioni-lab/NASolve/commit/a725c575f2f8f6979108526d79e474ce9d63deec).
W177 adds a read-only exact-parent preparation-availability adapter, consuming Cedar authenticated registry/publication results once.20 cases (18 fail-before),179 focused+6 subtests and the same relocated installed suite pass;95 packaged modules,6 helps/pip check. Real C412 owner read preserves14 inputs and reports model/restraint/source-literal fields available, native-index policy absent; source and selected prepared model hashes differ explicitly. No native call, descendant/motion admission or chemical approval.
**Limit:** Exact prepared-root reporting only; standalone Willow needs an explicitly trusted Cedar reader. No schema2 motion broadening, descendant join, source-to-native compiler conversion, chemical acceptance or native execution.

<a id="e_ft_user_continuation_intent"></a>
### E_FT_USER_CONTINUATION_INTENT — cross_owner_investigator_connectivity_intent

[Evidence contract](topostitch.md#preserve-chemistry-before-a-bend-w175-integration-contract) at [W177](https://github.com/vecchioni-lab/NASolve/commit/a725c575f2f8f6979108526d79e474ce9d63deec).
W177 records newly explicit investigator intent for FT B7 O3-prime to B1 P symmetry continuation. The current directed target-P operator is coordinate-derived -x+y,-x,z, reciprocal to the P-fixed view; C/D crossover remains tentative. No geometry, native angle/exclusion or molecular assignment qualification; D1 terminal intent is unchanged.
**Limit:** Independent intent for one continuation only; no executable recipe, source slicing provenance, complete expected topology or native symmetry-bond acceptance.

<a id="e_source_literal_producer_boundary"></a>
### E_SOURCE_LITERAL_PRODUCER_BOUNDARY — source_bound_existing_producer_evidence

[Evidence contract](topostitch-periodic.md#w178--bind-the-existing-source-producer-without-inventing-ordinary-authority) at [W178](https://github.com/vecchioni-lab/NASolve/commit/94e9baedc21e247142167c866a30beb5dbfc41e0).
W178 reuses canonical source selection and the maintained source-literal producer for20 declared pairs/38 stacks and20 retained planes.17 selection/relocation/drift checks plus5 native-readback checks pass: compiled PHIL equalsW172,all213 supplied requests match W176. Source policy remains source-indexed and is correctly refused as C128 native authority. No ordinary PostMR context/history invented, product code changed, native call or refinement.
**Limit:** Source-indexed original-intent artifact only; full C128 native authority and ordinary canonical provenance are not invented. No native process, admission/runtime code or scientific acceptance.

<a id="e_ft_confirmed_crossover_intent"></a>
### E_FT_CONFIRMED_CROSSOVER_INTENT — cross_owner_investigator_connectivity_intent

[Evidence contract](topostitch.md#preserve-chemistry-before-a-bend-w175-integration-contract) at [W178](https://github.com/vecchioni-lab/NASolve/commit/94e9baedc21e247142167c866a30beb5dbfc41e0).
W178 records investigator confirmation of FT C/D crossover conditional on A21, verified by Hazel in the exact current/PostMR/MR models. Both B7-to-B1 and C/D topology are now declared; residue/image realization remains source-derived and native-unqualified. New v2 intent supersedes prior tentativeness without rewriting historical receipts.
**Limit:** Construct-level intent only; exact image realization, source slicing and native seam geometry/exclusions remain separate. Older generic free-end controls cannot override FT-specific intent.

<a id="e_original_literal_native_producer"></a>
### E_ORIGINAL_LITERAL_NATIVE_PRODUCER — original_literal_native_capture_and_producer_boundary

[Evidence contract](topostitch-periodic.md#w179--capture-original-literal-intent-and-isolate-the-control-role-gap) at [W179](https://github.com/vecchioni-lab/NASolve/commit/06c43de3229250622fa48eb0494b7938d38d166b).
W179 completes one maintained Phenix2.2.1-6174 original-literal fixed capture (1.71s;859atoms/42fullmonomers). Full literal artifact producer refuses captured flat interpreter controls. An explicit diagnostic literal/plane input partition reproduces W172 C21 PHIL and all213 W176 requests;15 binding/compiler checks and14 native mechanics checks pass,38links+51softMATCH. All settings remain bound; no native policy relabelling, supported artifact publication, ordinary ancestry, fit or motion admission.
**Limit:** Full producer refuses flat interpreter controls. Diagnostic compiler-role partition only; no supported literal artifact, ordinary ancestry, optimizer lifetime, nonbonded force or scientific acceptance. All capture settings remain recorded.

<a id="e_typed_native_reader_controls"></a>
### E_TYPED_NATIVE_READER_CONTROLS — preserve_typed_reader_controls_with_original_literal_evidence

[Evidence contract](topostitch-periodic.md#w180--preserve-typed-reader-controls-with-the-literal-capture) at [W180](https://github.com/vecchioni-lab/NASolve/commit/ac339d3ee389083212335a11991e369d88e1093d).
Cedar integrates typed capture roles and four reviewed reader controls with unchanged compilation of 213 terms. 30 new/310 focused/89 relocated installed candidate checks pass; Rowan reports 219 integration checks. Ordinary execution remains refused.
**Limit:** Typed evidence only; no ordinary ancestry, retained-manager motion or new native run.

<a id="e_readyset_named_request_comparison"></a>
### E_READYSET_NAMED_REQUEST_COMPARISON — bind_readyset_restraint_comparisons_to_exact_native_atoms

[Evidence contract](topostitch-periodic.md#w181--bind-readyset-restraint-comparisons-to-exact-native-atoms) at [W181](https://github.com/vecchioni-lab/NASolve/commit/f27a8dd2c61a6387d1ec8771c607cad43c2c9449).
Cedar integrates the opt-in atom-identity-bound PDB padding comparison. 247 focused source and247 relocated installed checks pass; saved C464/C467 replays preserve legacy outcomes. Rowan separately reports fresh13-component C471 publication and cold relocation selecting actual ReadySet output.
**Limit:** Fixed preparation comparison only; legacy policy exact, no moved-model acceptance or new Willow native run.

<a id="e_ordinary_control_owner_boundary"></a>
### E_ORDINARY_CONTROL_OWNER_BOUNDARY — locate_the_ordinary_reader-control_handoff_without_relaxing_admission

[Evidence contract](topostitch-periodic.md#w182--locate-the-ordinary-control-owner-without-admitting-execution) at [W182](https://github.com/vecchioni-lab/NASolve/commit/999a42ef24d1567a5c16c5e5e4bb6835ddb4f6be).
Three saved-W180 probes plus30 existing typed tests pass (33 total). Public PostMR intake refuses before acquisition/request/process; exact compiled restraint context reproduces; controls cannot enter its grammar; existing synthetic dispatch freezes all4 ordered PHIL files and deliberately returns97 without native execution.
**Limit:** No production change, ordinary admission, native fit or full suite. Next typed request/bundle control role must reconcile generated NCS=False and prove effective native settings; actual parent lineage/motion remain separate.

<a id="e_rendered_cut_browser_access"></a>
### E_RENDERED_CUT_BROWSER_ACCESS — rendered_cut_preview_access_boundary

[Evidence contract](topostitch-periodic.md#w183--retry-the-existing-cut-preview-browser-gate) at [W183](https://github.com/vecchioni-lab/NASolve/commit/db339a05fec0ab3b76aa3b51334a3574c1820366).
Browser inventory found the existing ASU representative preview, but claiming its local file tab was refused by the Browser Use URL policy. No alternate renderer, synthetic packet, model or preference file was created.
**Limit:** No screenshot, interaction, preference download or human review was observed. P02 stays PARTIAL; prior DOM/canvas-double checks are not real-browser qualification.

<a id="e_sibling_plane_neighborhood"></a>
### E_SIBLING_PLANE_NEIGHBORHOOD — saved_sibling_coordinate_neighborhood

[Evidence contract](topostitch-periodic.md#w184--measure-surrounding-dna-shifts-between-completed-plane-trials) at [W184](https://github.com/vecchioni-lab/NASolve/commit/3510a5aeb1a37b0f7e66dd98b579c1ad933d8272).
W184 compares saved C466/C470 siblings in the same frame with867 identical atoms. Tips shift0.05187/0.02914 A; target-ring RMS0.01491/0.01264 A. Nearby sugar/backbone RMS0.00515 versus distant0.00561 A, phosphate0.00535 versus0.00511 A. Four arithmetic controls and independent Gemmi parsing pass; no preferential nearby backbone displacement is demonstrated.
**Limit:** Descriptive rounded PDB coordinates only, no alignment or symmetry-neighbor sampling.41 mapped sites, DX incomplete ring excluded from grouping but in867 total; all B fields differ. No causal/helical metric, new fit, density, ordinary motion or cluster qualification.

<a id="e_independent_pdu_matched_inputs"></a>
### E_INDEPENDENT_PDU_MATCHED_INPUTS — independent_matched_native_trial_input_review

[Evidence contract](topostitch-periodic.md#w185--check-independent-pdu-trial-input-equivalence) at [W185](https://github.com/vecchioni-lab/NASolve/commit/856aeb0d152a80bc3462722e44c6357dbd103b43).
W185 authenticates both real C403/C475 requests:10 checks over41 frozen files pass. Original postmr/model, diffraction, five-cycle settings, v3 runtime/code, projection and terminal fixture agree; only one seven-atom B:4 PDU plane at0.10 A and declared paths differ. Four restored dataset hashes and unchanged selection verify; no native run or child-outcome claim.
**Limit:** Frozen-input equivalence only, not complete environment or child-output/scientific qualification. Resname selector is inspected against exact design using structural parser, not admitted by bounded literal compiler. Historical free-OH fixture remains distinct from later symmetry intent.

<a id="e_captured_control_ordinary_handoff"></a>
### E_CAPTURED_CONTROL_ORDINARY_HANDOFF — explicit_typed_reader_role_through_existing_ordinary_owners

[Evidence contract](topostitch-periodic.md#w186--carry-captured-reader-controls-through-ordinary-preparation) at [W186](https://github.com/vecchioni-lab/NASolve/commit/04d506c5866d9075cfa4076de59fd269ee04f267).
Cedar integrates the explicit authenticated reader-control handoff; duplicate generated NCS=False is suppressed. 558 focused source tests pass; relocated installed 546 pass plus12 fixture-corrected reruns. One Phenix2.2.1-6174 fixed-coordinate capture preserves859 atoms/42 complete monomers/213 terms and all4 effective False settings exactly once.
**Limit:** Python API opt-in; legacy paths unchanged. Synthetic owner/ReadySet transport and real direct native capture are separate proofs. No real complete-parent ancestry, motion, diffraction refinement or full-suite qualification. Willow documents this Cedar feature; it does not duplicate its implementation.

<a id="e_canonical_ordinary_root_replay"></a>
### E_CANONICAL_ORDINARY_ROOT_REPLAY — protected_cold_canonical_postmr_root_readback

[Evidence contract](topostitch-periodic.md#w187--reopen-a-real-canonical-postmr-root-with-the-original-inaccessible) at [W187](https://github.com/vecchioni-lab/NASolve/commit/04d506c5866d9075cfa4076de59fd269ee04f267).
Exact X11_22 PostMR closure:2603 canonical atoms and checksummed observations. Normal schema-2 root writer and cold reopening after dataset renaming pass with original reads/stat denied to fresh Python readers, zero original access attempts. Five source hashes and original refine-001 selection unchanged. The prior stopped copy and a protected legacy negative are retained.
**Limit:** Legacy absolute-only report must preserve its exact dataset-name suffix for root initialization; that is distinct from anchored checkpoint relocation. No ignored declared anchor or resolver patch demonstrated. No checked chemistry/compiled original pair intent, native process, private859-atom equivalence, or whole-history portability.

<a id="e_ordinary_native_window_support"></a>
### E_ORDINARY_NATIVE_WINDOW_SUPPORT — bound_native_support_for_explicit_ordinary_parent_window

[Evidence contract](topostitch-periodic.md#w188--inspect-native-support-across-a-real-preparation-window) at [W188](https://github.com/vecchioni-lab/NASolve/commit/adca2e07c50cb313541918f261c6a4c80ea6745b).
New read-only API:117 source and117 relocated installed tests pass. One actual Phenix2.2.1-6174 capture covers2603 atoms/128 monomers. E9–E13 has102 selected/2501 fixed atoms and16 named crossing terms:2 bonds,8 angles,6 dihedrals. Installed protected cold replay is identical; no coordinates/refinement change.
**Limit:** File multiset inclusion does not prove input role/order or effective-setting equivalence. Zero inherited files/custom requests does not establish absent pairing/interactions. ASU-index support only, not nonbonded/image closure, geometry quality, chemical/motion admission or a merged release.

<a id="e_canonical_window_geometry_baseline"></a>
### E_CANONICAL_WINDOW_GEOMETRY_BASELINE — saved_ordinary_parent_boundary_geometry_baseline

[Evidence contract](topostitch-periodic.md#w189--measure-the-existing-local-and-remote-covalent-baseline) at [W189](https://github.com/vecchioni-lab/NASolve/commit/04d506c5866d9075cfa4076de59fd269ee04f267).
Existing Cedar reader partitions7909 saved scalar rows;10 crossing bond/angle measurements independently reproduce. Boundary links1.59669/1.62668 A, max angle difference2.535 degrees; selected RMS0.01029 A/1.14480 degrees. Remote B1/B2 and C1/C2 strain already exists. Local PNG/SVG/HTML checkout distinguishes original PostMR from selected refined child.
**Limit:** Baseline only: no new native run, code, optimization or acceptance. Nominal ranks are not native energy; six crossing torsions, pucker, density and independent pairing remain unqualified.

<a id="ordinary_source_context_w190"></a>
### ordinary_source_context_w190 — derived_ordinary_source_context

[Evidence contract](topostitch-periodic.md#w190--bind-derived-ordinary-source-connectivity) at [W190](https://github.com/vecchioni-lab/NASolve/commit/776f0c316e06d8198d438a6c39b84e2fef18c82f).
128 source and128 relocated installed checks; default report unchanged; real121 derived standard links match saved native capture and protected cold replay is identical.
**Limit:** Derived canonical original-PostMR connectivity only; checked preparation remains unavailable. No independent experimental topology, pair/stack authority, modified/descendant scope, new native execution or motion admission.

<a id="e_paired_phosphate_spans"></a>
### E_PAIRED_PHOSPHATE_SPANS — shared_offline_paired_phosphate_measurement

[Evidence contract](topostitch-periodic.md#w191--measure-explicit-paired-phosphate-spans) at [W191](https://github.com/vecchioni-lab/NASolve/commit/d50076e92af79e765841f8d4dc1679a059167c8c).
67 source and67 relocated installed checks;34 new cases. Seven public7SDF spans reproduce, localA12/B4=18.1937341137 A; one deleted P leaves six unchanged and one missing. Installed CLI matches after original copied paths disappear.
**Limit:** Identity-image single-model PDB, explicit pairing only. Half-span is not an axis radius. No inferred correspondence, ring-frame/twist qualification, native call, motion or acceptance; H1/H2 partial,H3 open.

<a id="e_simple_twist_reference"></a>
### E_SIMPLE_TWIST_REFERENCE — public_reference_simple_twist_convention

[Evidence contract](topostitch-periodic.md#w192--resolve-the-simple-twist-normal-convention-against-the-reference) at [W192](https://github.com/vecchioni-lab/NASolve/commit/d50076e92af79e765841f8d4dc1679a059167c8c).
Author-required normal orientation fixes3 non-WC failures; all7 corrected1XVK steps match3DNA v2.4.10-2026nov01 at printed precision. Exact7SDG region matches all6 prior pilot steps. Four reference analysis calls, no product change.
**Limit:** Old1XVK web step5 differs0.01 degree from fresh reference.7SDG historicalSI mean32.08 versus current30.36 remains unresolved. No maintained twist/axis metric, global qualification, refinement or coordinates changed.

<a id="e_canonical_simple_twist"></a>
### E_CANONICAL_SIMPLE_TWIST — installed_canonical_simple_twist

[Evidence contract](topostitch-periodic.md#w193--maintain-canonical-simple-step-twist) at [W193](https://github.com/vecchioni-lab/NASolve/commit/80bfb8582f7c60848f5d47ca90bc4bbd8e287100).
96 focused source and 96 relocated installed checks; all 13 saved current-reference public steps match at printed precision. Default P-span report unchanged without Gemmi.
**Limit:** Canonical single-model identity-image PDB only; caller-declared pairing and fit limit. Modified frames, axes, matched-state summaries and historical 7SDG SI provenance remain open. No coordinates, native execution, workflow activation or acceptance.

<a id="e_named_helix_state_comparison"></a>
### E_NAMED_HELIX_STATE_COMPARISON — explicit_named_state_helix_comparison

[Evidence contract](topostitch-periodic.md#w194--compare-explicit-named-helix-states) at [W194](https://github.com/vecchioni-lab/NASolve/commit/ab02a1bd25a6f000d0896e1cf6e46e5510da6c35).
113 focused source and 113 relocated installed checks; five saved reports reproduce. 35 independent P-span delta checks and 30 measured simple-twist changes. Original spans stay within0.001A despite2.288A RMS displacement.
**Limit:** Caller-declared correspondence, canonical identity-image twist and single-model PDB only. Not registered physical equivalence, axis radii, curvature, weighted regional summaries or repair acceptance. No new native run.

<a id="e_declared_regional_twist_summary"></a>
### E_DECLARED_REGIONAL_TWIST_SUMMARY — declared_regional_step_summary

[Evidence contract](topostitch-periodic.md#w195--declare-regional-step-weights-and-retain-coverage) at [W195](https://github.com/vecchioni-lab/NASolve/commit/796af35a5a9f4dc8a40fc970dffa917c2b807dc9).
136 source and 136 relocated installed checks; twelve saved-state summaries reproduce. Positive recovered edge mean change -0.122274 degrees hides the known -2.192997 degree local step departure.
**Limit:** Explicit weights and caller limit only; missing/gap/wrap ambiguity remains unavailable. No modified-frame mapping, axis radius, curvature, exporter, new native run or repair acceptance.

<a id="e_interior_paired_preview"></a>
### E_INTERIOR_PAIRED_PREVIEW — registered_interior_paired_motion

[Evidence contract](topostitch-periodic.md#w196--replay-a-prospective-interior-paired-window) at [W196](https://github.com/vecchioni-lab/NASolve/commit/020aa1ba030cd30a375642f2408a69b6a099449f).
155 source and 155 installed checks. Three fresh zero/signed 5W6W proposals keep two paired flanks and654 atoms fixed;205 move up to0.400A. Source-bound replay, changed-parent and protected-junction refusals qualified.
**Limit:** Direct-input prospective initializer, not ordinary ancestry, native retention or successful geometry repair. Same-Python relocation passes; cross-Python last-bit audit differences refuse despite identical PDB. No native program or old-run reauthentication.

<a id="e_fixed_frame_native_recovery"></a>
### E_FIXED_FRAME_NATIVE_RECOVERY — signed_fixed_frame_native_recovery

[Evidence contract](topostitch-periodic.md#w197--recover-a-signed-interior-window-with-fixed-end-frames) at [W197](https://github.com/vecchioni-lab/NASolve/commit/9ea58d08122e59ca09089f652b823b6f112b57a2).
Three actual Phenix2.2.1-6174 dry-runs and three five-cycle refinements;74 preflight/80 final cold checks.205 interior atoms recover0.142A RMS to0.03163/0.02929A with654 context atoms fixed. All38links/213custom terms/859atoms/7554original observations/389Free retained. Boundary bonds recover; local A12 phosphate-angle error10.15/9.69degrees remains.
**Limit:** Private source-bound canonical synthetic diagnostic, not ordinary ancestry or installed native integration. No complete chemical/experimental acceptance, new symmetry covalent seam or weight tuning. Product code unchanged; no full suite.

<a id="e_native_endpoint_handoff"></a>
### E_NATIVE_ENDPOINT_HANDOFF — native_endpoint_identity_handoff

[Evidence contract](topostitch-periodic.md#w198--keep-native-atom-order-and-movement-scope-together) at [W198](https://github.com/vecchioni-lab/NASolve/commit/da438d6c66f75996d2307852f3818dd1a98d2a64).
141 focused source and141 relocated installed checks;9 saved native stages/63 cold checks match in source/installed Python3.12 and Phenix Python3.11. Raw PDB record and parsed native index bases stay explicit; altered identities/coordinates refuse.
**Limit:** Pure in-memory coordinate handoff, not live model application, native chemistry/ADP/crystal or lifetime authority. Zero new native runs. W196 whole-preview cross-Python replay limit remains; no new disk schema/default/dependency or full suite.

<a id="e_live_preparation_handoff"></a>
### E_LIVE_PREPARATION_HANDOFF — live_native_preparation_handoff

[Evidence contract](topostitch-periodic.md#w199--use-the-installed-handoff-during-live-preparation) at [W199](https://github.com/vecchioni-lab/NASolve/commit/da438d6c66f75996d2307852f3818dd1a98d2a64).
One completed Phenix2.2.1-6174 dry-run and one injected preparation failure;71 cold checks. Three live mapping digests and complete prepared geometry/model/diffraction reproduce saved controls. All bindings restore and both children stop. Zero refinements.
**Limit:** Private boundary qualification only. Failed manager discarded, not rolled back/reused. First missing-dependency startup failure preserved. Maintained one-shot context, retained-file lifetime and ordinary execution integration remain separate; no product/schema change.

<a id="e_maintained_native_preparation"></a>
### E_MAINTAINED_NATIVE_PREPARATION — maintained_native_preparation_context

[Evidence contract](topostitch-periodic.md#w200--maintain-one-shot-native-parent-preparation) at [W200](https://github.com/vecchioni-lab/NASolve/commit/6013c5c8fc0822498778ee117b65602063bd4e1f).
160 focused source+160 relocated installed tests. Installed Phenix2.2.1-6174 completed dry-run and injected preparation failure pass81 cold checks with exact earlier prepared/diffraction parity. One-shot result invalidation and outer cleanup qualified; zero refinements.
**Limit:** Trusted builder still owns actual source/native chemistry/diffraction proof; outer worker owns input/process lifetime and failed-manager disposal. Ordinary execution integration remains separate. Full suite interrupted with5 sandbox process-listing failures,446 passed,15 skipped,133 subtests; no full-suite success.

<a id="e_parent_execution_contract"></a>
### E_PARENT_EXECUTION_CONTRACT — planned_versioned_parent_execution_contract

[Evidence contract](topostitch-periodic.md#w201--identify-the-missing-geometry-only-parent-input-role) at [W201](https://github.com/vecchioni-lab/NASolve/commit/6013c5c8fc0822498778ee117b65602063bd4e1f).
Five cold current Cedar owner controls: old v3 readable, fresh default helper hashes unchanged, extra parent field/proposed policy/untyped sidecar refused. Original inputs/owner unchanged and temporary fixtures removed. Zero native calls.
**Limit:** Named opt-in route and proposed request field are planning only. No new policy/reader/schema/runtime implementation, ordinary parent authority or scientific acceptance. Old policies remain unchanged.

<a id="e_typed_live_collector"></a>
### E_TYPED_LIVE_COLLECTOR — typed_controls_installed_collector_native_diagnostic

[Evidence contract](topostitch-periodic.md#w202--qualify-typed-controls-and-the-maintained-live-collector) at [W202](https://github.com/vecchioni-lab/NASolve/commit/6013c5c8fc0822498778ee117b65602063bd4e1f).
12 cold source checks; one actual Phenix 2.2.1-6174 dry-run and one deliberate preparation failure; 84 cold checks. Four False reader settings requested/interpreted/retained. All three mappings and full prepared geometry, model, fixed inputs, native selection and candidate diffraction reproduce W200 exactly. Six native bindings restored; failed model discarded.
**Limit:** Private source-qualified builder remains; only collector/topology owners are maintained Cedar APIs. Explicit NCS True-to-False change and typed retained-plane provenance are recorded, not retroactively assigned to W200. No refinement, complete chemical qualification, ordinary workflow/lifetime integration or scientific acceptance.

<a id="e_typed_preparation_input_binding"></a>
### E_TYPED_PREPARATION_INPUT_BINDING — maintained_in_memory_typed_preparation_inputs

[Evidence contract](topostitch-preview.md#bind-typed-native-preparation-inputs-w203) at [W203](https://github.com/vecchioni-lab/NASolve/commit/bf12b2adbe65d8a357b54572786b33a9e0f17b3d).
175 source/175 relocated installed tests; 14 real-source cold checks each in source/installed Python3.12 and Phenix Python3.11 with identical output. Existing Cedar owners authenticate typed report/current parent, original ordered PHIL roles and all four False controls; altered bindings/controls and read races refuse. Original temporary input/build/install paths removed.
**Limit:** Immutable byte snapshot only. No native interpretation, chemical/motion/runtime admission, new disk schema, complete native builder, retained lifetime or ordinary dispatcher. Cedar remains an explicit trusted owner dependency, not imported artifact code.

<a id="e_native_parent_service_composition"></a>
### E_NATIVE_PARENT_SERVICE_COMPOSITION — installed_native_parent_service_composition

[Evidence contract](topostitch-periodic.md#w204--compose-the-installed-cedar-parent-service) at [W204](https://github.com/vecchioni-lab/NASolve/commit/bf12b2adbe65d8a357b54572786b33a9e0f17b3d).
W204 composes installed Cedar C509 with W203 binding and W200 transfer. One actual Phenix 2.2.1-6174 dry-run and deliberate pre-transfer failure pass 99 cold checks. All three atom maps, final model/geometry/fixed inputs/native selection and full candidate diffraction reproduce W202 exactly; all four controls False, five outer hooks and Cedar service binding restored. Zero refinements. Initial import-only failure preserved.
**Limit:** Diagnostic outer hooks and observation-only source binding; complete original-source chemical admission and ordinary execution/lifetime composition remain open. No new bend, refinement, runtime default/schema or accepted structure.

<a id="e_source_chemistry_transfer"></a>
### E_SOURCE_CHEMISTRY_TRANSFER — original_source_chemistry_single_interpretation_transfer

[Evidence contract](topostitch-periodic.md#w205--join-source-chemistry-to-candidate-transfer) at [W205](https://github.com/vecchioni-lab/NASolve/commit/bf12b2adbe65d8a357b54572786b33a9e0f17b3d).
W205 joins C510 source chemistry to W204 transfer in one actual Phenix 2.2.1-6174 interpretation: 42 original per-site definitions, eight families and 3451 retained terms MATCH before candidate movement; exact prior final geometry/model/scattering/fixed inputs and all candidate diffraction snapshots survive. One completed dry-run and one source-byte rejection before interpretation/transfer pass 72 cold checks. Profile/server/outer hooks restored, children stopped, zero refinements. All 42 sites retain the explicit missing full formal-charge-readback limitation.
**Limit:** Matched source observations in the canonical same-ASU diagnostic, not independently correct chemistry, full formal-charge qualification, ordinary execution/lifetime authority or a new physical repair. No second interpretation or refinement.

<a id="e_original_native_observation_binding"></a>
### E_ORIGINAL_NATIVE_OBSERVATION_BINDING — opt_in_original_native_observation_binding

[Evidence contract](topostitch-preview.md#bind-the-original-native-observation-w206) at [W206](https://github.com/vecchioni-lab/NASolve/commit/8cbab5c6a6ddd7a775ecb3c93b147ff766f84822).
W206 adds opt-in original native-observation bytes to the existing immutable input bundle. Unique declared source role/anchor/path, non-aliasing, exact size/hash and repeated reads are checked; default None preserves earlier behavior. 191 source/191 fresh relocated installed tests and 16 actual-source checks each in source/installed Python3.12 and Phenix3.11 pass with identical outputs. C510 consumes detached bytes after temporary input removal and still refuses substitution. No new native call or runtime authority.
**Limit:** Detached source bytes only; chemistry revalidation still belongs to Cedar at use. Default None does not request C510 chemistry comparison. No input lease, storage grant, native interpretation, new execution policy or scientific acceptance.

<a id="e_large_fixed_flank_recovery"></a>
### E_LARGE_FIXED_FLANK_RECOVERY — large_fixed_flank_synthetic_recovery

[Evidence contract](topostitch-preview.md#larger-displacement-with-fixed-flanks-w207) at [W207](https://github.com/vecchioni-lab/NASolve/commit/8cbab5c6a6ddd7a775ecb3c93b147ff766f84822).
W207 tests one predeclared +25-degree Cartesian-Y interior profile with both flanks fixed: maximum initial atom displacement4.96184 A;205 movable/654 fixed. One Phenix2.2.1-6174 preflight and five-cycle/100-cap XYZ fit pass39/41 cold checks. Interior RMS1.76560->0.12238 A;boundary bond RMS0.55659->0.01657 A. All859 atoms,124 phosphate atoms,126 sugar signs,38links,213explicit terms,source chemistry and original7554/389 observations/Free retained. A11 OP2-P-O5 angle77.42 vs108deg and A14 O5-C5 bond1.303 vs1.418A remain;synthetic RW/RF0.008515/0.009151 does not establish accepted geometry. Subsequent descriptive measurement distinguishes4.96184 A maximum atom motion from0.25302 A whole205-atom centroid motion and0.88466 A largest pair-centroid motion; no helix centerline is measured.
**Limit:** Partial recovery with unresolved local defects. Canonical same-ASU synthetic diagnostic, not experimental repair or ordinary dispatch; source formal-charge readback limits remain. Historical W197 zero is contextual, not a new matched control.

<a id="e_maintained_parent_builder"></a>
### E_MAINTAINED_PARENT_BUILDER — maintained_source_bound_parent_builder

[Evidence contract](topostitch-preview.md#maintained-source-bound-parent-builder-w208) at [W208](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
W208 maintains SourceBoundParentBuilder beside W200: explicit C512 service and trusted native observers/writer, original source MATCH before transfer, unchanged protected state/topology/proxies/candidate diffraction, first-error invalidation.217 source/217 relocated installed tests and54 actual-native cold checks pass. Actual dry-run exactly reproduces W207; intentional post-parent failure performs zero transfer and exposes no builder result. Earlier last-bit cell-representation refusal is preserved; raw metric changes are bounded below1e-10 with10-decimal canonical cell representation only. No ordinary dispatch or new refinement.
**Limit:** Trusted worker observation readers remain explicitly source-qualified dependencies. Builder evidence and W200 completion are both required; neither grants chemical/scientific/ordinary runtime authority. Shared early entry/dispatch remains Cedar-owned and unimplemented here.

<a id="e_w207_saved_maps"></a>
### E_W207_SAVED_MAPS — W207_saved_local_map_inspection

[Evidence contract](topostitch-preview.md#w207-saved-map-check) at [W207](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
Read-only W207 saved-map inspection passes46 checks on2 arrays/44 backbone atoms, preserving7554 F/SIGF/Free tuples and389 Free flags. A11 O5-prime generator/recovered difference samples+0.948/-0.215 own-map sigma;A14+8.268/+0.982. Ordinary-map samples are higher at both misplaced sites. Red-at-atom alone misses important local geometry; no detector threshold or experimental claim.
**Limit:** Posthoc slices through known residual vectors on one recovered synthetic endpoint. Model-assisted maps include Free; no new controls, fitting, coefficients, causal attribution, candidate ranking or sigma calibration.

<a id="e_c516_native_entry_handoff"></a>
### E_C516_NATIVE_ENTRY_HANDOFF — Cedar_owner_qualified_parent_entry

[Evidence contract](topostitch-preview.md#cedar-native-entry-handoff-c516) at [W208](https://github.com/vecchioni-lab/NASolve/commit/7ed50ffab8ecfcd232a50abfda41c45e9cf545ce).
Cedar C516 owns validation/finalization/one pending process ordering. Owner-qualified actual success and post-parent failure match W208 model/restraints/source chemistry/mappings and all three diffraction snapshots;3 early hooks+2 observers restore, processes stop. Zero refinement; ordinary dispatcher remains false.
**Limit:** Cedar owner validation consumed as linked evidence; Willow verifies the referenced W208 prior hashes but does not claim another independent native run. Shared versioned source/motion request is still pending.

<a id="e_local_torsional_diagnosis"></a>
### E_LOCAL_TORSIONAL_DIAGNOSIS — Read-only local chemical energy profiles

[Evidence contract](topostitch-periodic.md#w209w210--local-torsional-alternatives-after-backbone-recovery) at [W209](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
38 cold checks; exact W207 endpoint native energy/gradient,31 explicit-point energy evaluations and two congruent local chain alternatives. A11 truth-assisted angle108.33°, A14 remains94.79°.
**Limit:** Truth-assisted placement is diagnostic only; full-region directional derivative discrepancy and earlier failed closures remain explicit. No optimization or ordinary authority.

<a id="e_intrinsic_local_alternatives"></a>
### E_INTRINSIC_LOCAL_ALTERNATIVES — Frozen intrinsic chemistry/work comparison

[Evidence contract](topostitch-periodic.md#w209w210--local-torsional-alternatives-after-backbone-recovery) at [W210](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
48 predeclared local alternatives retain chain lengths/126 sugar signs.7165 original work amplitudes,389Free excluded, fixed scale/direct n_gaussian. A11+60° improves both declared scores; A14 original/+90° remain a tradeoff.26 cold checks,zero refinements.
**Limit:** Synthetic atomic amplitude comparison, not likelihood/experimental significance. Coarse grid, unresolved A14 bond, no winner adoption or combined site fit.

<a id="e_local_seeded_recovery"></a>
### E_LOCAL_SEEDED_RECOVERY — Four-arm local recovery after intrinsic initialization

[Evidence contract](topostitch-periodic.md#w211w212--local-corrections-survive-matched-refinement) at [W212](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
Each seed repairs its own shoulder. Both give A11/A14 angles107.96/103.06degrees, O5-C5 lengths1.398/1.455A, RMS/max generator error0.0290/0.1211A. Original205/654mask,859atoms,38links,213terms,126sugar signs,7554/389data retained.38+40 checks per pair and28 cross-arm checks. Complete local phosphate readback: all4bonds/6angles at each repaired site within2native sigmas, unchanged targets; no extra native calls.
**Limit:** Synthetic same-ASU diagnostic; residual A14 and inherited geometry outliers remain. No full stereochemistry, general/experimental repair, ordinary workflow or automatic selection.

<a id="e_ordinary_binding_trace"></a>
### E_ORDINARY_BINDING_TRACE — Same-parent motion/source replay and ordinary identity boundary

[Evidence contract](topostitch-periodic.md#w213--trace-the-ordinary-receiving-boundary-without-invented-ancestry) at [W213](https://github.com/vecchioni-lab/NASolve/commit/86dd2ef5654a9cd7d90497acc1e3b192bc172bc4).
18 cold checks replay W207/W208 canonical motion and W206 typed source exactly. Construct registration exists; genuine run report/checkpoint ancestry does not. W173 refuses missing report. Current Cedar3ordinary owner functions match W201 exactly; no duplicate panel.
**Limit:** No W174 checkpoint authority is fabricated from diagnostics or unrelated fixtures. Cedar versioned typed geometry-parent request, qualified callbacks and lifetime consumer remain required.

<a id="e_real_canonical_parent"></a>
### E_REAL_CANONICAL_PARENT — Real checkpoint/source binding and intent audit

[Evidence contract](topostitch-periodic.md#w214w215--real-checkpoint-and-dictionary-only-parent-binding) at [W214](https://github.com/vecchioni-lab/NASolve/commit/81bf2fbe3d374be77563b192009797e3db2a0c78).
18 cold checks bind the exact 2603-atom/128-residue PostMR root, original observations and inventory. No coordinate or checkpoint writes. Frozen recipe has no independent pairing/movable region;55 saved coordinate guesses remain inferred evidence.
**Limit:** Root-only replay, not the full historical tree. No prospective child, registered motion or ancestry for private W208. No exhaustive claim about external design documents.

<a id="e_dictionary_parent_binding"></a>
### E_DICTIONARY_PARENT_BINDING — Explicit controls-only native-source input binding

[Evidence contract](topostitch-periodic.md#w214w215--real-checkpoint-and-dictionary-only-parent-binding) at [W215](https://github.com/vecchioni-lab/NASolve/commit/81bf2fbe3d374be77563b192009797e3db2a0c78).
225 source/225 relocated installed passes,19 real-source checks and Phenix Python3.11 parity. One fixed-coordinate Phenix2.2.1-6174 capture, zero refinement. Shared CedarC526 typed source, four False controls, no invented restraints; default literal policy remains strict.
**Limit:** Opt-in input binding, not chemistry/motion/ordinary execution authority. Source-only artifact does not declare a movable region. Full-suite environment failures are separately recorded.

<a id="e_local_proposal_consumer"></a>
### E_LOCAL_PROPOSAL_CONSUMER — Maintained explicit intrinsic shoulder proposal

[Evidence contract](topostitch-preview.md#propose-an-intrinsic-local-backbone-orientation-w216) at [W216](https://github.com/vecchioni-lab/NASolve/commit/5d64849a1cec8b87fd127b78d292cfc6e97fd8e9).
247source/247relocated installed tests;48historical states replay within0.001830A of full-native W210 inputs.857/859atoms fixed per proposal; six chain distances and relative C4handedness retained. Source/installed outputs agree; Python3.11 serializes identical candidates and consumes frozen full-precision points with exact audit replay.
**Limit:** Proposal only, not native recovery or admitted motion. Independent3.11 regeneration differs by2.56e-15A and cannot claim equal report hashes. Canonical local heavy atoms only; no new default, optimizer, experimental ranking or global chemistry acceptance.

<a id="e_maintained_local_recovery"></a>
### E_MAINTAINED_LOCAL_RECOVERY — Installed local seed native recovery receiving check

[Evidence contract](topostitch-periodic.md#w217--recover-installed-local-proposals-after-pdb-rounding) at [W217](https://github.com/vecchioni-lab/NASolve/commit/5d64849a1cec8b87fd127b78d292cfc6e97fd8e9).
One completed zero-cycle preflight/one five-cycle fit;24/25cold checks. A11/A14 angles108.10/102.87degrees, O5-C5 lengths1.400/1.454A. All4P bonds/6P angles per site within1.77native sigmas.859atoms,205/654mask,38links,213terms,126sugar signs,7554/389data retained. Final RMS/max residual0.02783/0.11760A to synthetic generator.
**Limit:** Canonical same-ASU synthetic receiving diagnostic, not a new angle sweep, experimental ranking, ordinary workflow or whole-model acceptance. Initial PDB difference0.002237A and final difference0.01361A from private W212 combined control; no superiority claim from tiny R changes.

<a id="e_explicit_displacement_metrics"></a>
### E_EXPLICIT_DISPLACEMENT_METRICS — Maintained explicit weighted displacement measurement

[Evidence contract](topostitch-preview.md#measure-explicit-region-displacement-w218) at [W218](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
310source/310relocated installed tests.18source/19installed/19PhenixPython3.11saved-endpoint checks; serialized summaries identical. W207 start centroid0.25302A vsRMS1.76560A/max4.96184A. Existing masks/bounds/fixed atoms retained; explicit positive weights supported.
**Limit:** Read-only arithmetic requires caller-bound identity and common physical frame. No alignment, crystallographic unwrapping, mass/pair inference or centerline. Neither stress target has run.

<a id="e_centroid_stress_failure"></a>
### E_CENTROID_STRESS_FAILURE — Predeclared10Acentroid stress and rejected bounded recovery

[Evidence contract](topostitch-periodic.md#w219--a-true-10-å-centroid-stress-case-fails-bounded-recovery) at [W219](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
Initial centroid10A/RMS11.123A/max17.857A; longest O3-P10.285A. One preflight/one five-cycle fit retain original atoms,chemistry,mask,data. Four boundary lengths shrink to1.746/1.834/1.700/1.589A; final centroid7.776A/RMS9.756A/max18.486A.
**Limit:** RECOVERY REJECTED: A11C1 sugar sign+2.33475 to-2.14440A^3; chain bond18.92sigma/angle32.19sigma; final RW/RF.3670/.4148. Original reviewer refuses, separate negative readback preserved. No retry, ordinary workflow, accepted closure or5Acenterline test.

<a id="e_collective_path"></a>
### E_COLLECTIVE_PATH — Read-only collective path with explicit raw derivative failure

[Evidence contract](topostitch-periodic.md#w220w221--whole-residue-path-and-the-existing-corrected-force-owner) at [W220](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
55read-only calls,one zero-cycle native preparation;126 sugar signs retained over five poses; raw energy2.378e6 to12518 and max chain link10.285 to1.620A;28cold checks.
**Limit:** 24raw derivative comparisons fail; no optimizer, fit, new coordinate write or accepted repair.

<a id="e_corrected_force_readback"></a>
### E_CORRECTED_FORCE_READBACK — Existing corrected plane forces explain raw diagnostic discrepancy

[Evidence contract](topostitch-periodic.md#w220w221--whole-residue-path-and-the-existing-corrected-force-owner) at [W221](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
Exact saved plane proxies/source-native mapping and existing both-first-planes correction resolve24/24 endpoint comparisons at unchanged tolerances; max error0.000851.
**Limit:** Cold saved-plane reconstruction only. Actual refinement already uses correction; no product defect/fix or live collective optimizer qualification. W209 raw record preserved.

<a id="e_live_collective_forces"></a>
### E_LIVE_COLLECTIVE_FORCES — Qualify the existing live corrected collective callback

[Evidence contract](topostitch-periodic.md#w222w225--corrected-collective-warm-start-and-matched-receiving-refinement) at [W222](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
55read-only native geometry calls,31cold checks,24strict absolute0.001derivative comparisons pass; same energies and existing correction.
**Limit:** No maintained6Doptimizer, fit or scientific closure.

<a id="e_collective_warmstart"></a>
### E_COLLECTIVE_WARMSTART — Record a capped whole-pair geometry warm-start

[Evidence contract](topostitch-periodic.md#w222w225--corrected-collective-warm-start-and-matched-receiving-refinement) at [W223](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
20iterations/24optimizer/78total geometry calls;20cold checks.126sugar signs/seven complete pair shapes retained; flank links1.606–1.617A.
**Limit:** Iteration cap, not convergence. Geometry-only return near source;31bonds/38angles>4sigma,6/8touch moving atoms. No fit or new-placement proof.

<a id="e_staged_recovery"></a>
### E_STAGED_RECOVERY — Refine the collective seed through the matched original protocol

[Evidence contract](topostitch-periodic.md#w222w225--corrected-collective-warm-start-and-matched-receiving-refinement) at [W224](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
One preflight/one5cycle fit;24/25cold checks plus11protocol/retention checks.126sugar signs retained; flank1.612–1.621A; chain max2.75/2.59sigma; RW/RF.007123/.007274; centroid/RMS/max.00266/.02072/.05907A.
**Limit:** Synthetic staged recovery only.26bonds/32angles>4sigma overall; three moving terms remain, including newly worsened A12sugar angle. Original W219failed endpoint retained; no experimental/symmetry closure.

<a id="e_centroid_path_bound"></a>
### E_CENTROID_PATH_BOUND — Measure the necessary fixed-flank path-length budget

[Evidence contract](topostitch-periodic.md#w222w225--corrected-collective-warm-start-and-matched-receiving-refinement) at [W225](https://github.com/vecchioni-lab/NASolve/commit/fd01e6916a4220d25697f842c7f8860d0e42baf7).
Original seven pair-center path21.057A; requested+10Acentroid needs>=29.011A(+37.77%); actual initializer40.421A. Five math controls, no native call.
**Limit:** Necessary bound on explicit present-atom pair centers only; no helix axis, DNA elasticity, stacking, curvature calibration or sufficient feasibility. No window/amplitude search.

<a id="e_native_collective_trial"></a>
### E_NATIVE_COLLECTIVE_TRIAL — Installed bounded six-parameter optimizer contract

[Evidence contract](topostitch-preview.md#run-a-bounded-collective-trial-w226) at [W226](https://github.com/vecchioni-lab/NASolve/commit/1eb58fac2771f8d2bc07fbfd90e366583ad00be6).
378 source and378 relocated-installed tests;26cold native checks. Installed Phenix2.2.1-6174 reproduces all24W223optimizer evaluations,20accepted steps and final coordinates/energies exactly.77callbacks/80outergeometry calls, two strict derivative audits and exact baseline restoration. No new fit or modelwrite.
**Limit:** Caller owns source/chemistry/forces/lifetime. Same frozen canonical synthetic trajectory; cap is not convergence, no serialized-endpoint or ordinary/scientific admission. Full suite deferred to merge gate under coordinator direction for focused evening work.

<a id="e_core_displacement_subset"></a>
### E_CORE_DISPLACEMENT_SUBSET — Measure an explicit core inside the full validated motion mask

[Evidence contract](topostitch-preview.md#keep-the-measured-core-fixed-when-a-window-expands-w227) at [W227](https://github.com/vecchioni-lab/NASolve/commit/761f43982fe1bec85e119c64277abccaeda6dda2).
14fail-before cases;392source/392relocated-installed passes.21readback checks each in source,installed3.12andPhenix3.11. Four saved endpoints retain exact default/core reports; W219core205atoms10Aversus whole287atoms7.142857A. Full mask and fixed-coordinate checks remain active.
**Limit:** Read-only metrics, not automatic window expansion, physical feasibility, motion permission, axis definition or a new repair. No force/native call; prior W226native qualification retains its frozen installation. Complete suite deferred to merge gate.

<a id="e_registered_phosphate_reader"></a>
### E_REGISTERED_PHOSPHATE_READER — Cedar registered continuation observation through the shared graph owner

[Evidence contract](topostitch-periodic.md#w228--review-the-shared-registered-phosphate-reader) at [W228](https://github.com/vecchioni-lab/NASolve/commit/761f43982fe1bec85e119c64277abccaeda6dda2).
20canonical and16original-checkpoint cold checks. Declared forward/inverse symmetry distances agree; shipped frame2.794915Aversus directASU21.894628A. Original run_002/refine-0052.824291Aand its own2.825Anonbonded-only record remain separate; native reference groups and all source hashes/timestamps unchanged.
**Limit:** Cedar source-frame observation only. No Willow product patch/merge, native calculation, coordinate change, force or recut-frame qualification, chemical admission or automatic adoption.

<a id="e_wider_window_scope"></a>
### E_WIDER_WINDOW_SCOPE — Frozen route-scope preflight for the same205atom core

[Evidence contract](topostitch-periodic.md#w229--the-current-interior-window-cannot-simply-grow) at [W229](https://github.com/vecchioni-lab/NASolve/commit/761f43982fe1bec85e119c64277abccaeda6dda2).
13cold checks including3anchor-release refusals. The only declared interval preserving the205atom core and both flanks is the original seven pairs; cap7to9returns the same window. Actual Bchain has seven residues. No candidate coordinates/native calls/fits.
**Limit:** Existing diagnostic scope only, not physical impossibility of periodic/coupled extension. Boundaries unknown and pairing incomplete; different C539canonical source cannot supply unverified image/motion authority.

<a id="e_internal_stacking_placement"></a>
### E_INTERNAL_STACKING_PLACEMENT — Read-only canonical ring placement through existing helical frames

[Evidence contract](topostitch-preview.md#measure-internal-stacking-placement-w230) at [W230](https://github.com/vecchioni-lab/NASolve/commit/3c6c3f9115190068c43c34c7158b8e9584f83a16).
13fail-before regressions;116source/116relocated installed passes.96coldchecks in each saved-model readback and exact report parity. Initial10Atranslation retains plane angles but lateral offset rises3.50to10.53A; staged recovery3.48A. No native run or modelwrite. One complete Willow checkpoint suite:2481passed,3skipped,234passing subtests; source c4b95b20b1d045c5f06a9572c3774b3da952c6a2.
**Limit:** Canonical identity-image scope and caller-declared pairs; no ring-overlap, stacking-energy, acceptance or junction movement grant. Three skipped software cases remain unqualified; no new native scientific experiment.

<a id="e_crossover_window_context"></a>
### E_CROSSOVER_WINDOW_CONTEXT — Exact source/image context before coupled junction motion

[Evidence contract](topostitch-periodic.md#w231--distinguish-the-central-crossover-from-a-stacked-duplex-step) at [W231](https://github.com/vecchioni-lab/NASolve/commit/3c6c3f9115190068c43c34c7158b8e9584f83a16).
22coldchecks. Canonical seam O3-P2.794915Aand ring-plane81.9763deg; independent observed-ring fit81.9773deg. Outer A8-A9/A15-A16links1.614036/1.620926A. Exact forward/inverse image and P/OP1/OP2 retained.
**Limit:** Source-bound geometry only, not new pairing, stacking force, junction mobility, public periodic helical API or scientific acceptance. No modelwrite/nativecall/fit. Cedar C543 remains separately owner-reported.

<a id="e_narrow_backbone_scope"></a>
### E_NARROW_BACKBONE_SCOPE — Exact numbered-child backbone-only candidate scope

[Evidence contract](topostitch-periodic.md#w232--bind-a-six-atom-connecting-backbone-scope) at [W232](https://github.com/vecchioni-lab/NASolve/commit/3c6c3f9115190068c43c34c7158b8e9584f83a16).
23coldchecks;6selected/856held atoms, true manual-001/refine-005lineage, authenticated child-native capture, fixed-sugar and >2Amotion refusals. All44planarity/57parallelity terms fixed. No displacedmodel/nativecall/fit.
**Limit:** Candidate feasibility constraint only; current child already closed1.620183A. Full image-force restart and narrow recovery from original2.824Aancestor remain open. Prep-only reader not bypassed; no general descendant admission or scientific acceptance.

<a id="e_stacking_comparison"></a>
### E_STACKING_COMPARISON — Existing named-state comparison with optional stacking changes

[Evidence contract](topostitch-preview.md#compare-internal-stacking-between-named-states-w233) at [W233](https://github.com/vecchioni-lab/NASolve/commit/9d6711767e61ca5a53ea837bd5768eb0b10ac933).
9fail-before regressions;125source/125relocated installed;254cold checks per context across6saved comparisons with exact parity. Directed adjacency, separate strand coverage and partial plane-angle/distance availability retained. ActualPDUrings stay unsupported;7P-span changes/8of12strand steps.
**Limit:** Read-only caller-declared correspondence; no alignment, overlap, scientific acceptance, new force/native run or full-suite repeat. W230complete-suite result stays bound to its earlier checkpoint.

<a id="e_narrow_backbone_donor_graft"></a>
### E_NARROW_BACKBONE_DONOR_GRAFT — Diagnostic donor-coordinate graft onto the fixed ancestor context

[Evidence contract](topostitch-periodic.md#w234--a-closed-seam-can-still-strain-the-fixed-sugar-boundaries) at [W234](https://github.com/vecchioni-lab/NASolve/commit/9d6711767e61ca5a53ea837bd5768eb0b10ac933).
22 cold checks; six donor XYZ records only, 856 fixed atoms and all source occupancy/ADPs retained. Seam 2.82429 to 1.62018 A, but fixed-sugar C3-O3 reaches 1.64882 A (16.45 sigma) and C4-C5 1.44481 A (-9.60 sigma). Three relative chirality signs and all available stacking descriptors retained. One diagnostic PDB, zero native calls/refinements.
**Limit:** Not an accepted repair or independently optimized placement; donor whole-model geometry cannot be transplanted without boundary relaxation. Does not prove the six-atom window infeasible. Complete image forces and constrained recovery remain Cedar-owned next gate.

<a id="e_narrow_backbone_native_closure"></a>
### E_NARROW_BACKBONE_NATIVE_CLOSURE — Complete native image forces in one bounded six-atom geometry trial

[Evidence contract](topostitch-periodic.md#w235--close-the-local-symmetry-connection-with-all-rings-held) at [W235](https://github.com/vecchioni-lab/NASolve/commit/9d6711767e61ca5a53ea837bd5768eb0b10ac933).
One complete Phenix2.2.1-6174 geometry-only execution using installed Cedar C545 and existing Willow masked driver. 50 iteration cap, 53 optimizer calls, 277 evaluations; initial/full/rounded 18-axis derivative audits pass. Seam 2.82429 to 1.61303 A with 856 atoms/BQ held; boundary bonds 1.51179/1.44006 A. 34 cold checks; local bond/angle max0.389/1.553 sigma, seam0.503/0.733 sigma. Three-model/five-action ChimeraX headless check passes.
**Limit:** Not converged: explicit iteration cap. Local/seam torsion deviations up to2.25/2.94 sigma remain. No new diffraction refinement, map or full packing readback, general repair, ordinary admission or scientific acceptance. Raw model/results local only.

<a id="e_narrow_backbone_receiving_preflight"></a>
### E_NARROW_BACKBONE_RECEIVING_PREFLIGHT — Fresh candidate capture and matched complete-force receiving dry runs

[Evidence contract](topostitch-periodic.md#w236--bind-the-saved-candidate-to-matched-receiving-preflights) at [W236](https://github.com/vecchioni-lab/NASolve/commit/9d6711767e61ca5a53ea837bd5768eb0b10ac933).
Fresh candidate-bound native capture and inherited-frame checks pass. Two complete Phenix2.2.1-6174 dry runs restore all image terms, exactly six selected atoms and held B/Q, identical1785work/124Free arrays. Fresh raw native targets reproduce W235 source and rounded endpoint within1e-8.17cold checks. Earlier parser-only failure and oversized wildcard-mask refusal preserved; zero fits.
**Limit:** Diffraction fits held for Rowan coordination, not technical admission failure. Final data selection/scaling, packing/maps, residual torsions and scientific acceptance remain open. Dry-run R values are not final comparisons. No new product patch or numbered checkpoint ancestry.

<a id="e_local_closure_fixed_map"></a>
### E_LOCAL_CLOSURE_FIXED_MAP — Original checkpoint map held fixed while viewing the geometry-only proposal

[Evidence contract](topostitch-periodic.md#w237--inspect-the-local-proposal-in-the-fixed-original-map) at [W237](https://github.com/vecchioni-lab/NASolve/commit/9d6711767e61ca5a53ea837bd5768eb0b10ac933).
Existing installed inspection/array/renderer owners; exact refine-005 model/map pins and saved unfilled map settings.18atoms including6moving,31contour meshes,14cold embedding/source checks. P/OP2 proposed positions sample more positive original difference density; weak/negative ordinary-map support remains. No new coefficients or fit.
**Limit:** Ordinary model-assisted source maps include Free-R; descriptive inspection only, not independent validation, optimization objective or noise classifier. Candidate has no map. Browser rendering untested; static figure visually checked. Historical generation lacks a modern complete producer receipt.

<a id="e_atomic_accepted_endpoint"></a>
### E_ATOMIC_ACCEPTED_ENDPOINT — Atomic optimizer completion guards

[Evidence contract](topostitch-preview.md#admit-only-accepted-atomic-trial-endpoints-w238) at [W238](https://github.com/vecchioni-lab/NASolve/commit/66f785979b0effaf6a875610a6d11e18fbdceb41).
Five fail-before rejection regressions plus unchanged-start control;398 source/398 relocated installed focused tests. Full suite:2491passed,3skipped,234subtests and5sandbox process failures; exact5 pass permitted focused replay. Seven cold checks authenticate existing W235 accepted endpoint under stricter guards.
**Limit:** No new native optimizer or diffraction run; successful report shape/forces unchanged. Three skipped tests remain unqualified; full invocation was not clean, failures resolved separately. No scientific acceptance.

<a id="e_staggered_duplex_recut"></a>
### E_STAGGERED_DUPLEX_RECUT — Synthetic integrated representative and phosphate-intent regression

[Evidence contract](topostitch-periodic.md#w239--regress-explicit-staggered-duplex-recuts) at [W239](https://github.com/vecchioni-lab/NASolve/commit/0fa2b6643da26977c568528d25126f07d0e7d57a).
171 focused tests pass, including one-pair stagger in P43 and R3:H through existing registered preview, phosphate intent and complete coordinate/tensor frame. Both route images, source identity, unchanged context, P/OP1/OP2 and noOP3 retained.
**Limit:** Tests/docs only. No automatic correct-duplex discriminator, atom writer, native tensor serialization or end-to-end live repair qualification. Local native copy precision finding remains an explicit P03 gate; manuscript data excluded.

<a id="e_registered_phosphate_entry"></a>
### E_REGISTERED_PHOSPHATE_ENTRY — Installed explicit registered-phosphate native execution

[Evidence contract](topostitch-periodic.md#w240--reach-registered-phosphate-refinement-through-the-installed-product) at [W240](https://github.com/vecchioni-lab/NASolve/commit/b75a16274fccc51dc11528cf15897664821bac63).
261 focused source and 261 source-independent installed checks; changed-plan fail-before regression. Final installed CLI completes Phenix 2.2.1-6174 preflight plus one cycle, exactly reproducing source full-precision points/PDB. All862 atoms,856 fixed,BQ,1909 ordered indices and124 Free flags retained;33 complete seven-term gradient calls. Common native F/SIG normalization is audited.
**Limit:** Software qualification only: O3-P1.945A, phosphate oxygen angles65.042/154.648deg, Rwork/Rfree0.315017/0.363246. Standalone Willow requires compatible explicit Cedar modules. No full-suite repeat, guessed partner, whole-ASU writer, automatic fallback, campaign promotion or scientific acceptance; native job relocation unqualified, private science excluded.

<a id="e_seeded_receiving_weight_audit"></a>
### E_SEEDED_RECEIVING_WEIGHT_AUDIT — Two complete matched-protocol native receiving fits and weight audit

[Evidence contract](topostitch-periodic.md#w241--compare-geometry-seeded-and-direct-native-receiving) at [W241](https://github.com/vecchioni-lab/NASolve/commit/5bbe2230c74df9aacacc533d8d7f11b8bb2d3493).
Two Phenix2.2.1-6174 preflights and five-cycle fits through W240. Geometry seed retains O3-P1.613075A, oxygen angles107.179/109.761deg; original start remains1.819145A and74.607/149.406deg. All862 atoms,856 fixed,BQ,1909 observations/124Free preserved;148/139 complete-force calls. Existing term reader compares116 values/12 handedness checks. Fixed-source density display reuses existing meshes; ChimeraX1.12 headless initial view and rendered figure checked.
**Limit:** Same declared protocol, not a fixed objective: initial effective native diffraction weights309.164 vs0.585627; seeded motion only0.00658A. Native norm-ratio and3.5–4.5A scale adaptation explain the confound despite optimize_xyz_weight=False. Seeded seam torsions2.955sigma, Rwork/Rfree.311730/.368844; no density acceptance, general repair, extra fit, full-suite repeat or public scientific payload.

<a id="e_native_weight_observation"></a>
### E_NATIVE_WEIGHT_OBSERVATION — Maintained read-only printed native XYZ weight observer

[Evidence contract](topostitch-preview.md#observe-printed-native-xyz-weights-w242) at [W242](https://github.com/vecchioni-lab/NASolve/commit/5f3ecb451a4f6771a3645f8dc4db9e88cfff06d4).
278 focused source/278 isolated installed tests;17 distinct reader cases. Source12,installed13,stdlib-only13 saved-log checks match all10 previously measured W241 cycle weights exactly. Pinned SHA, ordered cycle/single-summary and completion checks retain raw printed strings/line numbers and rounded products. Original build source gone; Python3.10 syntax and installed-source parity verified.
**Limit:** No native execution/hook/parameter change, fixed-mode admission, inferred policy or scientific acceptance. Printed values are rounded; equal printed weights cannot prove equal objectives. Cedar fixed-unit one-cycle counted scope is not five-cycle Willow qualification. No full-suite repeat or generated scientific data in Git.

<a id="e_cartesian_adp_return"></a>
### E_CARTESIAN_ADP_RETURN — Bounded native tensor-return comparator

[Evidence contract](topostitch-preview.md#preserve-cartesian-adps-through-native-return-w243) at [W243](https://github.com/vecchioni-lab/NASolve/commit/5f5c129b439452256e71d3e03dc6bcbeb10404b8).
293 focused source/293 isolated installed tests;15 new cases. Both real1271/1275-atom return failures reproduce on old code and pass source/installed/relocated cold replay. Six Cartesian components use absolute1e-12A^2 tolerance in an exact native cell/group/orthogonalization frame. Max differences7.11e-15/5.33e-15A^2, independent cctbx agreement3.56e-15A^2. Twelve deliberate1e-4A^2 changes reject; source ANISOU/BQ bytes exact and two862-atom isotropic controls preserved.
**Limit:** Return comparator only; no force/native parameter changes. Native state receipts add frame and ADP audit; fresh jobs required, old receipts unchanged. Zero new native preflights/fits by Willow; Rowan owns live qualification. No re-read scattering qualification of export, whole-ASU tensor gate, full-suite repeat, manuscript edits or committed private data.

<a id="e_live_anisotropic_return"></a>
### E_LIVE_ANISOTROPIC_RETURN — Coordinated real-data native return and export qualification

[Evidence contract](topostitch-periodic.md#w244--audit-coordinated-live-anisotropic-phosphate-returns) at [W244](https://github.com/vecchioni-lab/NASolve/commit/5f5c129b439452256e71d3e03dc6bcbeb10404b8).
Rowan completed four Phenix 2.2.1-6174 three-cycle/six-atom fits with Cedar C547 and installed W243. Bonds 1.604866–1.613413 Å; oxygen angles 104.290–112.008 degrees; all eight local terms within 1.82 sigma. All 1271/1275 reread Cartesian tensors within 8.89e-15 Å², original ANISOU/BQ and measured/Free membership retained. Linden independently verified 84 frozen-file hashes, candidate/source/runtime bindings and exact saved frame/observations/atom inventory. Cedar C547 is pinned at 43bec537e68ec7f0ee6db185564c4fa1577f40da. An explicit matched fixed-unit bond-only/complete comparison gives O3′–P–O5′ 95.19/102.46 degrees against 104 degrees; six printed weight summaries and initial/data bindings checked. Released-link control opens to 3.261 Å.
**Limit:** Initially healthy explicitly registered cuts; no general separated-seam repair, full-ASU scattering/serialization, scientific acceptance, checkpoint promotion or fixed-objective evidence. No new Willow native run or full suite. Private coordinates/reflections/receipts remain local. Two-crystal one-junction-at-a-time scope only; simultaneous two-junction native refinement remains a separate open gate. Fixed-unit diagnostic controls do not qualify the different W241 initialization experiment or add a supported product mode.

<a id="e_processed_3lna_v51_observation"></a>
### E_PROCESSED_3LNA_V51_OBSERVATION — Coordinated processed-file annotation observation

[Evidence contract](topostitch.md#coordinated-phosphate-recut-follow-up) at [W244](https://github.com/vecchioni-lab/NASolve/commit/5f5c129b439452256e71d3e03dc6bcbeb10404b8).
Cedar/Rowan reports processed 3LNA V51 comparison complete: annotation NOT RETAINED. All 58 ordinary steps, 1271 sites, coordinates, B/Q and six U components preserved; no long steps, maximum 1.6214 Å. Entire submitted 80-row connection table absent, including nine phosphate covale rows and both cross-copy links. Reported symmetry contacts match declared relative operators and distances 1.60946/1.60802 Å.
**Limit:** Coordinated Cedar observation, not an independent Willow reread. Exact input provenance is retained by Cedar in the private manuscript packet. Curator action and independent 5LNA return remain open. Missing annotation is not a chemical nick; preserved geometry does not establish annotation retention. No rerun, new task, milestone closure or change to native/physical evidence.

<a id="e_saved_scattering_binding"></a>
### E_SAVED_SCATTERING_BINDING — Read-only saved-preview/scattering composition

[Evidence contract](topostitch-preview.md#observe-scattering-for-a-pinned-saved-recut-w245) at [W245](https://github.com/vecchioni-lab/NASolve/commit/b86ffd5391e453da20533d4e90355f41a60938a4).
Six fail-before boundary cases; 208 source and 208 isolated installed tests. Exact receipt binds explicit/forest image choices and declared continuations to the existing independent sampled scattering observer. Wrong pin, drift and mismatched calculation refuse. Relocated packet replay, original build removal, installed/source parity, Python 3.10 syntax and 222-file archive relocation hashes pass.
**Limit:** Additive schema-1 read-only observation wrapper; no old packet/API/default changes, native force, model writer, coordinate repair, scientific acceptance or new Phenix execution. Sampled Gemmi neutral-atom and float32 tensor limits remain; complete reciprocal-space, serialized model and whole-ASU gates remain open. Initial installed fixture closure omitted relative test imports, corrected without product changes; failed log retained. No full suite for isolated composition.

<a id="e_two_route_representative_observation"></a>
### E_TWO_ROUTE_REPRESENTATIVE_OBSERVATION — Read-only paired-route source/recut comparison

[Evidence contract](topostitch-periodic.md#w246--observe-both-declared-r3-routes-in-one-saved-recut) at [W246](https://github.com/vecchioni-lab/NASolve/commit/b86ffd5391e453da20533d4e90355f41a60938a4).
Four saved-packet observations: unchanged and compound recut for each R3 source. 82 selected atoms/four canonical residues; all 1271/1275 atoms retained, 1189/1193 representatives fixed. All 1484/2375 supplied HKLs evaluated; unchanged controls zero, recut relative complex Fcalc L2 1.466618e-9/1.531780e-9. Both declared links become local with preserved image-aware distances, exact graph inverse and full labelled orbit inventory. Real chemical boundaries and source hashes preserved.
**Limit:** PDB working derivatives, not direct V51 evaluation. Gemmi 0.7.5 neutral sampled scattering/float32 tensors, no native run, serialized model, adopted ASU, force, coupled refinement or scientific acceptance. Local HTML hashes/links pass; browser file-protocol restriction prevented interactive revalidation. W241/W242 comparison and Cedar restart remain separate.

<a id="e_serialization_readback_observation"></a>
### E_SERIALIZATION_READBACK_OBSERVATION — Diagnostic source-bound serialization and independent native readback

[Evidence contract](topostitch-periodic.md#w247--qualify-serialization-precision-before-a-recut-writer) at [W247](https://github.com/vecchioni-lab/NASolve/commit/b86ffd5391e453da20533d4e90355f41a60938a4).
12 Gemmi and12 independent Phenix2.2.1-6174 readbacks. Full-precision CIF loops retain represented XYZ/U exactly in Gemmi; native numerical U readback within3.56e-15 Å². All1271/1275 ordered identities, anisotropic inventories, B/Q and cells/groups retained. Default mmCIF fails predeclared1e-6 tensor bound for both recuts; failed attempt retained. Both declared links retain image-aware lengths but remain external intent, not coordinate annotations.
**Limit:** Diagnostic exports only, no production writer or native fit. Native source-to-full-CIF Fcalc differs about2e-8 because source states pass through Gemmi float32. Initial native harness sorting mismatch retained and corrected with explicit order/label checks. Connection records, polymer/entity identity, whole-ASU adoption, native-cell authority, graph import and scientific acceptance remain separate.

<a id="e_serialized_recut_observer"></a>
### E_SERIALIZED_RECUT_OBSERVER — Maintained exact-bound serialized-model observation

[Evidence contract](topostitch-preview.md#inspect-a-serialized-recut-against-its-saved-source-w248) at [W248](https://github.com/vecchioni-lab/NASolve/commit/3f8627b62dd5e594390b525823d973555a383905).
237 focused source/237 relocated installed checks;29 new cases,24 initial fail-before. Exact receipt/export pins, complete identity permutation, explicit numeric precision, B/Q/modes/cell and separate declared-link geometry. All12 W247 cases reproduce exactly between source and installed, including2 expected default-mmCIF tensor-bound failures. All60 backbone links are observed: old2 image joins become local and6 other links acquire image offsets in each recut.
**Limit:** Read-only schema1 observation; no writer, structural/scattering acceptance, connection-table verification, polymer/entity/sequence or native full-precision authority. W247 independent Phenix readback reused unchanged; no new native fits. Full-suite attempt interrupted by coordinator:285passed/1skipped,5 sandbox process-control failures, no full pass or rerun.

<a id="e_full_precision_boundary_metadata"></a>
### E_FULL_PRECISION_BOUNDARY_METADATA — Original-mmCIF graph/metadata diagnostic with independent native readback

[Evidence contract](topostitch-periodic.md#w249--carry-the-whole-boundary-graph-in-full-precision-mmcif) at [W249](https://github.com/vecchioni-lab/NASolve/commit/3f8627b62dd5e594390b525823d973555a383905).
Four diagnostic originals/recuts retain all1271/1275 original atom IDs/names, B/Q, modes/multiplicity and full-precision U. A1C3T stays A1C3T; explicit Cedar alias only binds working graph to original.62sites/60edges:4paths58ordinary+2seams become8paths54ordinary+6seams. All80/87 original connection rows, including71/74H-bonds, transported;6/5 rows added because one5LNA boundary already explicit. Native direct Fcalc recut relativeL2 1.051516e-15/7.995454e-16, unchanged0. Both annotation-only negatives preserve exact native Fcalc but source-bound Cedar comparison detects missing/wrong image.
**Limit:** Local diagnostic, no maintained writer/adopted ASU/deposition-ready output or native fit. PDB working receipts are not reused for changed original sources; new exact source/alias/frame bindings. First files and iotbx scalar-category formatting failure retained, then separate format retry. Original paper models untouched. General metadata/alias/multiblock import, inverse edits, whole-refinement lifecycle and physical acceptance stay open.

<a id="e_phased_phosphate_admission"></a>
### E_PHASED_PHOSPHATE_ADMISSION — Optional phased input/actual-objective guard with source and installed native dry-runs

[Evidence contract](topostitch-preview.md#admit-experimental-phases-and-fixed-scattering-w250) at [W250](https://github.com/vecchioni-lab/NASolve/commit/dd7c242a036cb7947a73bafabedc8977b644cce9).
213 source and 213 relocated installed tests, one skip each;108 phosphate cases, two real API fail-before controls,214 relocated installation hashes. Phenix2.2.1-6174 source/installed preflights retain859 fixed-scattering atoms,1151 exact original F/SIGF/HKL/HL quartets and59 original Free reflections; source PDB byte-identical. Native target MLHL, disjoint fixed groups, no anomalous refinement. Both native frames retained; maximum length/angle/matrix differences1.43e-14A/2.85e-14degrees/4.27e-14A. Explicit phased-only1e-10 arithmetic allowance, unchanged1e-12A2 CartesianADP bound and historical strict default. Alder independently passes8714 cold checks.
**Limit:** Admission-only real native scope: zero coordinate-target gradient calls and no phased fit at W250. Actual target/array/species guards are implemented and tested; W251/W252 separately record the subsequent installed trial. Hg/HG refusal retained and fixed by Cedar C550; strict-frame refusal retained before numeric qualification. Real parent isotropic, anisotropic behavior unit-qualified. No general phased data conversion, inferred scattering, density/geometry acceptance, two-cut execution, checkpoint or campaign adoption. Full suite not rerun; native-job portability not claimed; private inputs/results excluded from Git.

<a id="e_phased_phosphate_output"></a>
### E_PHASED_PHOSPHATE_OUTPUT — One completed output-only phased fit and retained failed original

[Evidence contract](topostitch-periodic.md#w251w252--separate-native-output-completion-from-local-repair) at [W252](https://github.com/vecchioni-lab/NASolve/commit/2ad835900cb3e42fea6ce0df86a9b2b87248a712).
213 source/213 relocated installed tests, two skips; native PHIL fail-before/pass-after and installed pass. Actual Phenix2.2.1-6174 replay completes with 97 MLHL target admissions/94 gradient requests and97 complete image-force gradient calls. Exact W251 raw atom records, inputs, controls and prepared state;859 atoms/853fixed,1151observations+HL/59Free, fixed scattering and thermal state preserved. Native written-model and return guards pass. Independent Alder return audit passes4720 cold checks; full-precision O3-P=1.997399A, same severe local strain.
**Limit:** Technical completion only. O3-P remains1.9966A and OP2-P-O5 is58.15degrees; no healthy closure, density or scientific acceptance. Native adaptive weighting retained; no grid or wider mask. W251 remains failed; first W252 host-dependency refusal and two validation-environment failures retained. Full suite deferred; generated science excluded; no native-job portability claim.

<a id="e_phased_geometry_bound"></a>
### E_PHASED_GEOMETRY_BOUND — Single composed native geometry+tether diagnostic; failed last-step audit and cold necessary-distance bound

[Evidence contract](topostitch-periodic.md#w253--audit-a-motion-limited-geometry-trial-without-claiming-an-optimum) at [W253](https://github.com/vecchioni-lab/NASolve/commit/2ad835900cb3e42fea6ce0df86a9b2b87248a712).
One original-parent six-role trial with held rings and0.5A tether;12accepted steps/14optimizer evaluations then motion-bound rejection.236total evaluations; initial/full/rounded derivatives pass6.70e-5 versus1e-3.1789independent checks; live state/source unchanged. Lastaccepted O3P1.616792A, C3O3 1.487373A, OP2PO5 85.662degrees; no candidate. Three-state859atom ChimeraX1.12 headless comparison and13link/hash/syntax checks pass.
**Limit:** Failed optimizer, not a constrained boundary optimum or convergence. Rejected proposal absent; violating atom unknown. Necessary three-ideal reach bound exceeds cap by only0.010985A, soft illustrative envelopes fit; not feasibility proof or permission to expand. Significant residual angle/attachment strain remains. Explicit frozen Alder native_crystal extension, no merge; no diffraction objective/new refinement/FFT or scientific acceptance. Generated science remains local; full integration suite pending.

<a id="e_failed_proposal_observation"></a>
### E_FAILED_PROPOSAL_OBSERVATION — Read-only additive atomic objective-failure observation

[Evidence contract](topostitch-preview.md#observe-a-failed-atomic-proposal-without-promoting-it-w254) at [W254](https://github.com/vecchioni-lab/NASolve/commit/d6445d80337882b18bf2ab9636593e9eb238f2fa).
274 source/274 relocated installed passes, one skip each;83trial cases including9new cases. Both public rejection cases fail on previous code.216installation files verified after build/original install paths gone;Python3.10 syntax and installed help pass. Snapshot precedes objective call; digests/source index/norm/bound retained with zero extra evaluations and no full array. Independent cold interface review finds no blocker.
**Limit:** Synthetic/software and installation qualification only; no fresh native execution or restored W253 rejected point. Observation is separate from evaluated/accepted state and does not identify the cause of arbitrary objective errors. Original failure, successful reports, optimizer-only failures, numerical policy and collective trials unchanged. No request migration or scientific acceptance; full suite pending before merge.

<a id="e_feasible_cap_diagnostics"></a>
### E_FEASIBLE_CAP_DIAGNOSTICS — Coordinated native cap/feasible-step and read-only derivative evidence

[Evidence contract](topostitch-periodic.md#w255--record-the-coordinated-cap-and-feasible-step-diagnostics) at [W255](https://github.com/vecchioni-lab/NASolve/commit/7c2e1c41d969db7b047b242d847bf18ace49b531).
2A cap comparison stops27accepted/29calls with OP2next2.0491108A vsaccepted1.9719141A;1797cold+21term checks. Separate projected diagnostic stops100iterations/209search calls,residual5.1565;3154cold checks.75-evaluation feasible-basis audit reproduces saved state and passes4.963e-5. Alder pure helpers53focused/99adjacent/53installed and531cold replay assertions; independent Willow review resolved collapsed-probe/partial-evidence defects.
**Limit:** Coordinated evidence only; no Willow optimizer integration or new Linden native run. Neither endpoint converged; centered full-precision probes unavailable and rounded PDB outside cap. New opt-in endpoint contract, actual serialized-state qualification and chemistry review remain separate gates; no candidate/adoption, cap grid, mask expansion or diffraction receiving.

<a id="e_original_cif_source_context"></a>
### E_ORIGINAL_CIF_SOURCE_CONTEXT — Maintained read-only original-mmCIF source context

[Evidence contract](topostitch-periodic.md#w256--preserve-original-cif-precision-in-a-maintained-recut-source-context) at [W256](https://github.com/vecchioni-lab/NASolve/commit/484a4c414e70b601a137d83e5c2105fd95f3ebb5).
217source/217relocated installed checks;206installation files verified,Python3.10 syntax/installed cut-preview help. Four original3LNA/5LNA controls retain1271/1275atoms,explicit A1C3T→ACL working mapping,raw original XYZ/U and byte document; compiled values exactly equalW249expected states. Source frame has distinct original binding. Attached definitions/category layouts retained; supplied symmetry table checked. The complete Willow suite ran: 2,688 passed, four skipped and 234 subtests passed; five campaign-process tests failed because sandbox process inspection/signaling was denied. Those same five passed with permission (2.48 s), unchanged source. This clears all 2,693 tests across the run and retry, not a single clean full invocation or a combined-branch integration result. Hazel exact-hash cold review: no blocking finding.
**Limit:** Compatibility binding is not independent producer proof or alias chemistry approval. No annotation/path validation, writer, native interpretation, edited-child rebinding or adoption. Prior W248 input scope/default callers unchanged. First missing-build-dependency-path failure retained; no native rerun; combined-branch integration remains open. P03 remains partial.

<a id="e_original_cif_path_projection"></a>
### E_ORIGINAL_CIF_PATH_PROJECTION — Read-only original-labelled declared-path projection

[Evidence contract](topostitch-periodic.md#w257--account-for-original-sites-and-every-declared-backbone-edge) at [W257](https://github.com/vecchioni-lab/NASolve/commit/dc50cf4e92dce776b67ca92bbe9a7713406b35bb).
121focused source/121relocated installed; full Willow2705passed/4skipped/234subtests. Hazel missing-entity position-collision finding reproduced and fixed; reviewed final source/install bytes match and all four replays repeat exactly.206relocated files hash-match. Four3LNA/5LNA controls exactly reproduceW249: all1271/1275atoms,62nodes/60edges;4paths58ordinary2boundary→8paths54ordinary6boundary. Missing/partial/colliding original sites, branches, cycles refuse; original boundary intent and unregistered atom IDs retained.
**Limit:** Graph projection not source entity/sequence semantics or all-annotation coverage. No original struct_conn rewrite, new chemical bond/nick, output chain/entity assignment, model writer, native run or receiving acceptance. Full suite is Willow-only, not combined-branch integration. Component-position and missing-entity collision failures plus fixture/harness failures retained; generated science excluded from Git.

<a id="e_original_cif_connection_transport"></a>
### E_ORIGINAL_CIF_CONNECTION_TRANSPORT — Maintained original connection endpoint transport

[Evidence contract](topostitch-periodic.md#w258--retain-original-connection-rows-and-physical-endpoints) at [W258](https://github.com/vecchioni-lab/NASolve/commit/03bb5a2e00b313432a1908418d853df160d9b202).
143focused source/143relocated installed;208installation-file hashes;full Willow2727passed/4skipped/234subtests. Four original3LNA/5LNA controls preserve80/87rows,71/74H-bonds;14/15endpoint references change while physical endpoints agree within5.03e-15 A. Explicit blank/unknown and missing polymer-locator review defects reproduced/fixed. No writer/native call.
**Limit:** Read-only all-struct_conn endpoint transport, not chemical/sequence semantics, new annotation creation, output label assignment, native force activation or scientific acceptance. Third partners and unresolved rows retained; original document owns other categories. Explicit compatible Cedar owner required; no combined-branch release. Fixture and local doc-writer failures retained; final sealed same-source replay verified.

<a id="e_alder_seed_receiving_coordinated"></a>
### E_ALDER_SEED_RECEIVING_COORDINATED — Coordinated Alder source-bound seed receiving status

[Evidence contract](topostitch-periodic.md#w258--retain-original-connection-rows-and-physical-endpoints) at [W258](https://github.com/vecchioni-lab/NASolve/commit/f3ee67b604c4e1a51d958b550993f467ef48ea3e).
Alder handoff atf3ee67b6 and receiving commit09a972b6 report a separately source/chemistry-qualified constructed seed surviving the exact W252 receiver: P-O3 1.618to1.615A,C3-O3 1.454to1.448A; other853coordinates and allB/Q/fprime/fdoubleprimeheld. Rwork/Rfree0.3081/0.3427 and weak/negative maps. Broader858DNAatom42group XYZ/groupB comparison has completed zero-cycle MLHL/FreeR/fixedHg initialization only.
**Limit:** Coordinated reports and exact Alder handoff readback, not independent Willow native replay. Optimizer iteration-limit verdicts unchanged; no selected parent, fdp or broad optimization executed. Rowan/Alder own next optimization-stage admission. No Cedar/Alder implementation merged into Willow.

<a id="e_original_cif_polymer_coverage"></a>
### E_ORIGINAL_CIF_POLYMER_COVERAGE — Maintained original polymer coverage observation

[Evidence contract](topostitch-periodic.md#w259--preserve-declared-polymer-coverage-and-unmodeled-positions) at [W259](https://github.com/vecchioni-lab/NASolve/commit/d9a24fd914c9cb9cf9d9baf8959fdf0454f63476).
168 focused source and 168 relocated installed checks; 210 installation-file hashes. Full Willow: 2752 passed, 4 skipped, 234 subtests. Four original 3LNA/5LNA controls each retain 62 declared/observed positions, no unresolved/unmodeled positions and exact W258 connection reports. Synthetic controls cover unmodeled positions, alternative monomers, shared entities, conflicting labels and unregistered polymers; Rowan uncertainty regression fixed. No writer/native call.
**Limit:** Read-only relational coverage, not chemical truth or output entity assignment. Author numbering and canonical sequence text remain unvalidated. Missing tables unavailable; geometric cuts cannot infer nicks. Explicit compatible Cedar source required; no combined-branch release. Scientific artifacts excluded from Git.

<a id="e_original_cif_sequence_text"></a>
### E_ORIGINAL_CIF_SEQUENCE_TEXT — Maintained original literal/canonical sequence-text observation

[Evidence contract](topostitch-periodic.md#w260--keep-literal-sequence-canonical-parents-and-recut-paths-distinct) at [W260](https://github.com/vecchioni-lab/NASolve/commit/66e9760ed3d728fe2639d0962ba43ec11c59f104).
225 focused source and 225 relocated installed checks; 210 installation hashes. Full Willow2786 passed/4 skipped/234 subtests. Four original controls preserve exact W259 report digests: all four literal entity texts match, two canonical texts match and two remain unavailable because modified-parent fields are absent. Multi-parent expansion, quoted-null lookalikes and source drift guarded. Compact 82/75-category inventory exposes six TLS groups per source plus assembly/reference dependencies. No native run or writer.
**Limit:** Original text/declaration consistency only, not chemical truth or output entity assignment. Missing, unknown, conflicting and multi-parent evidence remains unresolved; standard-ID chemistry not revalidated. Author numbering, complete category/reference transformations and deposition fragment encoding remain open. Scientific payloads local, excluded from Git; explicit compatible Cedar owner required.

<a id="e_original_cif_fragment_lineage"></a>
### E_ORIGINAL_CIF_FRAGMENT_LINEAGE — Maintained original CIF fragment lineage

[Evidence contract](topostitch-periodic.md#w261--carry-fragment-lineage-without-inventing-full-oligo-identity) at [W261](https://github.com/vecchioni-lab/NASolve/commit/d05bbfb9e540284a85f04ed72fd7294e4eb848a8).
158 focused source and 158 relocated installed checks, two subtests and 212 installation-file hashes. Four real controls retain 62 sites,60 edges and exact W259 coverage digests; four source paths become eight recut paths. ASU target reuse stays neutral across reserialization. No native job or writer.
**Limit:** Registry-only mappings do not verify an independent oligo target; physical copy/nick/repeat phase and output entity/assembly/TLS policy remain open. Generated science excluded from Git.

<a id="e_original_cif_target_document"></a>
### E_ORIGINAL_CIF_TARGET_DOCUMENT — Actual target-document binding through existing registration

[Evidence contract](topostitch-periodic.md#w262--bind-the-actual-target-without-claiming-physical-oligo-placement) at [W262](https://github.com/vecchioni-lab/NASolve/commit/6afba5df69af25d3a6b1804a58c3278c74b973fe).
169 focused source and 169 relocated installed checks, two subtests and 212 installation-file hashes. Eleven missing-API regressions now pass. Exact target-document binding rebuilds existing registration with original source polymer roles; all target codes retained. Four real default reports equal W261 exactly. Known ASU target reuse remains neutral; no writer or native job.
**Limit:** Document/registration consistency is not physical oligo/copy/nick proof or verification of cited external reference content. No output entity/reference policy, TLS/assembly transform or writer; generated science stays local.

<a id="e_original_cif_reference_ranges"></a>
### E_ORIGINAL_CIF_REFERENCE_RANGES — Source reference ranges through recut fragments

[Evidence contract](topostitch-periodic.md#w263--preserve-source-reference-ranges-without-inventing-database-alignment) at [W263](https://github.com/vecchioni-lab/NASolve/commit/635171a0419c9887f1bf404760d9d6489a114d9c).
184 focused source and184 relocated installed checks,two subtests and212 installation-file hashes. Four real controls retain four reference ranges and62 positions; source cuts have four segments,recuts ten across eight paths. Every segment retains align_id/ref_id; W262 fragment hashes exact. Explicit scheme resolves unknown atom insertion fields without rewriting; unknown/reversed/unmodeled cases stay reviewable. No database interpolation,native call or writer.
**Limit:** Source membership only; author numbering has a narrow scope and database correspondence is not inferred. New entity/chain/alignment identifiers, TLS/assembly transformation and writer remain open. Scientific payloads local.

<a id="e_original_cif_tls_transport"></a>
### E_ORIGINAL_CIF_TLS_TRANSPORT — Uniform-image declared TLS transport

[Evidence contract](topostitch-periodic.md#w264--carry-declared-tls-without-inventing-new-motion-groups) at [W264](https://github.com/vecchioni-lab/NASolve/commit/5f0dbcb4afe726b853b402424d450507331a329f).
200 focused source/200 relocated installed checks,two subtests,214 installation-file hashes. Four real controls: original6 uniform TLS groups,recut2 uniform/4 mixed.18 complete read-only Phenix2.2.1-6174/cctbx comparisons bound raw U transport to5.33e-15 A2 and Python/native agreement to3.55e-15 A2. Separate default-trace reinterpretation changes source TLS U up to2.46919 A2; raw S retained. Mixed groups not split or transported; no refinement or writer.
**Limit:** Raw nine-component S convention only; source provenance/positivity, native trace-default equivalence, mixed-group shared parameters, uncertainties and writer remain open. Scientific payloads local.

<a id="e_original_cif_tls_inspection"></a>
### E_ORIGINAL_CIF_TLS_INSPECTION — Shared original TLS motion and public read-only membership inspection

[Evidence contract](topostitch-periodic.md#w265--inspect-shared-original-tls-membership-after-a-recut) at [W265](https://github.com/vecchioni-lab/NASolve/commit/6e90105f8c2b12a5444578dd1ba356087ece79a8).
225 focused source/225 relocated installed checks,two skips/two subtests each;214 installed-file hashes. Full Willow2853 passed,4 skipped,234 subtests. Installed ordinary viewer reproduces exact W264 3LNA report after staged input/package relocation:4 mixed/2 uniform TLS groups,738 unique mixed members,1271 atoms. Separate complete Phenix2.2.1-6174 shared-original-motion diagnostic:4 groups,8 derived images,82 moved members; max per-atom U error3.55e-15 A2. No independent parameters,native fitting or writer.
**Limit:** Per-atom TLS field preservation is not unique inter-atom covariance or native parameter tying. One representative preview only; source/preview/owner hashes and explicit precision bounds required. Browser visual render unverified after local URL policy refusal. Existing unshipped DP/DZ/5CM provenance sidecars reported separately; no packaging change. Scientific payloads local. Planning audit: per-atom U does not uniquely identify inter-atom covariance. Curated/depositor operation IDs2/3 differ in3LNA; mixed-image paths3/6 prevent a generic one-transform-per-path rewrite. No assembly-set equivalence tested.

<a id="e_original_cif_assembly"></a>
### E_ORIGINAL_CIF_ASSEMBLY — Original assembly/image-reference observation

[Evidence contract](topostitch-periodic.md#w266--resolve-assembly-images-from-their-actual-matrices) at [W266](https://github.com/vecchioni-lab/NASolve/commit/6322b479539815128febb307a143a092648d15cd).
268 focused source/268 relocated installed checks;216 installed-file hashes. Four original/recut3LNA/5LNA controls preserve fragment digests. Each generator retains1271/1275 atoms; recuts have8 paths,10 image/asym partitions,mixed paths3/6. Actual curated/depositor2/3 IDs resolve separately from matrices; raw-to-exact rounding is explicit. Raw H G^-1 endpoint preservation within1.59e-14 A. Exact installed relocated3LNA replay; no native/full-suite repeat.
**Limit:** Single operator IDs only; raw matrices never snapped. Curated/depositor namespaces and supporting declarations remain distinct. No total-ADP/full assembly-set qualification, output entities, native refinement or writer; scientific payloads local.

<a id="e_original_cif_assembly_view"></a>
### E_ORIGINAL_CIF_ASSEMBLY_VIEW — Source-bound ordinary assembly inspector

[Evidence contract](topostitch-periodic.md#w267--inspect-actual-assembly-references-beside-the-existing-3lna-cut) at [W267](https://github.com/vecchioni-lab/NASolve/commit/7ff57017bd1aba8ac5d776f8838f68aef9f3bc8c).
158 focused source/158 relocated installed checks, two existing skips each; 216 installed files. Actual installed 3LNA inspector embeds the exact W266 report, 1271 atoms and mixed paths3/6 after input/build/install relocation. Default scene equality, input drift, binding and CLI checks pass; inline JavaScript syntax passes, browser rendering unverified.
**Limit:** Optional additive original_cif_assemblies scene member. ASU canvas only, not expanded biological assembly; original raw matrices and exact matched images remain separate. No writer, total-ADP/full-instance qualification, native fit, full-suite repeat or scientific acceptance. Scientific HTML/evidence local only.

<a id="e_assembly_instance_adp_audit"></a>
### E_ASSEMBLY_INSTANCE_ADP_AUDIT — Finite original assembly/deposited-ADP coverage audit

[Evidence contract](topostitch-periodic.md#w268--separate-finite-assembly-coverage-deposited-adps-and-tls-motion) at [W268](https://github.com/vecchioni-lab/NASolve/commit/7ff57017bd1aba8ac5d776f8838f68aef9f3bc8c).
Four exact original/recut LNA controls retain3813/3825 labelled assembly instances. Raw deposited-U transport max1.07e-14 A2; skipping tensor rotation produces6.51/4.87 A2 errors. Full exact C3 set closure observed with246 permuted instance labels; partial generator82missing/82extra and one-atom cell shift3missing/3extra correctly fail. Original ADPs/TLS-derived U kept separate; prior W249 native evidence hash-verified, not rerun.
**Limit:** Evidence-only diagnostic, not new maintained API. Finite-set closure only for these declared C3 assemblies/recuts; rounded raw matrices separately measured. No physical unique-atom/biological acceptance, inferred TLS residual, writer, output labels, new native run or product-code/test/install changes.

<a id="e_assembly_instance_observer"></a>
### E_ASSEMBLY_INSTANCE_OBSERVER — Bounded source-bound assembly instance and deposited-ADP observer

[Evidence contract](topostitch-periodic.md#w269--maintain-bounded-instance-and-deposited-adp-observation) at [W269](https://github.com/vecchioni-lab/NASolve/commit/05bde4790e013e79f841f3649a372211bbcc22fe).
172 focused source/172 relocated installed checks, two existing skips each; 216 installed-file hashes. Eight missing-API regressions reproduced. Four actual W268 controls match exact source/assembly/scalar hashes,3813/3825 instance counts and deposited-U metrics. Complete installed relocated3LNA report exact. Duplicate multiplicity, unresolved/partial generators, unwrapped shifts, mixed/isotropic modes, source races and damaged partitions/tensors qualified.
**Limit:** Additive read-only schema1 API in existing assembly owner; default W266 and W267 unchanged. Deposited U never replaced by or added to TLS. Finite labelled set is not physical/biological identity or an output policy. No model writer, output labels, native run, full-suite repeat or migration; science local only.

<a id="e_whole_asym_eligibility"></a>
### E_WHOLE_ASYM_ELIGIBILITY — Whole-asym no-write eligibility and construct declaration contract

[Evidence contract](topostitch-periodic.md#w270--bound-the-first-writer-route-without-assigning-an-r3-nick) at [W270](https://github.com/vecchioni-lab/NASolve/commit/05bde4790e013e79f841f3649a372211bbcc22fe).
Four saved original/recut LNA eligibility checks plus one nonidentity in-memory3LNA whole-A preview (16nodes). Whole-asym/TLS uniformity passes unchanged/whole-A; eight-path cuts fail on A/B/D and4TLS groups. Inventory covers66/59 coordinate categories plus2attached definition blocks each,82/75 category occurrences. Source ASU target/copy distinguished from full physical strands; R3 nick remains unassigned.
**Limit:** Evidence/planning only, no new maintained API or writer. Uniform membership is not output-category/TLS/native qualification. Original operators and source declarations preserved; no physical copy/repeat/nick inference, entity assignment, coordinate output or native run. Science local; W269 install/test qualification unchanged.

<a id="e_whole_asym_output_plan"></a>
### E_WHOLE_ASYM_OUTPUT_PLAN — Whole-asym field/category output plan and native TLS convention counterexample

[Evidence contract](topostitch-periodic.md#w271--plan-output-fields-and-separate-native-tls-interpretation) at [W271](https://github.com/vecchioni-lab/NASolve/commit/05bde4790e013e79f841f3649a372211bbcc22fe).
82/75 original category occurrences have explicit output actions;27 sensitive columns per source are null/absent. 3LNA supplied polymer mass center matches within3.73e-7 A and changes15.9132 A under whole-A recut. Two new native synthetic controls: raw TLS invariant1.11e-16 A2; nonzero-trace x rotation changes native S33 interpretation3.66519 A2, zero-trace control2.22e-16 A2. Prior R3 native controls reused, not rerun.
**Limit:** No product writer or model output; raw source S and deposited tensors unchanged. Source R3 special case is not arbitrary-rotation/native restart approval. Source COM convention qualified only for all-present polymer atoms with unit occupancy. No full suite/install repeat for unchanged product code.

<a id="e_whole_asym_draft"></a>
### E_WHOLE_ASYM_DRAFT — Source-bound whole-asym in-memory CIF draft and independent native readback

[Evidence contract](topostitch-periodic.md#w272--prepare-and-read-back-a-whole-asym-cif-draft) at [W272](https://github.com/vecchioni-lab/NASolve/commit/a8a96c1b40c48baab8c161b5ad17d0de24e5da62).
185 focused source/185 relocated installed,2 skips each;218 installed files. Five missing-API and four pre-guard metadata regressions demonstrated. Exact installed3LNA document/report after relocation. New whole-A draft retains1271 atoms and re-expresses327 deposited U tensors;3813 serialized assembly instances per namespace retain endpoints within4.27e-14 A. Complete Phenix2.2.1-6174 native readback XYZ1.07e-14 A/U3.55e-15 A2;1484-index relative Fcalc4.28e-15. No fit or native TLS restart.
**Limit:** Expert in-memory draft with explicit category-retention review, not an ordinary writer/deposition or native-restart approval. Existing connection rows only; complete graph coverage remains open. Scientific artifacts local, original sources unchanged;327 output tensors re-expressed without added TLS U.

<a id="e_whole_asym_backbone_coverage"></a>
### E_WHOLE_ASYM_BACKBONE_COVERAGE — Read-only exact-draft backbone coverage and discriminating controls

[Evidence contract](topostitch-periodic.md#w273--account-for-serialized-backbone-links) at [W273](https://github.com/vecchioni-lab/NASolve/commit/a8a96c1b40c48baab8c161b5ad17d0de24e5da62).
Exact W2723LNA draft:all60 declared backbone edges covered (51ordinary-only,7both,2explicit-only),58ordinary/9explicit;Cedar CHECKED,zero unmatched/sequence conflicts. Distances1.59909–1.62140A;source/output distance change<=3.33e-15A and phosphate-angle change<=3.41e-13deg. Four discriminating controls;source/draft untouched. No native repeat.
**Limit:** One bound actual draft and declared graph;no generic writer,force activation,physical nick assignment or new native/refinement acceptance. Full-suite attempt interrupted at1417pass/1skip/234subtests on coordinator instruction,not a completed full-suite qualification.

<a id="e_serialized_backbone_coverage"></a>
### E_SERIALIZED_BACKBONE_COVERAGE — Maintained source-bound public-reader coverage observer

[Evidence contract](topostitch-preview.md#account-for-serialized-backbone-links-through-cedar-w274) at [W274](https://github.com/vecchioni-lab/NASolve/commit/b45e2ba06a3039da4a3935408aea5e328cb18bfb).
197source/197relocated installed,2skips each;218files;12missing-API failures plus one tuple/list round-trip failure corrected. Actual public-reader60-edge report equals W273 within6.66e-16A/2.84e-14deg and is exact after package/input relocation. Wrong original frame flags edge90. No native/model output.
**Limit:** Explicit Cedar C578 reader binding required;single model/no registered alternates;coverage is not geometry/coordinate acceptance,force activation,nick assignment or output authorization.

<a id="e_whole_asym_export"></a>
### E_WHOLE_ASYM_EXPORT — Immutable diagnostic export and exact regenerated replay

[Evidence contract](topostitch-preview.md#save-and-replay-an-immutable-whole-asym-export-w275) at [W275](https://github.com/vecchioni-lab/NASolve/commit/4e106e111b089c935a9f1bcb51908a461349943b).
203source/203relocated installed,2skips each;218files;six missing-API failures demonstrated. Actual9artifact3LNA export retains1271atoms/60declared links and exactly reproduces W272 native-tested CIF bytes. Source and installed replay regenerate identical model/reports after relocation;existing output,source drift,missing coverage,rehash tampering and interrupted publication qualified. No native/refinement/checkpoint.
**Limit:** Expert supported-scope diagnostic export with caller-reviewed metadata,not a CLI/checkpoint/native-restart or physical-cut approval. Mixed paths/nick phase and persistent GUI remain open;scientific files stay local. Rowan read-only review found no diagnostic blocker; atomic completed-receipt publication and trusted digest admission are required before an automated consumer watches for completion. Current loader rejects damaged receipts.

<a id="e_atomic_export_receipt"></a>
### E_ATOMIC_EXPORT_RECEIPT — Atomic diagnostic completion receipt and historical replay

[Evidence contract](topostitch-preview.md#save-and-replay-an-immutable-whole-asym-export-w275) at [W276](https://github.com/vecchioni-lab/NASolve/commit/6f6c644fe601823ff314bc097b8dbc4b692b5fd0).
Three fail-before publication regressions;206source/206relocated installed,2skips each;218files. Actual W275 packet replays with old source/build/package paths removed. Same canonical receipt bytes; source inputs unchanged; no native call.
**Limit:** Atomic receipt visibility only, not whole-packet power-loss durability or scientific acceptance. Automated trusted-digest handoff/CLI wiring next.

<a id="e_export_command_handoff"></a>
### E_EXPORT_COMMAND_HANDOFF — Explicit command producer/consumer export handoff

[Evidence contract](topostitch-preview.md#export-and-replay-through-the-cut-preview-command-w277) at [W277](https://github.com/vecchioni-lab/NASolve/commit/2a14f7ea437d492911b42956db1c45e35c4c345b).
63source/63relocated installed;two CLI failure regressions before adapter. Producer digest survives relocation/removal of original fixture paths; changed receipt rejected; legacy preview tests pass and installed command help includes new flags. No native run.
**Limit:** Explicit diagnostic export/replay only. Inspector consumption, checkpoint/native restart and mixed-image output remain open.

<a id="e_export_inspector"></a>
### E_EXPORT_INSPECTOR — Read-only trusted saved-export inspector

[Evidence contract](topostitch-preview.md#inspect-a-verified-saved-export-w278) at [W278](https://github.com/vecchioni-lab/NASolve/commit/6b0997d1e407d06e6886072befe611caa478b142).
22source/22relocated installed,2skips each;four fail-before regressions. Installed asset/source hashes exact; JavaScript syntax passes. Actual 3LNA1271-atom working view verifies frozen export; packet unchanged. No native call.
**Limit:** Working-preview display, not serialized-CIF coordinates. No fresh browser render, checkpoint/native restart or scientific approval.

<a id="e_export_restart_readiness"></a>
### E_EXPORT_RESTART_READINESS — Read-only original/recut native restart readiness

[Evidence contract](topostitch-preview.md#native-restart-readiness-after-export-w279-audit) at [W279](https://github.com/vecchioni-lab/NASolve/commit/6b0997d1e407d06e6886072befe611caa478b142).
Exact 3LNA original/export each have 1271 atoms/anisotropic rows and six pdbx TLS groups; residual flag null. Matching deposited reflection CIF exists, with multiple blocks and free-status rows. Existing C560/C563-C568/C578 contracts reviewed. No native run, model change or parent fabrication.
**Limit:** Observation file present, but genuine 3LNA ordinary-parent/data/native input join and native ADP policy remain unqualified. No registry in the declared dataset folder/export; no global absence claim. Coverage/export do not authorize restart; complete mixed-image/file-format transfer remains outside current inherited PDB continuation scope.

<a id="e_checkpoint_input_observer"></a>
### E_CHECKPOINT_INPUT_OBSERVER — Preview-independent checkpoint input observation

[Evidence contract](topostitch-preview.md#observe-refined-checkpoint-inputs-without-a-preview-w280) at [W280](https://github.com/vecchioni-lab/NASolve/commit/9f73abe89d3c416eb6596466e1febe25391a48b5).
173 source and 173 relocated installed tests; exact PDU refine-003 model/original observations/seven ordered restraints observed through Cedar. Selected postmr and input bytes/mtimes unchanged. No native execution.
**Limit:** Schema 2 only; explicit trusted registry reader owns history. No source-CIF/recut frame join, thermal/chemical/motion/native restart admission or process locking. 3LNA parent remains unbound.

<a id="e_registered_graph_descent"></a>
### E_REGISTERED_GRAPH_DESCENT — Same-representative graph descent observation

[Evidence contract](topostitch-preview.md#follow-a-registered-graph-into-a-refined-model-w281) at [W281](https://github.com/vecchioni-lab/NASolve/commit/f40f5bc65b0a44e339bc5c7416499041ddf2bd93).
140 source/140 relocated installed. Genuine PDU construction-to-refine-003:862 atoms,32 reordered records,42 nodes/40 edges, max shift2.8160 A, minimum image gap0.72438 A. Changed lattice image refused; originals and selection unchanged.
**Limit:** Geometry only; genuine ancestry separately checked by Cedar. Original registration immutable; result is not a replacement registration or accepted recut/native input. No native run.

<a id="e_descendant_ordinary_preview"></a>
### E_DESCENDANT_ORDINARY_PREVIEW — Ordinary preview of an attested refined descendant

[Evidence contract](topostitch-preview.md#ordinary-recut-preview-of-an-attested-descendant-w282) at [W282](https://github.com/vecchioni-lab/NASolve/commit/f40f5bc65b0a44e339bc5c7416499041ddf2bd93).
Existing Pine builder/replay/view: seven C residues/144 atoms change representative; D7-C8 direct gap32.0511->1.6347 A. All40 physical bond distances and160 angles preserved; B symmetry boundary unchanged. Original source/registration and postmr selection intact.
**Limit:** Local explicit producer, not automatic descendant registration API. No new geometry, native run, file export or restart admission; pairing incomplete. Fresh browser render unverified.

<a id="e_descendant_cif_export_gaps"></a>
### E_DESCENDANT_CIF_EXPORT_GAPS — Genuine descendant export refusal and unapplied image proposal

[Evidence contract](topostitch-preview.md#genuine-descendant-cif-export-gaps-w283) at [W283](https://github.com/vecchioni-lab/NASolve/commit/f40f5bc65b0a44e339bc5c7416499041ddf2bd93).
Existing export refuses missing label_entity_id on862 atoms; raw49 connections lack98 partner images. Two phosphate rows corroborated by original graph, native witness and final geometry; proposal only. All sources/current postmr unchanged.
**Limit:** Other47 connections, missing author/entity/sequence metadata and complete pairing unresolved. No full export, metadata repair, native execution or restart qualification.

<a id="e_archived_metadata_authority"></a>
### E_ARCHIVED_METADATA_AUTHORITY — Archived construct metadata authority matrix

[Evidence contract](topostitch-preview.md#archived-sequence-and-entity-authority-w284) at [W284](https://github.com/vecchioni-lab/NASolve/commit/f40f5bc65b0a44e339bc5c7416499041ddf2bd93).
Exact reference/recipe hashes bind. Reference plus recorded PDU substitutions matches40/42 targets; A13DC/B3DG are inherited from exact original C_G model through MR, construction and refinement. No inputs or current postmr changed.
**Limit:** Modeled identities do not establish experimental full-oligo/entity authority. No declared deposition-template pointer in inspected records; no global absence claim. W283 proposal remains unapplied; no export/native/sequence repair.

<a id="e_native_connection_image_accounting"></a>
### E_NATIVE_CONNECTION_IMAGE_ACCOUNTING — Exact native bond-image accounting for original CIF rows

[Evidence contract](topostitch-preview.md#native-connection-images-versus-chemical-types-w285) at [W285](https://github.com/vecchioni-lab/NASolve/commit/f40f5bc65b0a44e339bc5c7416499041ddf2bd93).
49 unique native matches:47 original same-image/two symmetry. Recut34 identity/15 nonidentity; max endpoint error7.59e-15A and printed-distance error0.000500A. Five inter-residue base-distance rows tagged covale require separate chemical review. Original files and proposal unchanged.
**Limit:** No annotations applied. Native restraint origin/image does not establish chemical type, accepted geometry, complete pairing or entity/experimental-sequence authority. No export/native restart qualification.

<a id="e_connection_annotation_proposal"></a>
### E_CONNECTION_ANNOTATION_PROPOSAL — Explicit unapplied source-bound connection annotation proposal

[Evidence contract](topostitch-preview.md#review-explicit-connection-annotation-proposals-w286) at [W286](https://github.com/vecchioni-lab/NASolve/commit/ce624261f4cd47b584a6f2ec9de2ef595e9e3486).
15 fail-before cases;71 source/71 relocated installed;94 Python source hashes exact. Genuine49-row proposal replays identically:98 image fields and5 C585-attested hydrog corrections,43hydrog/6covale proposed. Old missing-entity source gate still refuses;source/current postmr/old proposal unchanged.
**Limit:** Additive review report only: no CIF writer, inferred chemistry, endpoint approval,entity/sequence repair, checkpoint or native activation. Evidence byte verification does not establish semantic authority. No full suite/native repetition.

<a id="e_connection_annotation_replay"></a>
### E_CONNECTION_ANNOTATION_REPLAY — Source-bound saved annotation proposal cold replay

[Evidence contract](topostitch-preview.md#reopen-a-saved-annotation-proposal-w287) at [W287](https://github.com/vecchioni-lab/NASolve/commit/f68a6a930d1730553ea63f67cacbdd31cc890600).
W287 reopens saved proposals with a trusted raw-file digest and independent original inputs through the existing builder. Typed canonical replay rejects rehashed edits; 81 source/81 installed checks and exact real49-row replay. No application/native authority.
**Limit:** Read-only report reproduction;no semantic approval,CIF application,entity repair,checkpoint or native change. Package relocated;explicit scientific inputs reused. No full-suite/native repeat.

<a id="e_matched_coordinate_weight_recovery"></a>
### E_MATCHED_COORDINATE_WEIGHT_RECOVERY — Matched native coordinate-coefficient original/seed receiving experiment

[Evidence contract](topostitch-periodic.md#w288--the-original-pose-catches-up-under-matched-coordinate-weights) at [W288](https://github.com/vecchioni-lab/NASolve/commit/f68a6a930d1730553ea63f67cacbdd31cc890600).
W288: two complete five-cycle Phenix2.2.1-6174 local experiments at identical observed(1,1,1) coordinate coefficients. Original seam2.824291→1.615904A;seed1.614199A. Max endpoint difference0.061131A/six-atom RMS0.033591A. Original local bond/angle maxima0.509/1.830sigma;residual torsions2.97sigma. Rwork/free~0.312/0.369;not accepted.
**Limit:** Local experimental receiver only. No maintained mode/counting scope/schema/selection change;bulk/scale/likelihood nuisance state not frozen. Residual torsions and poor diffraction remain;no scientific acceptance or whole-run portability claim.

<a id="e_willow_pine_doc_audit"></a>
### E_WILLOW_PINE_DOC_AUDIT — Documentation, branch-entry-point and recoverable-cache audit

[Evidence contract](development-handoff.md#current-development-edge) at [W289](https://github.com/vecchioni-lab/NASolve/commit/f68a6a930d1730553ea63f67cacbdd31cc890600).
Consolidated handoff/index, repaired current capability wording and retained historical anchors. Static source inspection verifies five Willow topology scripts versus the local Pine nasolve-only entry. No milestone closure or new science.
**Limit:** Docs only;no product/schema/tests/native fit/merge or fresh combined-release qualification. Original scientific ledgers,unique runs,all collaboration notes/checkouts and unrelated dirty files preserved.

<a id="e_endpoint_density_boundary"></a>
### E_ENDPOINT_DENSITY_BOUNDARY — Read-only native endpoint maps and fixed sugar boundary

[Evidence contract](topostitch-periodic.md#w290--inspect-the-closed-phosphate-and-its-fixed-sugar-boundary) at [W290](https://github.com/vecchioni-lab/NASolve/commit/f68a6a930d1730553ea63f67cacbdd31cc890600).
Both W288 native written endpoints match preserved candidate XYZ and paired 1909 observations/124 Free-R labels. Exact Miller-index joins handle writer row reorder. Own-map P 2.523/2.518 sigma; fixed B1 C4 about0.20 and C1 about-0.35, image B7 C2 about-1.09. At the same18 positions, endpoint-map max differences0.01142 ordinary/0.02734 difference sigma.20cold checks;93meshes;figure visually checked. No new coefficients or fit.
**Limit:** Ordinary unfilled model-assisted maps include Free-R and have separate whole-cell sigma normalization; no independent validation, noise threshold, coordinate-search authority or acceptance. Historical map has1902 reflections, not a matched before/after control. W288 native writer state/parameters/logs and current map digests are bound, but no map-production callback was present. Browser rendering untested; no wider native mask qualified.

<a id="e_window_scope_inspection"></a>
### E_WINDOW_SCOPE_INSPECTION — Read-only explicit window and genuine-parent scope inspection

[Evidence contract](topostitch-preview.md#review-a-window-before-generating-coordinates-w291) at [W291](https://github.com/vecchioni-lab/NASolve/commit/4d10f97e66e03d604f955e7e237af5423952f0ac).
Existing terminal/interior selection and canonical mapping exposed by inspect_bend_window and preview --inspect-window, with source-order indices, fixed context and touching ordinary backbone links. Eight distinct fail-before cases;161 focused source/161 relocated installed checks,94 exact module hashes. Real refine-003 source/installed observation reproduces:four routes,no declared duplex pairs,DUPLEX_PARTNERS_UNSPECIFIED,no selected window,current postmr unchanged. Subsequent complete Willow regression at f19e9515:3010 passed,234 subtests passed,no skips,210.47s;source/test hashes unchanged and disposable staging removed.
**Limit:** Scope inspection does not render coordinates, evaluate strain/packing/ADP transport or admit native motion. Existing canonical source-representative windows cannot cross undeclared partners or representation seams. Soft contact restraints do not provide experimental oligos. Full regression is Willow-only under Phenix Python3.11.15, not a combined release or native qualification. Initial default-Python collection failure from missing Gemmi/SciPy is retained. No whole-run portability, native fit or scientific acceptance.

<a id="e_coupled_sugar_scope"></a>
### E_COUPLED_SUGAR_SCOPE — Read-only coupled sugar/native support proposal

[Evidence contract](topostitch-periodic.md#w292--map-a-coupled-sugar-scope-before-wider-native-motion) at [W292](https://github.com/vecchioni-lab/NASolve/commit/4d10f97e66e03d604f955e7e237af5423952f0ac).
19 proposed moving / 843 held atoms on the exact original W288 refine-005 source;18 base atoms and both outer phosphate groups held. 75 cold source/mapping/support checks; 23 intended local bonds, 6 source sugar signs and 8 inherited image-link definitions bind. Touching ordinary support: 23 bonds, 40 angles, 8 chirality, 27 torsions, 2 monomer planes, 4 parallelity groups. ChimeraX 1.12 headless scope view passes; schematic visually inspected.
**Limit:** Fixed nucleobases do not hold C1-containing planes constant. No displacement, native evaluation, packing/geometry feasibility or scientific acceptance. Current ordinary native-phosphate receiver still admits exactly 6 atoms; new 19-atom scope needs complete Cedar plane/parallelity and chemistry/native admission. Original refine-005 science source is distinct from W291 refine-003 metadata parent; no scope/lineage transfer. Interactive rendering untested.

<a id="e_coupled_native_runtime"></a>
### E_COUPLED_NATIVE_RUNTIME — Coupled native derivative qualification and installed worker compatibility

[Evidence contract](topostitch-periodic.md#w293--qualify-coupled-forces-and-isolate-native-worker-imports) at [W293](https://github.com/vecchioni-lab/NASolve/commit/3370eb096f1680ec538d6a7978b70b8c64c1d6ad).
W293: 19-atom/57-variable complete-native finite differences pass at two points and two steps (460 evaluations); all six C1-dependent groups and original proxies retained, 843 atoms held, 1785 work/124 Free unchanged. Raw 7991-row packing capture repeats; full-capture reviewer correctly refuses the partial live envelope. Isolated runtime imports fix current Cedar/Willow composition. Final-source 3013 tests +234 subtests and175 relocated-installed focused checks pass; installed native dry-run reaches unchanged strict-frame refusal (~1e-14 arithmetic), not a completed product preflight. No fit.
**Limit:** Local derivative agreement is not global physical feasibility or accepted recovery. Actual installed command is FAILED at the preserved strict frame guard. All57 installed parallelity groups match the diagnostic exactly; no full packing-review admission or whole-run portability. Maintained product still six-atom only. Phenix2.2.1-6174 dry-runs only; no source, selected checkpoint or public scientific payload changed.

<a id="e_explicit_native_frame"></a>
### E_EXPLICIT_NATIVE_FRAME — Explicit existing native-frame policy and successful installed ordinary dry-run

[Evidence contract](topostitch-periodic.md#w294--complete-ordinary-preflight-with-explicit-frame-roundoff) at [W294](https://github.com/vecchioni-lab/NASolve/commit/6cbc9822394c4d9b374fcb03e4bdab615ef01db9).
W294 exposes exact/native-roundoff as an optional frozen request policy; omitted ML/MLHL defaults unchanged. Installed ordinary ML preflight now completes0cycles with862 atoms,1909 reflections/124Free, byte-identical candidate and57 exact parallelity groups; hooks restored and worker stopped. 3025 tests+234subtests(no skips),187 relocated-installed checks. Native19-atom scope and refinement remain separate; no new tolerance or force.
**Limit:** Phenix2.2.1-6174 zero-cycle dry-run only; ordinary receiver still six-atom. No source, observations, selected checkpoint, force, fit or scientific acceptance changes. Optional field is additive, older builds reject it; no migration for old requests. Source sugar pucker measurements are observations, not target/acceptance rules. Whole-run relocation and combined release not claimed.

<a id="e_shared_diffraction_source"></a>
### E_SHARED_DIFFRACTION_SOURCE — Shared source-array owner and installed phased-guard equivalence

[Evidence contract](topostitch-periodic.md#w295--share-source-diffraction-reading-with-alder) at [W295](https://github.com/vecchioni-lab/NASolve/commit/24deb34e48ae74afd99c8adf609f8716e9f06e1d).
W295 receives the exact Alder shared source reader from2a25f57c72ba5038688ec42812066551e2a968a0 and removes the maintained phased guard inline duplicate. Source policies, native pins and actual-target/scattering checks unchanged. Installed guard exactly reproduces pinned W252 source reading on1151FTobservations/59Free/allHL/crystal. 3041 tests+238subtests(no skips),203 installed focused+4subtests; no child execution/refinement in the data comparison.
**Limit:** Phenix2.2.1-6174 read-only library validation. No new phase file, process, target, source filtering, tolerance, force, refinement, model selection, ordinary ancestry claim or whole-run portability. Historical frozen workers remain unchanged. Borrowed module/test files are exact upstream bytes; no branch merge. Coupled sugar admission and delayed anomalous/fragmentation experiments retain their gates.

<a id="e_coupled_sugar_installed_recovery"></a>
### E_COUPLED_SUGAR_INSTALLED_RECOVERY — Installed coupled-sugar admission, native refinement and saved geometry/map comparison

[Evidence contract](topostitch-periodic.md#w296--admit-coupled-sugars-through-the-installed-native-route) at [W296](https://github.com/vecchioni-lab/NASolve/commit/d81ce8ecbe0ae4b1f1cc6a7d1123a39fb0147e60).
W296 adds explicit unphased 19-atom coupled-sugar admission while retaining the six-atom default. One installed five-cycle/100-iteration-cap Phenix 2.2.1-6174 fit closes the 5W6W-derived canonical endpoint gap from 2.82429 to 1.61293 Å; common-subset local angle maximum improves 1.82973 to 0.57094σ. All 862 atoms, six sugar hands, original proxies, 843 held coordinates/BQ and 1909 observations/124 Free-R survive. Rwork/Rfree 0.312951/0.366145, unselected. C1-to-held-base plane distances improve; four own-map FFTs/62 meshes retain weak sugar density. 3073 tests +238 subtests, no skips; 220 relocated-installed checks; installed preflight/fit, three-model ChimeraX1.12 headless and35 cold checks pass.
**Limit:** Source is W288 5W6W-derived central-strand/PDU model with canonical B1 DC/B7 DA and held B4 PDU, not FT or8D93. Residual image torsion2.814σ and held-base pair tilt near17.9° remain. Small mixed R changes and model-assisted maps including Free-R do not establish acceptance. Full returned packing is UNASSESSED; physical partner authority and base-inclusive motion remain gates. No native force/optimizer, exact objective identity, checkpoint adoption, combined release or whole-run portability claim. Initial source smoke correctly refused input drift; first suite interrupted to correct final-GEO binding before any fit. Raw scientific artifacts remain local.

<a id="e_endpoint_base_installed_recovery"></a>
### E_ENDPOINT_BASE_INSTALLED_RECOVERY — Installed canonical endpoint-base refinement and raw post-exit packing observation

[Evidence contract](topostitch-periodic.md#w297--release-endpoint-bases-while-holding-their-partners) at [W297](https://github.com/vecchioni-lab/NASolve/commit/3b6920954a4736b4cf27dffb08cb93c5a0b92403).
Explicit coupled-endpoints scope:37 moving/825 held atoms on the same W296 source. One installed5-cycle/100-iteration-cap fit retains862 atoms,all BQ,original proxies,six sugar hands and1909/124 Free-R. Join1.608625A; A15/B1 tilt17.9052→11.33deg,A9/B7 3.9955→1.5263deg; one stack angle worsens. Rwork/Rfree.312873/.360929,unselected.235native-source/235relocated-installed focused,installed preflight/fit,40cold checks and3-model/5-control headless ChimeraX pass. Four own-map FFTs/62meshes show weak bases despite geometry gains.
**Limit:** No physical-pair inference,junction/opposite-strand release,modified endpoints,phased admission or model adoption. Raw post-exit packing adds2evals per phase after temporary image terms are released; not refinement target/full-capture authentication/packing acceptance. Base samples remain negative; full native suite deferred with interrupted sandbox failures preserved. Generated science local; no combined release or whole-run portability claim.

<a id="e_whole_model_density_context"></a>
### E_WHOLE_MODEL_DENSITY_CONTEXT — Read-only whole-model saved-map and linear forward-model audit

[Evidence contract](topostitch-periodic.md#w298--audit-whole-model-density-before-wider-motion) at [W298](https://github.com/vecchioni-lab/NASolve/commit/3b6920954a4736b4cf27dffb08cb93c5a0b92403).
Same 862 atoms/42 nucleotides and fixed BQ; exact common 1909 F/SIGF/flag tuples including124 Free. On the W297 map371/403 base atoms and41/42 base-group means lie below the cell mean. Saved FCALC is positive at all403 base sites; FMODEL is below mean at341. Saved scale/mask decomposition reproduces FMODEL with relative coefficient residual3.24e-7 and atom-sample error1.33e-6 sigma. Ten FFTs in completed reports; no refinement or product changes.
**Limit:** Model-assisted maps include Free-R; point samples are not RSCC or acceptance thresholds. Mean-centered solvent cancellation does not identify the correct thermal, geometry or processing model. Fixed-XYZ grouped-B sensitivity is parked: Refine Doctor requires an ordinary registered checkpoint parent, which these experimental outputs lack. No fabricated ancestry or wider movement grant.

<a id="e_joint_recut_binding"></a>
### E_JOINT_RECUT_BINDING — Trusted Cedar group to exact recut correspondence

[Evidence contract](topostitch-periodic.md#w299--bind-both-phosphate-links-to-the-recut-preview) at [W299](https://github.com/vecchioni-lab/NASolve/commit/42f9f7ea3d8e2921aab635e3e3af9fdccb8a1ede).
111 source/111 relocated-installed checks; full Willow suite3105 tests+238 subtests, no skips. Genuine refine-003 parent/W282 preview retain IDs1/2, B7->B1 and D7->C8 at1.670036/1.634683 A. Second display image becomes identity while native remains -x+y,-x,z. Originals and postmr selection unchanged.
**Limit:** Read-only trusted-input composition, not external-report authentication, native capture, force installation, geometry approval or checkpoint admission. Source and descendant-preview registrations remain distinct. Ordinary child/preview refresh and human lifecycle remain open; no new fit.

<a id="e_ordinary_child_recut"></a>
### E_ORDINARY_CHILD_RECUT — Ordinary inherited refinement and refreshed child recut

[Evidence contract](topostitch-periodic.md#w300--restart-both-connections-and-refresh-the-child-cut) at [W300](https://github.com/vecchioni-lab/NASolve/commit/42f9f7ea3d8e2921aab635e3e3af9fdccb8a1ede).
Phenix2.2.1-6174 complete preflight/one-cycle child refine-004 from genuine refine-003, Cedar d3d71cde66ca3fe953c182773672fd5d5dbd3a8a. Both complete groups survive; 862 atom identities, 42 nodes/40 edges. Links1.665991/1.658048 A; Rwork/Rfree0.1989/0.2673. Exact cold binding replay, source/parent preserved, child unselected and preview unreviewed. ChimeraX1.12 two-model/six-control headless check passes.
**Limit:** Local geometry mixed, no seam acceptance or persistent GUI lifecycle. Same final work/Free membership; saved filtered F/SIGF differ by common scale. No new product code/schema or repeated full suite/install. Original historical runtime pin retained; failed guard attempts preserved. Raw scientific artifacts local, not whole-run portability.

<a id="e_checkpoint_recut_refresh"></a>
### E_CHECKPOINT_RECUT_REFRESH — Maintained exact-checkpoint child preview refresh

[Evidence contract](topostitch-periodic.md#w301--maintain-the-checkpoint-bound-child-recut) at [W301](https://github.com/vecchioni-lab/NASolve/commit/ac2d608688e4864810b84aabef4138c0b4db4571).
177 source/177 relocated-installed checks, full suite3117 tests+238 subtests, no skips. Genuine W300 child reproduces862 atoms, exact displayed coordinates and both connections without another fit. Original run/selection preserved, child preview unreviewed; forest/explicit images, lineage, drift, lost atoms, reordered records and relocation checked.
**Limit:** Producer correspondence only; additive completion observation is not yet an authenticated saved-input consumer. No native admission, inherited review, model selection or geometry acceptance. Partial write may remain without completion sidecar; snapshot checks are not locks. No new native fit or whole-run portability claim.

<a id="e_saved_recut_readback"></a>
### E_SAVED_RECUT_READBACK — Saved checkpoint refresh rederivation and verified offline inspector

[Evidence contract](topostitch-periodic.md#w302--verify-saved-refreshes-before-inspection) at [W302](https://github.com/vecchioni-lab/NASolve/commit/fe2d158192a7cd53705025fc2fc65078678975ff).
209 source/209 relocated-installed checks; full3125 tests+238 subtests, no skips. Real W301 saved refresh reopens through exact W300 history; all862 displayed atoms/edges unchanged. Inspector separates0.313700 A physical motion from representation shifts. JavaScript syntax passes; no new fit or selection.
**Limit:** Offline checked snapshot, not live disk monitoring or human approval. Changed registry context requires new explicit refresh. Complete geometry, persistent edits/adoption and whole-run portability remain open; browser execution not newly tested.

<a id="e_same_child_cut_choice"></a>
### E_SAME_CHILD_CUT_CHOICE — Same-child ASU cut comparison

[Evidence contract](topostitch-periodic.md#w303--two-cuts-of-the-same-refined-molecule) at [W303](https://github.com/vecchioni-lab/NASolve/commit/fe2d158192a7cd53705025fc2fc65078678975ff).
Existing comparison/preference owner presents original ASU and retained whole-C on the same862-atom child. D7→C8 display gap32.146 Å becomes1.658 Å with unchanged physical image geometry. One nonidentity cycle persists. No fit, selection or fabricated human preference.
**Limit:** Representation only; neither physical gap repair nor assigned physical oligos. Browser interaction not newly executed; persistent edit/refine/adoption still open.

<a id="e_three_cycle_ordinary_recovery"></a>
### E_THREE_CYCLE_ORDINARY_RECOVERY — Three-cycle ordinary sibling and saved-map review

[Evidence contract](topostitch-periodic.md#w304--three-cycle-ordinary-recovery-with-map-review) at [W304](https://github.com/vecchioni-lab/NASolve/commit/fe2d158192a7cd53705025fc2fc65078678975ff).
Complete native3-cycle sibling: Rwork/Rfree0.1891/0.2660, both image distances/worst angles improve, mixed torsions/maps.862 atom identities/Q and124 Free preserved;36 cold checks, fresh recut/binding, saved-map payloads and ChimeraX6 controls pass; unselected.
**Limit:** Automatic native weights active; no seam acceptance. D7 period-one torsion remains near crest, B1 P/OP1 density weak. Map point changes include normalization/interpolation effects. Interactive browser not newly tested. Genuine PDU source does not supply missing partner authority or qualify FT/experimental endpoints.

<a id="e_checkpoint_cut_choice"></a>
### E_CHECKPOINT_CUT_CHOICE — Verified-child cut comparison and saved preference composition

[Evidence contract](topostitch-periodic.md#w305--keep-checkpoint-context-with-cut-choices) at [W305](https://github.com/vecchioni-lab/NASolve/commit/5b68471fe4615c543952484c73e0f5a93acc063f).
219 source/219 relocated-installed pass. Full3135 tests+238subtests covered:3130+238 passed under sandbox, five process-permission failures pass in targeted unrestricted retry unchanged. Real two-cut/862-atom comparison verified with current Cedar readers; no fit or human preference fabricated.
**Limit:** Snapshot display and unauthenticated preference only. No GUI operation lifecycle, approval, model selection or native-worker admission. Browser execution not newly tested; scientific payloads local.

<a id="e_fixed_anchor_phosphate_reach"></a>
### E_FIXED_ANCHOR_PHOSPHATE_REACH — Necessary fixed-anchor phosphate reach

[Evidence contract](topostitch-periodic.md#w306--test-fixed-anchor-phosphate-reach) at [W306](https://github.com/vecchioni-lab/NASolve/commit/5b68471fe4615c543952484c73e0f5a93acc063f).
D7 exact epsilon target passes2.739–3.911 Å chain reach but moves hypothetical P2.788 Å; B7 exact target falls short0.324 Å, with part of one-width range reachable. Native/independent geometry,721 cone/chain samples per link, rigid equivariance and1442 interval checks pass. No model/fit.
**Limit:** Necessary radial condition only; fixed donor O3 stricter than six-atom receiver. Full chain orientation, sugar chirality, OP placement, packing/stacking/density and native admission remain unqualified.

<a id="e_fixed_sugar_and_masked_boundary"></a>
### E_FIXED_SUGAR_AND_MASKED_BOUNDARY — Fixed-sugar closure and registered-force integration audit

[Evidence contract](topostitch-periodic.md#w307w309--separate-fixed-sugar-strain-from-native-integration) at [W309](https://github.com/vecchioni-lab/NASolve/commit/5b68471fe4615c543952484c73e0f5a93acc063f).
W307 four partial closures; W308 284 probes,123 correct-handed,zero provisional C4-screen passes,minimum worst angle24.111 widths. W309 source audit stops both fits before missing two-group masked-force integration; saved source hashes/counts rechecked.
**Limit:** Exact targets and held O3 are stricter than soft six-atom repair; finite grid is not impossibility proof. No complete phosphate placement, packing, new native execution or selection. W310 zero-step lifetime proposal awaits owner agreement.

<a id="e_registered_zero_observation"></a>
### E_REGISTERED_ZERO_OBSERVATION — Registered full-native zero-step observation

[Evidence contract](topostitch-periodic.md#w310--observe-both-registered-junctions-before-movement) at [W310](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
345 source/345 relocated-installed checks; full3148+238subtests pass. Fresh W304-child preflight retains both groups,862 identities,8069 directed contacts and fixed state; exact corrected target repeat. Raw/corrected selected projections identical, fixed-base gradient difference retained. Frame precision traced;26 cold checks,restoration confirmed.
**Limit:** Zero displacement only; shared projections are not derivative validation. No NativeMaskedObjective/pair admission, optimizer, packing acceptance or diffraction fit. Original cell-guard failure retained; frame binding explicitly diagnostic.

<a id="e_registered_derivatives"></a>
### E_REGISTERED_DERIVATIVES — Registered five/six-mask derivative audit

[Evidence contract](topostitch-periodic.md#w311--verify-the-five-and-six-atom-native-derivatives) at [W311](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
Both complete derivative checks pass;62/74 calls,142 total full-native calls with both groups. Worst C8 C5-prime y at both steps.31 cold checks; exact state/packing preserved and restoration confirmed.
**Limit:** Geometry derivative evidence only. No optimizer, new candidate, independent packing acceptance, diffraction fit or production receipt.

<a id="e_held_free_native_movement"></a>
### E_HELD_FREE_NATIVE_MOVEMENT — Matched registered held/free O3 geometry trials

[Evidence contract](topostitch-periodic.md#w312--shorten-the-image-bond-without-resolving-the-torsion) at [W312](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
Both endpoint/rounded derivative audits pass;248/286 full native calls on both groups, all862 atoms,6 sugar hands and fixed state preserved. Both iteration-limited.34 cold checks;3-model/8-control ChimeraX1.12 check. Four separate single-term kernel reads explain local opposition.
**Limit:** No convergence, full packing acceptance, diffraction fit, map calculation or adoption. Existing OP2-to-image-C2-prime contact worsens; residual torsion unresolved. Inspection PDBs preserve old metadata and are not refined deposition models.

<a id="e_d7_c8_coupled_scope"></a>
### E_D7_C8_COUPLED_SCOPE — D7/C8 coupled-sugar scope readback

[Evidence contract](topostitch-periodic.md#w313--bind-coupled-sugars-to-the-actual-d7c8-source) at [W313](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
36 source/scope checks and10 cold checks;19 movable/843 fixed,20 held bases,6 outer-P atoms,23 local bonds,6 hands and6 plane dependencies. Saved scalar strain identifies D7 C4-C3-O3 increase under free-O3 trial.
**Limit:** No new native model or kernel evaluation, derivative admission, motion, partner inference or fit. Aggregate opposing forces are not attributed to individual scalar terms.

<a id="e_d7_c8_coupled_derivatives"></a>
### E_D7_C8_COUPLED_DERIVATIVES — D7/C8 full corrected coupled-sugar derivatives

[Evidence contract](topostitch-periodic.md#w314--check-the-coupled-gradient-including-both-c1-atoms) at [W314](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
All57 variables at both steps pass,230 derivative/236 total full-native calls equally on both groups. Both C1 atoms checked; D7 C1 correction max22.09996 with independent finite differences passing.20 cold checks; state/packing and restoration intact.
**Limit:** Initial-coordinate derivatives only, no larger displacement, optimizer, packing acceptance, diffraction or candidate admission.

<a id="e_d7_c8_coupled_movement"></a>
### E_D7_C8_COUPLED_MOVEMENT — D7/C8 coupled-sugar geometry-only movement

[Evidence contract](topostitch-periodic.md#w315--coupled-sugars-move-but-the-torsion-does-not-recover) at [W315](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
751 full-native calls, both groups, three derivative audits pass. Bond1.60677 Angstrom; max motion0.46310. Epsilon46.26248 to33.70703 degrees, circular error reduction0.03049 versus35 required.50-iteration limit, not converged.25 scientific cold checks plus manifest repair. Three-model/eight-control headless ChimeraX pass.
**Limit:** Geometry-only inspection endpoint, not an accepted or refined candidate. New positive overlaps and residual torsion remain. No new maps/R statistics/adoption; persistent GUI operation loop still open.

<a id="e_installed_child_review_reopen"></a>
### E_INSTALLED_CHILD_REVIEW_REOPEN — Installed verified-child comparison and review cold reopening

[Evidence contract](topostitch-periodic.md#w316--reopen-a-reviewed-cut-without-selecting-a-scientific-result) at [W316](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
20 preparation / 25 cold-reopen checks; identical HTML, contexts, review and Coot model/map/dictionary hashes after relocation. Genuine refresh matches W301. Original science and current selection unchanged. Installed Python owners and inspector HTML match pinned source.
**Limit:** Synthetic test preference, not human approval. No browser/Coot launch, refinement, mixed-branch release qualification or schema migration. Generic CLI lacks verified parent/child binding; map_origin and preparation_attempt have distinct branch owners. Follow-up owner audit stops CLI exposure: Willow lacks authenticated Cedar history validation and the qualified image-policy module. No local-checkout import or early merge.

<a id="e_browser_review_policy_limit"></a>
### E_BROWSER_REVIEW_POLICY_LIMIT — Actual-browser review attempt stopped by protocol policy

[Evidence contract](topostitch-periodic.md#w317--browser-review-stops-before-page-load) at [W317](https://github.com/vecchioni-lab/NASolve/commit/29fded465e95878677670be15d3c8f4999224854).
Existing local two-cut HTML was not opened: in-app browser file-protocol policy rejected navigation and prohibited workarounds. No rendering, rotation, cut selection, preference download or browser reopen was exercised.
**Limit:** P02 remains partial. W316 synthetic preference is backend evidence, not browser-generated review. No runtime code or source model changes.

<a id="e_cedar_release_compatibility"></a>
### E_CEDAR_RELEASE_COMPATIBILITY — Willow and Cedar release API/qualified-worker composition

[Evidence contract](topostitch-periodic.md#w318--release-compatibility-without-changing-qualified-worker-bytes) at [W318](https://github.com/vecchioni-lab/NASolve/commit/72c5aa1323f798e21b5e710fefa52ad2086c6722).
Published main c9127dda is integrated with all five Topo commands, both geometry readers, combined Coot resolver and exact original worker bytes. Full Willow suite at48319ea3:14738 passed/328 subtests/18 scoped skips. Candidate installed panel617 pass/73 subtests/1 inapplicable skip; post-main fixture/guide89 source and89 installed pass. All399 package objects and10 worker policies match. Main changes docs only; subsequent fixture is test-only.
**Limit:** No new native refinement, browser qualification, scientist approval, GUI caller or scientific selection. Native opt-ins remain separately scoped. Compiler/workbook pins remain required; no runtime/request-schema migration. Public release does not include Willow-only experimental commands.

<a id="e_installed_child_view_cli"></a>
### E_INSTALLED_CHILD_VIEW_CLI — Installed verified-child cut inspection caller

[Evidence contract](topostitch-periodic.md#w319--reopen-cuts-of-the-refined-child-through-the-installed-command) at [W319](https://github.com/vecchioni-lab/NASolve/commit/65765a4bdd6b3c0716c4cd68869304152a5c8621).
Existing viewer exposes explicit run/parent-preview/refresh digest with same-child alternatives and saved preference through installed owners. Viewed child/current-at-creation labels remain distinct.11 fail-before regressions;123 source/123 relocated-installed checks;13 real W316 replay checks preserve two862-atom cuts, identical cold HTML,currentpostmr/viewedrefine004 and unchanged inputs.399 installed objects exact,10 worker policies unchanged. Rowan reviewed the boundary.
**Limit:** Read-only snapshot, not persistent GUI action/adoption or browser interaction qualification. Synthetic saved preference only; no native refinement, changed checkpoint schema, scientific selection or new full-suite claim. Historical dependencies still required.

<a id="e_metal_recut_parent_boundary"></a>
### E_METAL_RECUT_PARENT_BOUNDARY — Read-only Alder/Willow parent and atom-inventory handoff

[Evidence contract](topostitch-periodic.md#w320--separate-metal-insertion-from-refinement-descent) at [W320](https://github.com/vecchioni-lab/NASolve/commit/65765a4bdd6b3c0716c4cd68869304152a5c8621).
Seven manifest files verify; removing the added Hg record reproduces the original858-atom parent byte-for-byte.859-atom hypothesis is BUILT_REVIEW/native_readyFalse, no coordination restraints, while registry contains only originalpostmr. Existing direct-child/bijection contracts identify the missing admission boundary without new code/tests/refinement. Fresh cut must start on actually admitted metal parent before same-inventory child descent.
**Limit:** File/hash and contract audit, not Alder chemistry/installed qualification or an admitted metal checkpoint. No independent Hg-image ownership, coordination-edge inference or anomalous-recovery qualification. Existing neutral-scattering controls do not satisfy the deferred nonzero-fdp stress test.

<a id="e_explicit_scheme_capacity"></a>
### E_EXPLICIT_SCHEME_CAPACITY — Explicit multi-edge present-atom capacity audit

[Evidence contract](topostitch-periodic.md#explicit-multi-edge-image-audit-w321) at [W321](https://github.com/vecchioni-lab/NASolve/commit/cacad3ab6c7dd341d4e467bd436903f510bd1e59).
Existing W50 orbit observations and W47 reciprocal incidence are composed over explicitly chosen edges. Two individually passing lattice-copy edges yield 84 selected atom-image coincidences and require review; the distinct-copy control passes only its selected scope. Fourteen fail-before regressions, 219 source and 219 relocated-installed checks pass; complete suite: 14763 passed, 328 subtests, 18 scoped skips. All 399 installed package objects and ten frozen worker policies match.
**Limit:** Read-only conditional capacity, not physical molecular equivalence, scheme choice, geometry or runtime authority. Whole-model budget applies. Initial full run used wrong NARestraints 1.1.3 and was interrupted after baseline reproduction; corrected 1.1.4 run is the qualified result. No new refinement.

<a id="e_published_main_compatibility_w322"></a>
### E_PUBLISHED_MAIN_COMPATIBILITY_W322 — Published main and Willow integration qualification

[Evidence contract](topostitch-periodic.md#w322--published-main-compatibility-and-relocated-installation) at [W322](https://github.com/vecchioni-lab/NASolve/commit/c2999ef9ffffb66621a40ae3550232813bfa332a).
226 source and 226 relocated installed passes, each with 14 subtests; smoke 164/6; full 14780 passed, 18 skipped, 328 subtests. 400 installed files and 991 source/test hashes exact; ten frozen policies unchanged.
**Limit:** No new native execution, scientific selection, chemistry construction, checkpoint schema migration or GUI interaction.

<a id="e_crossover_duplex_context"></a>
### E_CROSSOVER_DUPLEX_CONTEXT — Source-bound local pair context on genuine W300 parent

[Evidence contract](topostitch-periodic.md#w323--keep-crossover-connectivity-separate-from-duplex-stacking) at [W323](https://github.com/vecchioni-lab/NASolve/commit/c2999ef9ffffb66621a40ae3550232813bfa332a).
Eight local declared pairs have captured parallelity. Crossover pair centres 17.348/18.969 Å apart, tilted 60.062/72.782 degrees; four within-duplex flanks 3.206–4.027 Å/3.105–5.662 degrees.23 original files preserved.
**Limit:** Input intent, not complete construct/experimental sequence authority. No movement, native execution, registration or scientific adoption. Source-specific extension of W229/W231; crossover radial projections are not a duplex diagnosis.

<a id="e_checked_history_observer"></a>
### E_CHECKED_HISTORY_OBSERVER — Read-only checked checkpoint history receiving

[Evidence contract](topostitch-periodic.md#w324--observe-checked-history-without-admitting-motion) at [W324](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
271 source and 271 relocated-installed checks, with 2 existing skips each; workflow 2,520 tests and 45 subtests; full 14,788 tests and 328 subtests, with 18 skips. The real C642 original/relocated observation is identical, with 413 files preserved. All 400 installed files and 991 source/test hashes are verified.
**Limit:** Read-only schemas 2–5 after owner authentication. Motion/restart remains schema 2; schema 7, metal admission and native execution are outside scope. Historical C642 needs its recorded 1.1.5 compiler.

<a id="e_paired_junction_ownership"></a>
### E_PAIRED_JUNCTION_OWNERSHIP — Read-only paired-junction scope on exact W300 parent

[Evidence contract](topostitch-periodic.md#w325--bind-two-paired-bodies-and-both-held-neighbours) at [W325](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
82 proposed moving atoms, 780 held, including 164 atoms in four held paired neighbours. Six original paired groups; stack declarations 2/1 and 2/1. Both connection images/distances preserved; zero-motion and held/over-cap refusal checks pass.
**Limit:** No candidate coordinates, native execution, movement admission or geometric feasibility. W300 source scope; W326 separately binds the genuine W304 child/native context. W315 stopping rule retained.

<a id="e_paired_child_native_context"></a>
### E_PAIRED_CHILD_NATIVE_CONTEXT — Paired scope through genuine refinement descent and existing native capture

[Evidence contract](topostitch-periodic.md#w326--carry-paired-context-through-the-real-refined-child) at [W326](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
32 source/owner checks and 9 cold checks pass. All 862 identities, crystal frame, six pair-plane memberships/parameters, six literal stack planes (2/1 and 2/1), and both registered image connections survive into W304 refine-004. 38 input hashes/sizes verified; current remains postmr.
**Limit:** Read-only scope/context qualification, not a deformation, new native force evaluation, live derivative admission, geometric feasibility or scientific selection. All 780 non-scope atoms remain prospective held context.

<a id="e_paired_axis_response"></a>
### E_PAIRED_AXIS_RESPONSE — Local donor-pair versus acceptor-pair geometric response

[Evidence contract](topostitch-periodic.md#w327--compare-two-local-paired-rotation-directions) at [W327](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
28 primary checks, 7 cold checks and 72 analytical derivative comparisons pass. Both directions change epsilon while preserving the crossover bond, four angles, zeta/alpha and each intact pair. Six attachment bonds, 24 boundary angles and six actual stack memberships distinguish collateral responses; neither direction dominates. Maximum probe motion is below 0.0003 Å.
**Limit:** Tiny reversible geometric probes, not new coordinates, native force evaluation, finite closure, density/packing support or an accepted repair. Nominal scalar changes and geometric plane tilts are not the complete native objective.

<a id="e_saved_paired_gradient"></a>
### E_SAVED_PAIRED_GRADIENT — Saved complete geometry projection and conditional rigid-axis reach

[Evidence contract](topostitch-periodic.md#w328--reuse-the-saved-complete-geometry-gradient) at [W328](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
27 primary and 6 cold checks pass. Saved corrected donor/acceptor projections are +8.433/+3.799 target units per degree epsilon. Common physical rotation keeps epsilon fixed and projects −4.634; symmetric relative rotation projects +6.116. Raw/corrected plane contributions remain distinct. Fixed-axis relative reach is at most 7.940 degrees at 1 Å and 23.860 at 3 Å.
**Limit:** No fresh native derivative, density response, finite model or selected mixture. Fixed-axis bounds apply only to the two rigid families, not general paired/backbone movement. A downhill saved geometry projection is not diffraction or repair acceptance.

<a id="e_coupled_pair_derivatives"></a>
### E_COUPLED_PAIR_DERIVATIVES — Fresh two-mode native directional derivatives

[Evidence contract](topostitch-periodic.md#w329--qualify-two-coupled-pair-directions-with-fresh-native-forces) at [W329](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
Common and symmetric-relative derivatives pass at both 0.001/0.0005-degree steps; maximum corrected error 6.91e-6, raw-plane error at least 1.029 target units/degree. Exactly 16 complete native gradients in both registered groups; 82 proposed atoms, 780 held, maximum probe 0.00027665 Å. Fresh baseline exactly matches W310; original source,selection,state,packing and hooks restore. 34 cold checks pass.
**Limit:** Complete native diagnostic preflight, not refinement or finite repair. Only two local directions at this source; no general 246-variable qualification, density support, chosen mixture or packing acceptance.

<a id="e_four_residue_accommodation"></a>
### E_FOUR_RESIDUE_ACCOMMODATION — Read-only four-residue coordinate partition and chemical obligations

[Evidence contract](topostitch-periodic.md#w330--separate-paired-base-cores-from-backbone-accommodation) at [W330](https://github.com/vecchioni-lab/NASolve/commit/5b968e0b27c51e5b6cccf542a32e2ded34abd0cb).
135 source checks and15 cold checks pass. Two21-atom paired base+C1 cores,31 possible flexible atoms,9 additional held outer-phosphate atoms,780 outside held. Four monomer planes,two pair planes,five pair distances,eight base/sugar joins,six flexible-to-held attachments,three fixed incoming joins,twelve source-relative sugar centres andsix stacks retained.105 nominal parameters; no implementation or movement.
**Limit:** Partition proposal only. Preserving rigid core geometry preserves source defects too; flexible covalent joins, sugar pucker/hand, stacking, packing and density remain live constraints. No new native evaluation, all-variable derivative qualification, model or refinement.

<a id="e_partitioned_motion_arithmetic"></a>
### E_PARTITIONED_MOTION_ARITHMETIC — Additive mixed rigid/flexible arithmetic and installed qualification

[Evidence contract](topostitch-periodic.md#w331--compose-rigid-cores-and-flexible-coordinates) at [W331](https://github.com/vecchioni-lab/NASolve/commit/638e6c3fbf791197572e0b4443c28591f87635e9).
233 source and233 relocated-installed checks pass; smoke164 plus6 subtests. Independent derivatives at zero/nonzero rotation include two explicit image contacts. Installed W330 zero binding has105 parameters,73 movable and789 fixed atoms. All400 previous package files unchanged; new wheel has401 files; six entrypoints and pipcheck pass.
**Limit:** Arithmetic only; old native motion interfaces refuse the new type. No native mixed-gradient qualification, optimizer, finite repair, density or scientific selection. Last full-tested runtime remains W324; full gate required before integration/release.

<a id="e_partitioned_native_derivatives"></a>
### E_PARTITIONED_NATIVE_DERIVATIVES — All105 mixed-coordinate native derivative qualification

[Evidence contract](topostitch-periodic.md#w332--qualify-all-mixed-parameters-under-both-native-junctions) at [W332](https://github.com/vecchioni-lab/NASolve/commit/638e6c3fbf791197572e0b4443c28591f87635e9).
All105 parameters pass both predeclared step sizes:210 derivatives, maximum corrected error0.000114981 atA8 C4-prime z, below0.001. Exactly428 full gradients in both image groups,61.51s. Maximum probe0.0001 Å. Raw force fails18 comparisons. State/source/packing/hooks/selection restore; tightened callback limit refuses without another native call.546 cold checks.
**Limit:** Complete derivative-only native preflight at one source, not a finite fit or displaced-point qualification. No chemical/density/packing acceptance or selected model. Original440-call cap not deliberately exhausted; refusal exercised with tightened428 limit.

<a id="e_local_accommodation_tangent"></a>
### E_LOCAL_ACCOMMODATION_TANGENT — Two fixed first-order geometric comparisons with Cartesian metric

[Evidence contract](topostitch-periodic.md#w333--distinguish-torsion-motion-from-angle-strain) at [W333](https://github.com/vecchioni-lab/NASolve/commit/638e6c3fbf791197572e0b4443c28591f87635e9).
Bond-only:42 active constraints,rank42/nullity63,85.32% epsilon leverage retained, but max-positive-epsilon tangent raises native geometry target and worsens the already-open donor O3-C3-C2 angle. Bonds plus80 active covalent/image angles:122 rows,rank105/nullity0,stable at1e-10/1e-8 thresholds.238 primary checks;123 cold checks and24465 independent scalar derivative comparisons.
**Limit:** First-order tangent at a flawed source, preserving observed not ideal values. Not finite feasibility or global impossibility. Other torsions/stacking/packing/density are not hard constraints; no native calls, optimizer or model. No automatic window expansion or restraint weakening follows.

<a id="e_finite_torsion_continuation"></a>
### E_FINITE_TORSION_CONTINUATION — Fixed-ray finite displacement and returned native derivative qualification

[Evidence contract](topostitch-periodic.md#w334--measure-the-cost-of-a-finite-five-degree-turn) at [W334](https://github.com/vecchioni-lab/NASolve/commit/4c2fe535268f4441f6cb035f891817f75b45cf8d).
One bounded scalar continuation reaches epsilon+5 degrees in9 measurements; maximum atom move0.035723A. Returned105 parameters pass210 native derivative comparisons;432 full gradients per image group,59.97s;549 cold checks. D7 O3-C3-C2 angle worsens115.709 to118.179 degrees, geometry target+10.4368;12 sugar signs retained,94 covalent lengths change<=0.000999A, no new positive contacts, other junction fixed. Source/install241 tests each,smoke164+6 subtests.
**Limit:** Finite unrefined construction, not geometry minimization, useful35-degree repair, chemical acceptance or diffraction evidence. Original source refinement headers remain provenance, not new statistics. Written PDB epsilon change5.0103 degrees is distinct from full-precision+5. Controlled recovery remains open.

<a id="e_fixed_epsilon_recovery_direction"></a>
### E_FIXED_EPSILON_RECOVERY_DIRECTION — One returned-point projected native descent direction

[Evidence contract](topostitch-periodic.md#w335--test-recovery-with-the-gained-torsion-held) at [W335](https://github.com/vecchioni-lab/NASolve/commit/4c2fe535268f4441f6cb035f891817f75b45cf8d).
Preserving moving covalent/image bond lengths plus epsilon gives43 constraints,rank43/nullity62,condition2.059,stable at1e-10/1e-8. Single projected native downhill direction has target slope−428.020 per collective Cartesian norm A, but donor sugar-angle slope+2.92424 degrees per same norm; fails local angle-recovery criterion.117 cold checks include4515 independent constraint derivatives.
**Limit:** One failed direction, not global or fixed-window impossibility. Tiny directional arithmetic probes only; no fresh native calls, optimization, finite model, diffraction or acceptance. Total geometry descent does not ensure recovery of this particular strained angle.

<a id="e_constrained_local_recovery"></a>
### E_CONSTRAINED_LOCAL_RECOVERY — One bounded constrained geometry fit and independent saved-return audit

[Evidence contract](topostitch-periodic.md#w336--recover-the-sugar-angle-while-retaining-local-epsilon) at [W336](https://github.com/vecchioni-lab/NASolve/commit/4c2fe535268f4441f6cb035f891817f75b45cf8d).
One SLSQP fit retains local epsilon +5.0 degrees and restores the donor sugar angle from 118.2 to 115.7 degrees, with both native image groups and 789 fixed atoms retained. Maximum movement 0.099 A; image bond 1.641 to 1.613 A; 12 sugar signs retained; native target 6254.29 (seed) to 6172.44. The 80-iteration limit follows 189 fit calls, with 20 active inscribed-box components: feasible but unconverged. Initial exact export refuses native/source rounding; established held-source restoration is independently audited without refitting. All 210 returned derivatives pass, with 434 calls per group and 559 cold checks; seven local controls and native feasible/budget controls pass.
**Limit:** Local geometry-only feasible return, not converged minimization, ordinary diffraction refinement, scientific adoption or general larger-turn repair. Safe parameter boxes are narrower than the 0.1 A atom cap. Three new positive directed contacts and three cleared; total repulsion decreases. Written epsilon gain 4.95 degrees differs from full-precision 5.0 due to PDB rounding. No public solver/native admission, Pine integration or combined-main qualification.

<a id="e_published_main_compatibility_w337"></a>
### E_PUBLISHED_MAIN_COMPATIBILITY_W337 — Published-main integration and relocated installed/history qualification

[Evidence contract](topostitch-periodic.md#w337--qualify-published-main-and-older-refinement-readers) at [W337](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Published main c438d8a integrated; full 15083 passed/18 skipped/330 subtests. Source and relocated-installed affected panels each 1076 passed/3 skipped/59 subtests. All 410 package files and ten frozen workers verified. W304 installed readback and exact relocated C642 context/413 files preserved with recorded compiler 1.1.5 and NumPy 2.5.3; public 1.1.4 correctly refuses. Old/current readers both refuse NumPy 2.5.5 on its version field alone; model and numerical fields unchanged.
**Limit:** No native scientific execution, model mutation, adoption, mixed-motion admission or unpublished Cedar/Alder merge. Original harness setup failures are separately retained; exact combined tree qualifies after correction.

<a id="e_manual_recovery_receiving"></a>
### E_MANUAL_RECOVERY_RECEIVING — Existing manual checkpoint intake and fresh numerical restraint interpretation

[Evidence contract](topostitch-periodic.md#w338--receive-the-return-with-unchanged-numerical-restraints) at [W338](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
W336 imported as manual-002 REVIEW child of genuine W304 refine-004, current postmr unchanged. All 862 identities/non-XYZ bytes retained; exactly 73 coordinate records changed; all 269 original source files and earlier checkpoints unchanged. One fresh Phenix 2.2.1-6174 interpretation has the same 3649 proxy parameters, nonmodel inputs and two inherited image-bond declarations. Cold owner readback passes without repeating native execution.
**Limit:** Manual receiving and exact interpreted targets only; no optimization, ordinary diffraction recovery, new R statistics, automatic selection, GUI adoption or general mixed-motion admission. PDB refinement headers remain source provenance; manual metrics are empty.

<a id="e_matched_ordinary_local_return"></a>
### E_MATCHED_ORDINARY_LOCAL_RETURN — Matched complete ordinary recoveries and cold endpoint comparison

[Evidence contract](topostitch-periodic.md#w339--compare-the-local-return-with-equal-ordinary-recovery) at [W339](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Two complete Phenix2.2.1-6174 three-cycle runs retain862 identities, both active connections,12 sugar signs,1902 filtered observations/124Free and postmr selection. Control Rwork/Rfree0.1827/0.2605 versus seed0.1965/0.2749; D7 epsilon54.6 versus50.1 degrees, original46.3. Seed has shorter image bond and better local sugar/pair geometry. Input I/SIGI/flags match exactly; output F/SIGF differ only by common0.96211683 scale. Same normalized settings and seam target definitions; no demonstrated seed advantage.
**Limit:** Same automatic policy, different numerical XYZ weights; logged choices are not independent live coefficient receipts. No final full monomer-target recapture, map-based acceptance, general repair or adoption. Control caller serialization failure preserved after native success; cold owner readback avoids native repetition.

<a id="e_matched_endpoint_fixed_maps"></a>
### E_MATCHED_ENDPOINT_FIXED_MAPS — Predeclared fixed-map spatial comparison and direct Fourier cross-check

[Evidence contract](topostitch-periodic.md#w340--inspect-both-recovered-models-in-each-fixed-map) at [W340](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Five comparison regions and two crystal-image scenes fixed before reading spatial maps. All862 atoms sampled in both positions in all4 saved unfilled maps;1902 coefficients/124Free retained. Direct checks at all66 displayed atoms,528 comparisons, preserve symmetry within4.5e-15. D7 O3/C8 P have2Fo support around2.85/2.4sigma but tiny position differences; B1 P negative difference remains, movement changes its direct density below0.01sigma within either fixed map.133 cold checks pass, two offline inspectors and editable slices supplied.
**Limit:** Model-assisted4.19A maps includingFree reflections, not independent validation or ranking. Per-map sigma scales. Grid/image interpolation differs by up to0.142sigma; direct samples used for tiny center differences. No automatic red-density gate, new fit, adopted model or browser interaction qualification.

<a id="e_saved_parameter_bound_audit"></a>
### E_SAVED_PARAMETER_BOUND_AUDIT — Saved-endpoint tangent-cone and independent attachment audit

[Evidence contract](topostitch-periodic.md#w341--distinguish-parameter-limits-from-the-atom-motion-limit) at [W341](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Twenty parameter-box faces active at W336 endpoint. Rigid-core maxima0.071/0.063A remain below0.1A cap; only C8OP1 reaches0.099A reserve. Saved-gradient Cartesian-unit descent magnitudes0.764 with boxes,253 without,222 retaining the reserve to first order. Independent reconstruction and gradient/attachment checks pass43 controls. Tiny1e-5A probes retain789 held atoms and0.1A cap;10 mobile attachment bonds improve,4 worsen in reserve control.
**Limit:** Fixed-derivative calculation, not fresh energy evaluation or a finite chemical repair. Reserve-tangent finite probe exceeds0.099A by5.1e-10A at second order, so finite steps require exact nonlinear radius constraints. Original solver remains iteration-limited. No native calls, model files, widened cap/window or adoption.

<a id="e_local_exact_radius_controls"></a>
### E_LOCAL_EXACT_RADIUS_CONTROLS — Ignored local radius arithmetic and fake-callback boundary controls

[Evidence contract](topostitch-periodic.md#w342--check-exact-radius-constraints-before-native-recovery) at [W342](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
14 mathematical tests and228 saved-state checks pass. All73 radius constraints/105 derivatives checked at two steps:15330 comparisons,maxerror2.97e-8. Safe0.08A rigid translation refused by old axis-box is admitted by radius arithmetic. Actual W341 tiny second-order reserve excursion refuses before callback; geometry targets and separate request/native-call budgets also refuse. Original410 installed files unchanged.
**Limit:** Local private helper and fake callbacks only; zero native force or optimizer calls. Exact radius constraints alone do not make generic SLSQP trials feasible; feasible-step behavior remains required before native recovery. No public API, model export, cap/window change or scientific acceptance.

<a id="e_isolated_cedar_merge_assessment"></a>
### E_ISOLATED_CEDAR_MERGE_ASSESSMENT — Isolated compatibility assessment; no branch integration

[Evidence contract](topostitch-periodic.md#w343--assess-stable-cedar-without-changing-branches) at [W343](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Pinned Cedar b6bcfdf2 has no runtime conflict against Willow4e5caf68; only CHANGELOG and current handoff conflict. Pinef7d8bc44 proposed merge is byte-identical to Cedar. One construction-order/relocation regression passes on each exported tree,9.01s and8.98s.
**Limit:** No actual merge, second full suite or native refinement. Scope is the pinned candidate; later published main bbe2cc60 includes final guide changes and was not reassessed here.

<a id="e_local_mixed_feasible_step"></a>
### E_LOCAL_MIXED_FEASIBLE_STEP — Local one-step restoration and fake-objective proof

[Evidence contract](topostitch-periodic.md#w344--restore-a-mixed-coordinate-step-without-deforming-rigid-cores) at [W344](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
10 synthetic controls and17 cold checks pass. W341 tangent proposal receives a bounded inward parameter correction; both fake objective poses meet0.099A reserve, rigid cores remain rigid and789 held atoms exact. Independent coordinates agree within2.3e-15A; re-anchoring control retains original physical cap.410 installed files unchanged.
**Limit:** One step using a linear stand-in built from saved forces; no new native objective, optimizer, convergence, equality retraction, model export or chemical acceptance. A declared strictly interior anchor is required; this is not a nearest-point projection. Epsilon/sugar are final candidate constraints, distinct from physical-domain gates at every objective call.

<a id="e_repeated_feasible_step_retention"></a>
### E_REPEATED_FEASIBLE_STEP_RETENTION — Repeated fake-objective control and later-failure retention

[Evidence contract](topostitch-periodic.md#w345--retain-the-last-accepted-pose-through-repeated-steps-and-failure) at [W345](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
7 mathematical controls and133 cold checks pass.20 fixed-direction steps/41 fake calls retain0.099A original reserve and789 held atoms; actual sugar115.708956deg and epsilon51.262476deg satisfy prior bounds. Injected call7 failure returns identical clean two-step state, with failed proposal separate.410 installed files unchanged.
**Limit:** Only0.000200A cumulative numerical control with saved-force linear stand-in. No fresh native energy, constrained direction selection, convergence, crash persistence, model export or chemical acceptance.

<a id="e_native_witness_consumer"></a>
### E_NATIVE_WITNESS_CONSUMER — Read-only native witness consumer and refusal audit

[Evidence contract](topostitch-periodic.md#w346--consume-native-coordinate-and-gradient-witnesses-without-widening-scope) at [W346](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
Both20-file manifests plus4 source refs verify. Three original scored states and14 updated states bind post-target coordinates; updated80-index native force ordering observed. Six sampled derivatives at one rotated pose independently reproduce max3.794e-9<1e-8.14 storage and10 gradient refusal controls pass. Baseline48 versus expanded80 selections remain separate.
**Limit:** Zero new native calls. Alder859-atom/192-parameter/1.5A proof only; no Willow862/.099 transfer, all-pose/full-optimizer qualification, package integration or ordinary adoption.

<a id="e_private_motion_package_seam"></a>
### E_PRIVATE_MOTION_PACKAGE_SEAM — Private source-qualified package identity and original-cap controls

[Evidence contract](topostitch-periodic.md#w347--share-one-private-motion-type-without-replacing-alder) at [W347](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
17 checks pass in Phenix2.2.1-6174 Python without native target calls. W334 motion source bytes unchanged, relative helper imports share one class namespace, actual Alder SelectedMotion uses that type, ordinary Alder imports untouched. Original1.5A cap retained after reanchor; explicit test reserve1.499A and local envelope3A remain distinct.
**Limit:** Private arithmetic bundle only; fake Objective not a native representation adapter. No live fit, unrestricted optimizer, portable native runtime, product installation or scientific adoption.

<a id="e_bounded_iterative_native_consumer"></a>
### E_BOUNDED_ITERATIVE_NATIVE_CONSUMER — Saved bounded-native iteration consumer and scientific comparison boundary

[Evidence contract](topostitch-periodic.md#w348--consume-bounded-native-motion-without-equating-score-and-chemistry) at [W348](https://github.com/vecchioni-lab/NASolve/commit/42a0d43f40ce24fef28c75f8625c34be8f08c5d4).
110 unique references and11 accepted receipts authenticated; exact last-valid checkpoint retained. Independent endpoint movement0.05081A and DT contact measurements match. Producer:10accepted/20gradient-target calls+2scalar replays,216coldchecks,STEP_LIMIT. Frozen Rwork/Rfree0.3302/0.3405 to0.3299/0.3397; DT Hg-O4 shortens2.093 to2.071A. Both intended N3 bonds approach native2.1A targets; all O4 distances remain above native2.016A repulsion threshold.
**Limit:** No new native calls or derivative tests and no rerun of216 producer checks. Shorter O4 distance is not alone a new clash; native term and intended-contact context required. No convergence, ordinary adoption, Willow transfer or complete crash-resume claim.

<a id="e_installed_disjoint_join_retraction"></a>
### E_INSTALLED_DISJOINT_JOIN_RETRACTION — Installed finite disjoint-join correction and analytic pullback

[Evidence contract](topostitch-periodic.md#w349--install-finite-disjoint-join-correction-without-native-admission) at [W349](https://github.com/vecchioni-lab/NASolve/commit/a4cb4f6467f36395cc02706d3779d5404ec086bb).
22 new cases; source and relocated-wheel affected panels each263pass; smoke165pass+8subtests.410 package files match and5CLI help paths pass.8saved A01 poses match pinned private construction to floating precision; no new native calls.
**Limit:** Pure coordinate API; original physical cap must be rechecked after correction. No overlapping joins, moving rigid-held endpoints, angle/chemical acceptance, native admission, or full integration claim.

<a id="e_original_bound_join_composition"></a>
### E_ORIGINAL_BOUND_JOIN_COMPOSITION — Installed join correction under stage and original physical limits

[Evidence contract](topostitch-periodic.md#w350--retain-the-original-physical-limit-after-join-correction) at [W350](https://github.com/vecchioni-lab/NASolve/commit/da38b65934b17f4f07f65e7a7d1d5dbe4ff411c3).
12 additional cases; source and relocated-wheel panels each 275 pass; smoke 165 pass plus 8 subtests. All 410 package files match and five CLI help paths pass. A 1.000 A raw move becoming 1.035 A after correction is refused by a 1 A cap; cumulative re-anchoring cannot reset the original bound.
**Limit:** Pure explicit composition; original/source identity remains caller-owned. Raw construction can exceed original cap only if corrected back inside and within stage envelope. No native admission, chemistry, overlapping joins, moving rigid-held endpoints or integration claim.

<a id="e_shared_caller_scored_pose_trace"></a>
### E_SHARED_CALLER_SCORED_POSE_TRACE — Shared composition traced to saved native scored coordinates and forces

[Evidence contract](topostitch-periodic.md#w351--trace-shared-motion-through-the-saved-native-scored-pose) at [W351](https://github.com/vecchioni-lab/NASolve/commit/da38b65934b17f4f07f65e7a7d1d5dbe4ff411c3).
20 saved evaluations traced across 13 anchored sources. Shared/request coordinate difference <=3.6e-15 A per component; pullback difference <=3.5e-18. Actual movement <=1.0781 A inside 1.499 A reserve / 1.5 A cap. Exact saved request/actual hashes, pre/post witnesses, gradient order and restoration bind. No substantive mismatch or runtime fix.
**Limit:** Only 1/20 new arrays has old exact request hash; numerical equivalence cannot inherit historical native receipts. No fresh native calls or consumer admission, no Willow scientific transfer.

<a id="e_shared_composition_fresh_native"></a>
### E_SHARED_COMPOSITION_FRESH_NATIVE — Fresh native scored-pose receipts for installed join composition

[Evidence contract](topostitch-periodic.md#w352--obtain-fresh-native-receipts-for-the-installed-join-composition) at [W352](https://github.com/vecchioni-lab/NASolve/commit/da38b65934b17f4f07f65e7a7d1d5dbe4ff411c3).
Three fresh native gradient/target calls plus two scalar initialization replays. Targets/Cartesian gradients match saved controls exactly; parameter gradients within 3.5e-18. Eight joins, 23 signs, 779 held sites and 11,170 native geometry terms retained. Exact start replay, ordinary namespace unchanged, state restored; owned process stopped after 28.09 s.
**Limit:** Same A01 poses, not a new fit or Willow transfer. No ordinary native admission, optimizer adoption, or general chemical acceptance. Carried/repeated rigid anchors and periodic closure require separate qualification.

<a id="e_carried_sugar_anchor_arithmetic"></a>
### E_CARRIED_SUGAR_ANCHOR_ARITHMETIC — Installed carried-anchor sugar attachment correction and analytic pullback

[Evidence contract](topostitch-periodic.md#w353--carry-independent-sugar-endpoints-with-rigid-base-anchors) at [W353](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
14 new cases; source/relocated-installed panels each 289 pass, smoke 165 plus 8 subtests. Pinned Willow pose retains 14 selected lengths, 42 rigid atoms, 789 held sites and five-degree epsilon change inside original 0.1 A cap; max correction 0.00008418 A.
**Limit:** Arithmetic only. Each flexible endpoint has one anchor; no overlapping flexible constraints or periodic inference. Native changed-map derivative, ring geometry, closure, diffraction and ordinary adoption remain open.

<a id="e_carried_anchor_native_derivatives"></a>
### E_CARRIED_ANCHOR_NATIVE_DERIVATIVES — Native carried-anchor derivatives with both registered crystal connections

[Evidence contract](topostitch-periodic.md#w354--qualify-carried-anchor-forces-under-both-native-crystal-connections) at [W354](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
210 derivatives pass, worst0.00011497 versus0.001 tolerance;432 complete geometry gradients,14 retained lengths,550 cold checks. Observation60.17s, processes stopped; old source/runs/selection, exact baseline and packing restored.
**Limit:** No new fit or refinement: donor sugar angle remains118.18deg/3.51sigma and geometry target6254.29 versus source6243.86. Recovery, density support, periodic closure and ordinary adoption remain open.

<a id="e_carried_recovery_feasibility"></a>
### E_CARRIED_RECOVERY_FEASIBILITY — Changed-map warm-start feasibility and rank audit

[Evidence contract](topostitch-periodic.md#w355--recheck-recovery-feasibility-after-changing-the-attachment-map) at [W355](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W336 attachment projection moves at most0.008930 A; radius0.099 A and epsilon error4.10e-6deg remain, but sugar angle rises115.70896→116.00685deg. New map rank91/nullity14 at two thresholds; condition40.27. No native calls.
**Limit:** Neither saved start is ready for the new constrained recovery. Old scored receipts do not transfer; feasibility restoration and fresh native observation remain required.

<a id="e_carried_geometric_restoration"></a>
### E_CARRIED_GEOMETRIC_RESTORATION — Bounded geometric feasibility restoration

[Evidence contract](topostitch-periodic.md#w356--restore-sugar-feasibility-with-exact-attachments) at [W356](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W356 restores donor sugar angle to115.70887deg while retaining +5deg epsilon,14 lengths,42 rigid and789 held atoms. Max original move0.09899 A. One geometric SLSQP solve,3 iterations,551 coordinate evaluations,64 cold checks; zero native calls.
**Limit:** Feasible initialization only; complete native geometry, packing, diffraction and restrained recovery remain unqualified for these new coordinates.

<a id="e_carried_recovered_native_observation"></a>
### E_CARRIED_RECOVERED_NATIVE_OBSERVATION — Fresh native observation of recovered carried-anchor pose

[Evidence contract](topostitch-periodic.md#w357--observe-native-costs-of-the-feasible-recovery) at [W357](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W357 scores the exact feasible W356 pose: geometry6175.54 vs source6243.86 and strained seed6254.29; source sugar angle and14 lengths retained.13 complete native gradients, exact candidate/seed replay,36 cold checks and source/state restoration. Packing tradeoffs remain; no refinement or diffraction acceptance.
**Limit:** Geometric initialization has lower total target but local packing/angle costs remain. Full precision and rounded PDB differ; no recovery convergence, diffraction score, ordinary selection or acceptance.

<a id="e_carried_feasible_native_direction"></a>
### E_CARRIED_FEASIBLE_NATIVE_DIRECTION — Native-gradient-informed feasible geometric direction

[Evidence contract](topostitch-periodic.md#w358--choose-and-restore-one-native-gradient-direction) at [W358](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W358 derives one rank91 native-gradient tangent direction and restores its finite proposal. Max extra movement0.001 A, predicted geometry change-0.60086, epsilon/sugar/14 lengths/rigid/held/original radius retained;85 cold checks. No new native score or acceptance.
**Limit:** One local direction and geometric restoration, not measured target descent or iterative optimizer; actual new coordinates need fresh native scoring.

<a id="e_carried_one_native_descent_step"></a>
### E_CARRIED_ONE_NATIVE_DESCENT_STEP — One measured constrained native geometry step

[Evidence contract](topostitch-periodic.md#w359--measure-one-constrained-native-descent-step) at [W359](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W359 measures one finite constrained native step: geometry6175.5385 to6174.9988, actual change-0.53973 vs predicted-0.60086; actual-step sufficient decrease passes.13 full gradients,36 cold observation checks and41 step/witness checks. Original radius,epsilon,sugar goal,14 lengths and held/rigid sites remain; no iterative convergence or diffraction acceptance.
**Limit:** One step only. Fresh native/requested coordinates retain different hashes; each scored replay is exact. Rounded PDB exceeds internal reserve, remains below owner cap, and is not an accepted restart. No ordinary adoption or diffraction claim.

<a id="e_carried_native_loop_last_valid"></a>
### E_CARRIED_NATIVE_LOOP_LAST_VALID — Bounded native repeated-consumer stop and last-valid retention

[Evidence contract](topostitch-periodic.md#w360--retain-the-last-native-step-after-restoration-stops) at [W360](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W360 bounded native consumer accepts one step6174.9988→6174.5984 then stops at the second geometric restoration200-objective budget before scoring it. Last accepted pose/target/gradient retained exactly;13 full gradients and68 cold checks. No wider cap, retry, convergence, ordinary admission or diffraction claim.
**Limit:** Five-step cap not reached: second geometric restoration stops before native evaluation. Need arithmetic-only diagnosis before any new consumer; no accepted restart or scientific selection.

<a id="e_native_restoration_stop_trace"></a>
### E_NATIVE_RESTORATION_STOP_TRACE — Passive arithmetic replay and feasible-iterate readback

[Evidence contract](topostitch-periodic.md#w361--separate-feasibility-from-nearest-point-convergence) at [W361](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W361 arithmetic-only native-environment replay reproduces200 completed objectives/201st refusal,28 callbacks. Independently reconstructed callback1 already passes existing finite geometry/physical gates and predicts descent. Nearest-point numerical convergence is stronger than feasibility restoration; no native score repeated.
**Limit:** Saved feasible iterate has no native score. Early return must retain all original finite gates and distinguish feasibility from optimizer convergence.

<a id="e_checked_feasible_return"></a>
### E_CHECKED_FEASIBLE_RETURN — Checked feasible-iterate private helper qualification

[Evidence contract](topostitch-periodic.md#w362--return-a-checked-feasible-restoration) at [W362](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W362 private helper returns only an iterate passing the existing finite gates, without claiming nearest-point convergence. Exact W360 failed-state regression now returns callback1 in2 objectives/368 coordinates; independent geometry and four refusal controls pass. No native scores or public API change.
**Limit:** Six focused arithmetic checks; private helper only. Source/identity, all chemistry, native replay and actual sufficient decrease still belong to the native consumer.

<a id="e_checked_feasible_native_loop"></a>
### E_CHECKED_FEASIBLE_NATIVE_LOOP — Bounded native recovery with checked feasible returns

[Evidence contract](topostitch-periodic.md#w363--complete-five-bounded-native-recovery-steps) at [W363](https://github.com/vecchioni-lab/NASolve/commit/6ed0e427c5732045b99ff3622ca67ddd64be5322).
W363 completes5 bounded native recovery steps with fresh forces/replay:6174.5984→6173.0977, max extra movement0.004999 A. Original radius0.09899 A,epsilon/sugar,14 lengths,rigid/held sites and12 signs retained.21 gradients,162 cold checks,299 chemical-readback checks; no ordinary or diffraction acceptance.
**Limit:** Stops at five-step limit, not convergence. Three of160 local angle proxies remain above nominal3; no density fit, matched refinement, ordinary admission or final serialized restart.

<a id="e_installed_joined_recovery"></a>
### E_INSTALLED_JOINED_RECOVERY — Installed joined-motion recovery and saved native interface replay

[Evidence contract](topostitch-periodic.md#w364--install-bounded-recovery-with-exact-last-state-retention) at [W364](https://github.com/vecchioni-lab/NASolve/commit/43f1af19b3218961d7ae7b2c7f20290762b9f9a1).
31 new guards; source/relocated installed283 each; smoke165+8. W360 retains exact last state after recorded failure; W363 replays5 accepted steps in original Python3.11. Host-runtime mismatch remains explicit. No fresh native calls.
**Limit:** Native caller and proposal construction remain separate; fresh installed-callback observation next. No ordinary, chemistry, density or larger-motion acceptance.

<a id="e_installed_recovery_native_step"></a>
### E_INSTALLED_RECOVERY_NATIVE_STEP — Fresh installed-driver native score and restoration

[Evidence contract](topostitch-periodic.md#w365--observe-one-installed-recovery-step-under-native-forces) at [W365](https://github.com/vecchioni-lab/NASolve/commit/43f1af19b3218961d7ae7b2c7f20290762b9f9a1).
One fresh installed-driver step exactly reproduces W363 first accepted parameters/points/native evaluation:6174.5984 to6174.2546.14 full gradients under20 cap;4 driver calls;76 cold checks. Both registered connections and original state restored.
**Limit:** One-step diagnostic limit, not convergence or new structural/diffraction improvement. Private proposal and ordinary admission remain separate.

<a id="e_recovery_finite_step_limit"></a>
### E_RECOVERY_FINITE_STEP_LIMIT — Finite per-atom step cap over the last accepted corrected pose

[Evidence contract](topostitch-periodic.md#w366--cap-each-corrected-step-from-the-last-accepted-model) at [W366](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
10 new guards; source/installed293 each, smoke165+8,410 files match. W360/W363 saved moves fit0.001 A cap;0.0005 A refuses before trial score and retains exact prior state. No new native forces.
**Limit:** Optional arithmetic boundary only; original/stage caps and ordinary admission unchanged. W365 native receipt stays pinned to43f1af19. No Alder adoption or generalized solver.

<a id="e_two_consumer_contract_decision"></a>
### E_TWO_CONSUMER_CONTRACT_DECISION — Two actual motion consumers retain distinct native and restoration contracts

[Evidence contract](topostitch-periodic.md#w367--retain-distinct-proposal-and-native-scoring-contracts) at [W367](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
53 read-only checks reuse pinned A1310/A1320/W348/W351 and W362/W363/W365 evidence. Shared physical-metric algebra confirmed in existing records; 19/20 Alder request/scored arrays differ and its Cartesian gradient is mobile-only. Retain existing native/proposal owners; no runtime patch or new native/optimizer calls.
**Limit:** No common optimizer/admission or new scientific result. A future adapter must explicitly bind actual frame lineage and gradient scope; rank and finite constraints stay caller-owned.

<a id="e_larger_local_recovery_step"></a>
### E_LARGER_LOCAL_RECOVERY_STEP — Fresh larger local native step against saved matched-start control

[Evidence contract](topostitch-periodic.md#w368--one-larger-local-step-against-the-saved-five-step-control) at [W368](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One predeclared 0.005 A proposal passes unchanged geometry/source constraints and installed finite-step cap. Fresh native target 6174.5984 to 6173.1523 versus saved five-step 6173.0977; 96.4% of gain, 2 versus 10 candidate score/replay calls. 14 gradients, 81 cold and 299 chemical checks; original state restored, control not rerun.
**Limit:** One small local step; three angle outliers remain and worst angle/target are slightly worse than the small-step control. No convergence, wall-time speedup, density/Rfree or ordinary adoption. Parked without a correctness discrepancy.

<a id="e_remaining_sugar_angle_room"></a>
### E_REMAINING_SUGAR_ANGLE_ROOM — Saved angle-strain ownership and corrected-map sensitivity

[Evidence contract](topostitch-periodic.md#w369--identify-the-remaining-sugar-angle-tradeoff) at [W369](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Saved W368 target decrease is dominated by bonds/chirality while angle cost rises 0.01113. Three inherited flexible sugar angles retain rank-three local response after preserving epsilon and donor sugar angle to first order; original per-atom reserve slack remains. 53 arithmetic and 54 cold checks, zero native/optimizer calls; finite repair untested.
**Limit:** First-order response and individual radial slack do not prove simultaneous finite repair under all chemistry, packing and source limits. No model export, native score, density or adoption.

<a id="e_angle_directed_local_proposal"></a>
### E_ANGLE_DIRECTED_LOCAL_PROPOSAL — Improve inherited sugar angles in a bounded geometric proposal

[Evidence contract](topostitch-periodic.md#w370--improve-the-inherited-angles-in-a-bounded-geometric-proposal) at [W370](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One bounded 0.005 A proposal improves all three sugar angles; 8 finite,10 chemistry,46 cold checks pass. No local new outlier; native acceptance remains separate.
**Limit:** Surrogate improvement and local geometry do not establish packing, native decrease or acceptance.

<a id="e_angle_native_refusal"></a>
### E_ANGLE_NATIVE_REFUSAL — Retain the accepted native model after angle-directed refusal

[Evidence contract](topostitch-periodic.md#w371--keep-the-accepted-model-when-the-full-native-target-refuses-the-move) at [W371](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Four driver score/replay calls reject target increase6173.1523→6174.1324 and retain W368 exactly.33 cold checks; success-only private observer then fails.
**Limit:** W371 final in-process restoration was not completed; W372 supplies a separate fresh observation.

<a id="e_native_refusal_consumer"></a>
### E_NATIVE_REFUSAL_CONSUMER — Finish private native witnessing for rejected candidates

[Evidence contract](topostitch-periodic.md#w372--finish-native-witnessing-on-a-rejected-candidate) at [W372](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
19 pure controls; fresh same-candidate refusal,14 full gradients,47 cold checks; actual scored/retained states separate and baseline/source/packing/reflections/selection restored. Bond+1.252 versus angle−0.321 explains refusal.
**Limit:** Private one-trial consumer only; no public runtime change, new accepted pose, ordinary refinement or diffraction result.

<a id="e_bond_preserving_angle_room"></a>
### E_BOND_PRESERVING_ANGLE_ROOM — Measure angle freedom with internal bond lengths preserved

[Evidence contract](topostitch-periodic.md#w373--preserve-internal-bond-lengths-while-testing-sugar-angle-freedom) at [W373](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
99 bonds:49 rigid-core,9 held,14 existing attachments,27 active internal lengths. With epsilon/donor angle,rank29 leaves62 of91 physical directions and rank3 selected angle response.48 arithmetic+22 independent directional checks.
**Limit:** First-order room only; finite restoration, original-radius feasibility, full chemistry and native decrease remain untested. Zero native/optimizer calls and no model export.

<a id="e_finite_bond_preserving_angles"></a>
### E_FINITE_BOND_PRESERVING_ANGLES — Retain finite angle progress while restoring internal bond lengths

[Evidence contract](topostitch-periodic.md#w374--restore-internal-bond-lengths-while-retaining-angle-progress) at [W374](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One finite correction improves each angle about0.100deg while99 local bonds remain within1e-8A;max atom motion0.001632A.6 finite checks,10 chemistry gates,52 cold checks; original caps/epsilon/donor/attachments/signs remain.
**Limit:** Private geometry only; three inherited angle outliers remain and native acceptance is separate.

<a id="e_native_bond_preserving_refusal"></a>
### E_NATIVE_BOND_PRESERVING_REFUSAL — Measure complete native cost of the bond-preserving candidate

[Evidence contract](topostitch-periodic.md#w375--measure-the-bond-preserving-candidate-with-native-forces) at [W375](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Native bond change−0.00000182 and angle−0.04331; dihedral/chirality/packing offset gains,total+0.005922 versus previous+0.9801. Exact W368 retained,14 full gradients,50 cold checks, original state restored and jobs stopped.
**Limit:** Geometry-target units, not R factors. No accepted new model, ordinary refinement, full bend or force-curvature diagnosis.

<a id="e_native_guided_bond_direction"></a>
### E_NATIVE_GUIDED_BOND_DIRECTION — Guide bond-preserving angle progress with the native gradient

[Evidence contract](topostitch-periodic.md#w376--let-native-forces-guide-bond-preserving-angle-progress) at [W376](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One bounded native-led direction plus finite restoration improves each selected angle~0.100deg;99 local bonds fixed,max atom step0.004213A.56 cold checks and10 chemistry gates; native prediction−1.77524,not a score.
**Limit:** Private fixed-scope geometry proposal; no native score, general bend or acceptance.

<a id="e_accepted_score_observer_failure"></a>
### E_ACCEPTED_SCORE_OBSERVER_FAILURE — Preserve actual accepted scores after a private observer assertion

[Evidence contract](topostitch-periodic.md#w377--preserve-the-first-accepted-scores-despite-an-observer-assertion) at [W377](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Installed driver accepts6173.152305→6171.603916 with4actual witnesses; observer then fails tuple/list equality.21 cold checks authenticate saved accepted result and stopped jobs.
**Limit:** Final restoration incomplete in W377; later W378 is a separate fresh observation.

<a id="e_complete_native_guided_acceptance"></a>
### E_COMPLETE_NATIVE_GUIDED_ACCEPTANCE — Complete accepted-state witnessing and native contact readback

[Evidence contract](topostitch-periodic.md#w378--complete-accepted-state-witnessing-and-contact-readback) at [W378](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
16 actual assertion regressions; fresh same candidate reproduces all W377 scores/state exactly,14full gradients,56cold checks,original state restored. Native target−1.54839; image join1.61186→1.60915A;8069directed nonbonded pairs unchanged.
**Limit:** One experimental accepted step, not scientific selection, ordinary refinement, diffraction gain or full angle recovery.

<a id="e_current_state_geometric_callable"></a>
### E_CURRENT_STATE_GEOMETRIC_CALLABLE — Reuse the private proposal from current accepted coordinates

[Evidence contract](topostitch-periodic.md#w379--reuse-the-proposal-from-the-actual-accepted-state) at [W379](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
First input exactly replays qualified parameters/coordinates/prediction; a new accepted input produces a different bounded proposal.42 callable/source/refusal checks,58 second-pose cold checks,10 chemistry gates.
**Limit:** Private scoped callable; fresh native-force provenance remains caller-owned. Unused inherited metadata corrected separately without repeating arithmetic.

<a id="e_live_current_state_native_recovery"></a>
### E_LIVE_CURRENT_STATE_NATIVE_RECOVERY — Receive the second-state proposal through the live native caller

[Evidence contract](topostitch-periodic.md#w380--receive-the-second-proposal-through-the-live-native-caller) at [W380](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Live current-state/full-gradient callback reproduces the second proposal exactly, accepts native6171.603916→6170.362916;14 gradients,59 cold checks,original state restored. Two accepted steps total−2.78939 and~0.20deg angle progress;99 original local lengths retained.
**Limit:** Three inherited angle outliers remain. Image bond can vary; no general packing/diffraction/ordinary acceptance. Native work parked before longer trajectory.

<a id="e_independent_leg_receipt_audit"></a>
### E_INDEPENDENT_LEG_RECEIPT_AUDIT — Read-only independent-leg evidence audit

[Evidence contract](topostitch-periodic.md#w381--audit-independent-leg-evidence-without-repeating-native-work) at [W381](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
566 saved-evidence checks, including 42 transforms and 84 endpoint distances. Adds common-body-image and explicit frame/indexing acceptance scope to existing queue.
**Limit:** No native replay, public importer or assembly qualification; one recorded owner manifest coverage gap.

<a id="e_sustained_recovery_saved_state_plan"></a>
### E_SUSTAINED_RECOVERY_SAVED_STATE_PLAN — Saved-state cumulative geometry and sustained-recovery plan

[Evidence contract](topostitch-periodic.md#w382--separate-step-limits-from-sustained-structural-recovery) at [W382](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
76 saved-state checks bind consecutive accepted native poses/evaluations and geometry. Each step changes monitored normal angles <0.05deg; cumulative maximum0.06350deg. Existing S04 queue now declares geometry success, references, stopping and separate diffraction support.
**Limit:** Planning/readback only; cumulative tolerances and experiment budgets remain to qualify. No native run, policy change, geometry convergence or diffraction acceptance.

<a id="e_saved_accepted_refused_stop_review"></a>
### E_SAVED_ACCEPTED_REFUSED_STOP_REVIEW — Saved accepted/refused structural stop discrimination

[Evidence contract](topostitch-periodic.md#w383--distinguish-local-deterioration-from-distance-to-the-original-model) at [W383](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
234 saved-data checks compare original source, W368 baseline, two refused trials and two accepted returns. Independent local contact/packing evidence is needed beyond aggregate target or orientation change.
**Limit:** No new native call, force evaluation, threshold qualification or chemistry acceptance. Refused trial per-pair packing was not captured; held connection outliers remain.

<a id="e_actual_refused_trial_packing"></a>
### E_ACTUAL_REFUSED_TRIAL_PACKING — Fresh refused-trial native packing witness

[Evidence contract](topostitch-periodic.md#w384--bind-packing-to-the-actual-refused-trial) at [W384](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
67 saved controls; one complete Phenix2.2.1-6174 observation (16 full gradients);76 cold checks. All four scores and full gradients reproduce W375 exactly. Trial packing+0.0158454 versus retained W368; target+0.0059218, refused. Native state/source/selection restored.
**Limit:** Private observer only; no public API/schema/dependency change, trajectory, threshold qualification or diffraction claim. Raw directed pairs are not unique physical clashes.

<a id="e_callable_trial_local_chemistry"></a>
### E_CALLABLE_TRIAL_LOCAL_CHEMISTRY — Private per-pose frozen local chemistry reader

[Evidence contract](topostitch-periodic.md#w385--read-local-chemistry-at-each-declared-trial-pose) at [W385](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
119 checks exactly replay W375/W378/W380 local chemistry and planes; an intentionally lengthened local bond refuses. W375 local pass remains separate from native refusal. No new native scoring or proposal.
**Limit:** Private callable only; live native composition remains pending. No independent cumulative packing/contact/stacking acceptance cutoff or diffraction support.

<a id="e_live_local_chemistry_packing"></a>
### E_LIVE_LOCAL_CHEMISTRY_PACKING — Live local chemistry and actual-trial packing composition

[Evidence contract](topostitch-periodic.md#w386--compose-live-local-chemistry-and-trial-packing-before-review) at [W386](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One complete Phenix2.2.1-6174 observation,16 full gradients,101 cold checks. All W380 score/gradient/coordinate witnesses reproduce exactly; initial/trial local measurements replay completely in the same environment; actual accepted-trial packing binds and original state restores. Explicit REVIEW_REQUIRED, no automatic resume.
**Limit:** Unchanged fixed control only. No longer trajectory, new structural improvement, new numeric acceptance threshold, ordinary refinement or public runtime/API/schema/dependency change.

<a id="e_899_arm_decomposition"></a>
### E_899_ARM_DECOMPOSITION — Retrospective saved-coordinate arm decomposition

[Evidence contract](topostitch-periodic.md#w387--separate-arm-placement-from-internal-duplex-deformation) at [W387](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Original common crystal origin held fixed: 126-sugar mismatch 3.5604 to 3.4849 A after owner refinement. Independent proper arm fits leave 3.0185 A at the endpoint; about 25% of squared mismatch removable. Paired-only arm residuals 2.33–3.48 A. Counterfactual independent transforms stretch existing crossover bonds up to 3.55 A. Two analytic fit controls, source/identity assertions and durable owner delivery bindings pass; zero native runs or models exported.
**Limit:** Retrospective sugar-site diagnostic, not a physical error-energy partition, diffraction-supported motion or qualified deformation constructor. Central nick differs between the two refined structures. No new scientific adoption, public API/schema/dependency change or milestone closure. Original observer is not claimed portable.

<a id="e_retained_frame_bend"></a>
### E_RETAINED_FRAME_BEND — Private analytic frame transport qualification

[Evidence contract](topostitch-periodic.md#w388--qualify-retained-frame-turns-before-moving-a-complete-duplex) at [W388](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
57 checks: nine ordered pairs/eight steps retain36deg twist while eight3.75deg changes yield30deg normal turn,26.25deg adjacent-origin chord turn and7.0673A free-end origin displacement. Rigid marker geometry/hand, zero motion, covariance, source caps, uneven/reversed profiles and incomplete-coverage refusals checked. Existing8-pair public source replayed read-only.
**Limit:** Analytic frames/markers are not a complete molecule. No backbone bond/angle preservation, helix-axis inference, native recovery, diffraction support or public API. Existing1XVK source remains8 pairs, not a9-pair construction control.

<a id="e_nine_pair_bent_construction"></a>
### E_NINE_PAIR_BENT_CONSTRUCTION — Complete canonical duplex construction and one prescribed deformation

[Evidence contract](topostitch-periodic.md#w389--deform-one-complete-nine-pair-duplex-with-explicit-ends) at [W389](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
Qualified PreMR/Coot1.3.3 builds one complementary9-bp duplex with363 atoms and explicit5primeOH ends.22 readback checks pass; first38 atoms held, rigid pair distances and54 sugar signs retained. Added30deg frame profile moves free-end origin6.997A/max atom9.432A; measured endpoint pair-normal turn3.386 to27.289deg. Sixteen O3prime-P bonds span1.287–2.023A after deformation.
**Limit:** Strained, unaccepted construction only; no geometry recovery or diffraction. Added terminal rotation is not absolute endpoint bend. No public runtime/API/schema change, no original local-mask widening and no automatic adoption.

<a id="e_nine_pair_retained_bend_recovery"></a>
### E_NINE_PAIR_RETAINED_BEND_RECOVERY — Retained canonical nine-pair bend with fixed base cores

[Evidence contract](topostitch-periodic.md#w390--recover-the-backbone-without-straightening-the-base-pairs) at [W390](https://github.com/vecchioni-lab/NASolve/commit/ed3d24b0ffab9020e4e307fc422b82811bfac6e4).
One complete Phenix2.2.1-6174 geometry-only cycle:173 mobile/190 exactly held atoms; all16 links recover to1.602-1.608A, all54 sugar hands retained, endpoint normal turn27.289deg unchanged.32 observer and1165 cold assertions; three-model/six-action ChimeraX headless check passes.
**Limit:** Fixed bases establish retained shape, not recovery of free stacking. Held B9 C1prime-N1 inherited source outlier remains1.555A against native1.468A ideal. No diffraction, convergence, full clashscore, general bend acceptance or automatic adoption; final source cap only, not all intermediate proposals.

<a id="e_continuous_frame_turn_reader"></a>
### E_CONTINUOUS_FRAME_TURN_READER — Opt-in descriptive continuous pair-frame turn reader

[Evidence contract](topostitch-preview.md#distinguish-frame-turning-from-helical-twist-w391) at [W391](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
143 source/143 relocated installed helical checks;165+8 smoke;410 package files equal.33 saved-model checks per context reproduce source/strained/recovered measurements with exact complete report parity. Separates endpoint/summed normal turning from origin-chord turning and refuses broken/inconsistent paths.
**Limit:** Read-only additive opt-in API/CLI section; no new native run, axis inference, motion, force, density interpretation, mobile-base recovery or automatic acceptance. Full integration suite remains due.

<a id="e_mobile_base_retained_bend_comparison"></a>
### E_MOBILE_BASE_RETAINED_BEND_COMPARISON — Matched canonical mobile-base recovery with and without explicit pair/stack bundle

[Evidence contract](topostitch-periodic.md#w392--compare-mobile-interior-bases-with-and-without-the-restraint-bundle) at [W392](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Two complete matched Phenix2.2.1-6174 geometry-only observations,323mobile/40held. Both retain16links~1.603-1.609A and54 sugar hands. Ordinary versus pair/stack: end-normal27.85/28.42deg, summed52.90/31.49deg, maxstack20.16/8.18deg.133 cold checks; native preflight17/110 and completed observer24/117 checks; corrected hooks restored. Four-model/six-action viewer passes.
**Limit:** Endpoint-constrained canonical control, not free-end general construction or diffraction evidence. Bundle attribution only; extra terms/exclusions make raw totals incomparable. Held B9 C1prime-N1 remains1.555A. Bundle B8N2-A2O2 contact2.604A versus2.8A target (-0.98 native weighted deviations), and increased native nonbonded residual require review. No convergence or automatic adoption.

<a id="e_refined_register_sticky_readback"></a>
### E_REFINED_REGISTER_STICKY_READBACK — Conditional historical sticky-end readback on three matched refined 9ZYW placements

[Evidence contract](topostitch-periodic.md#w393--read-declared-sticky-contacts-on-three-refined-registers) at [W393](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
35 source/readback and310 cold checks. Aggregate distance RMS from historical2.90A reference: ranks1/2/3=4.508/8.395/3.613A. Rank3 has closer A-F contacts but two edges remain6.677-8.559A. No native calls or selection.
**Limit:** Conditional on historical two-base overhang declaration; compact drawing binds sequences but not overhang width/partners. Finite nonidentity P1 edge images; no global network, nick causality, density/angle/plane or B08 canonical-three-start qualification. Not blinded. Runtime unchanged.

<a id="e_inverse_endpoint_frame_fit"></a>
### E_INVERSE_ENDPOINT_FRAME_FIT — Infer a bounded bend from explicit distal sugar positions

[Evidence contract](topostitch-periodic.md#w394--infer-a-bend-from-explicit-sugar-endpoints) at [W394](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
26 private geometric checks: saved W389 sugar targets recover previous bend within0.00084A maximum coordinate difference; no-op exact, width/reach/budget/cap refusals retain no proposal, common-frame covariance passes. Distinct perpendicular-plane target produces a strained proposal; no native run.
**Limit:** Restricted two-component linear frame family, not arbitrary endpoint feasibility or target inference. Artificial endpoints on one canonical nine-pair duplex; private prototype only.

<a id="e_second_plane_bend_recovery"></a>
### E_SECOND_PLANE_BEND_RECOVERY — Recover the automatically placed bend in a second plane

[Evidence contract](topostitch-periodic.md#w395--recover-an-endpoint-fitted-bend-in-a-second-plane) at [W395](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
One complete second-plane Phenix2.2.1-6174 recovery:111 preflight/118 observer/110 cold checks.16links1.605-1.608A,54hands,40held sites,28.18deg end-normal and30.29deg summed turn. Four-model/six-action viewer passes. No repeated ordinary arm or new diffraction.
**Limit:** End positions held but distal normal free; geometry only, no physical junction or density support. Held B9 C1prime-N1 remains1.555A; pair contact A3N2-B7O2 is2.576A. Existing bundle flattens mobile base planes; no automatic acceptance or convergence.

<a id="e_physical_junction_authority"></a>
### E_PHYSICAL_JUNCTION_AUTHORITY — Distinguish physical junction authority from close template contacts

[Evidence contract](topostitch-periodic.md#w396--identify-the-physical-partners-before-fitting-the-ends) at [W396](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Read-only audit: 478 assertions bind 186 physical sites, 87 pairs, 179 directed edges and six crossings across three ranks and both retained C3 senses. Common-translation gap RMS floors remain 31.49–31.74 Å. Each selected orbit contains six unintended short partner contacts plus one across the declared central nick.
**Limit:** Canonical search repetition is not final chemical repetition. Experimental central-nick phase and modified chemistry remain unresolved. The 2 Å screen covers only three selected representatives; actual native proxies and all crystal contacts were not audited. No coordinate changes, reflections or native runs.

<a id="e_junction_preservation_boundary"></a>
### E_JUNCTION_PRESERVATION_BOUNDARY — Existing join preservation versus missing gap closure

[Evidence contract](topostitch-periodic.md#w397--preserving-a-join-is-not-closing-a-gap) at [W397](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Source-level owner review binds six files; four runtime files match the pinned W391 installation. Existing tests already cover partner/true-nick refusals and preservation of original, not ideal, join lengths. Repeating those panels would not qualify new closure.
**Limit:** No new geometry, native observation, regression run or scientific acceptance. Missing consumer is a physical-junction closing proposal with complete local context under original source limits; observed V21 reference remains separate and reference-guided.

<a id="e_bent_duplex_local_junction_recovery"></a>
### E_BENT_DUPLEX_LOCAL_JUNCTION_RECOVERY — Recover a deliberately opened known connection in the retained bent duplex

[Evidence contract](topostitch-periodic.md#w398--recover-a-known-connection-within-the-retained-bend) at [W398](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
One Phenix2.2.1-6174 geometry cycle, six mobile and357 held atoms. A8 O3prime–A9 P2.607→1.606A; both held sugar attachments recover. Seven local bonds/thirteen angles have max nominal deviations0.16/0.69.112 preflight,119 native,73 cold checks; all16 links and54 sugar hands retained. Three-model/six-action ChimeraX check passes.
**Limit:** Deliberately distorted known canonical intra-chain connection, no new partner or symmetry seam. Bases/ring cores held:28.18degree bend and stack retention imposed. One cycle; no convergence, diffraction, full clash or new all-field policy/exclusion audit. Final original20A cap checked, not each native internal step. Held B9 source outlier remains. Frozen scope retains stale inherited40-held prose; hash-bound scope-clarification records that explicit lists/declaration/native checks all use6mobile/357held. No native-input rewrite.

<a id="e_full_end_context_bend_recovery"></a>
### E_FULL_END_CONTEXT_BEND_RECOVERY — Reference-guided complete distal-pair constraint and interior recovery

[Evidence contract](topostitch-periodic.md#w399--recover-the-interior-between-complete-fixed-end-pairs) at [W399](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
120 construction/refusal checks;112 preflight,119 native,120 cold,13 boundary checks. One Phenix2.2.1-6174 cycle with76held/287mobile atoms recovers both actual distal joins1.661/1.569 to1.607/1.607A. All16 links1.605–1.611A,54sugar signs retained; summed turning37.92 to30.40degrees. Three-model/seven-action ChimeraX check passes.
**Limit:** Reference-guided W395 distal pair only, no target interior used. Net28.18degree turn imposed by held complete ends. OriginalW38920A final-pose cap retained, not an internal-iteration cap. Short A3N2–B7O2 contact2.580A and inherited heldB9 bond1.555A remain. No new partner, symmetry closure, diffraction, convergence or automatic acceptance; captured native fields are not a new all-field/exclusion audit.

<a id="e_drawing_crossover_context_intake"></a>
### E_DRAWING_CROSSOVER_CONTEXT_INTAKE — Source-bound read-only intake of the real seven-strand 3T17 crossover

[Evidence contract](topostitch-periodic.md#w400--bind-a-real-crossover-with-both-paired-contexts) at [W400](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
G10→G11 resolves in the actual P1 CIF through physical G and label Gxp. Its82-atom context contains G10/D9 and G11/B25, plus six outgoing physical and six stack obligations.36 intake/refusal checks,45 cold checks plus3792 unique-identity assertions,10 pair-policy checks. The existing1.633A crossover coexists with T:A contacts5.304/3.675A and G:C contacts2.283–2.450A against declared2.8A targets. No movement or native job.
**Limit:** Current canonical construction and supplied strand/nick declarations, not experimental nick-phase confirmation. Historical C3 body images are provenance and are not reapplied in written P1. Neighbour screen covers only the supplied complete molecule. Compiled pair targets are not a current native-force receipt. No movement scope/budget, endpoint target or coupled recovery admitted. Restraint-driven recovery may instead specify an explicit geometry objective; it need not invent Cartesian target coordinates.

<a id="e_paired_crossover_recovery_refusal"></a>
### E_PAIRED_CROSSOVER_RECOVERY_REFUSAL — Bounded native paired-context recovery refusal on the real crossover

[Evidence contract](topostitch-periodic.md#w401--refuse-a-lower-target-that-worsens-both-pairs) at [W401](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
One Phenix 2.2.1-6174 geometry cycle with 76 mobile / 3716 fixed atoms and six fixed exterior anchors retains the crossover (1.633→1.628 A), all 179 links and 558 sugar signs within a 2 A original cap (observed 0.979 A). All 851 compiled requests are present. Nevertheless all five intended pair contacts worsen: T:A N3–N1 5.304→5.728 A, shortest G:C 2.283→2.070 A; G10 O5prime–C5prime stretches 1.559→1.702 A. Native target 35239→32545 is dominated by nonbonded relief. Refused as pair recovery; original retained. 54 preparation, 52 preflight, 60 observation and 32 cold assertions; two-model/seven-action ChimeraX 1.12 headless check.
**Limit:** One bounded geometry cycle, no convergence claim, diffraction or replacement Cartesian target. Six exterior bond lengths are anchored, not independently recovered; adjoining angles and six stacks measured. Constructed canonical nick retained, experimental phase unresolved. Native target decrease and source-relative handedness do not establish good chemistry. No product/API/schema or ordinary refinement change; no automatic adoption.

<a id="e_paired_crossover_saved_force_diagnostic"></a>
### E_PAIRED_CROSSOVER_SAVED_FORCE_DIAGNOSTIC — Saved-gradient decomposition and independent local-direction control

[Evidence contract](topostitch-periodic.md#w402--distinguish-an-opposed-direction-from-a-motion-limit) at [W402](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Saved W401 coordinates/full gradients only. W335 bond/angle derivatives and existing CoordinateMask preserve the same 76 mobile / 3716 fixed scope. 89 independent mobile covalent-length differential constraints leave139 Cartesian tangent directions. Five pair distances can improve simultaneously. Minimum-norm correction raises predicted native target (+12.57/+2.45 initially/finally), with angle costs opposing distance improvement. A separately declared equal mixture with pair-neutral descent instead improves all five pair errors and predicts native descent (−2508/−31.69). 97 readback/analytic and38 independent checks; no fresh native forces or molecular candidate.
**Limit:** First-order bond preservation and tiny arithmetic probes only; angles, base rings, full finite chemistry and convergence remain unqualified. Captured harmonic bond/angle sums replay, but remaining native gradient cannot be identified as nonbonded alone. No new repair policy, cap/weight change, diffraction, model or adoption.

<a id="e_rigid_base_crossover_scope"></a>
### E_RIGID_BASE_CROSSOVER_SCOPE — Existing rigid-base machinery and finite boundary diagnostic

[Evidence contract](topostitch-periodic.md#w403--keep-bases-intact-and-check-finite-angle-intervals) at [W403](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Four separately rigid base+C1prime cores (42 atoms),34 flexible atoms and unchanged3716 held sites compose through existing W391 owners.126 parameters;45 independent covalent-length differential constraints leave81 directions. Both saved states permit all five pair errors to improve with linearized monomer/pair-angle and eight plane nonworsening. The extra target-nonincrease condition returns neutral, not demonstrated downhill. Four0.01/0.005A arithmetic probes preserve cores, six external links and558 sugar signs, but overshoot narrow near-ideal angle intervals. Largest additional errors0.25/0.39degrees correspond to only0.32/0.45 native nominal deviations.63 primary and66 independent checks; no native job or exported molecular candidate.
**Limit:** Strict no-worsening of every submitted angle is a conservative diagnostic, not an acceptable production freeze or scientific tolerance. Bond tangency does not preserve exact finite lengths. Need finite two-sided geometry handling and independently grounded healthy-angle allowances versus existing-outlier repair. Rigid cores preserve source defects. No native score, diffraction, changed weights/cap or adoption.

<a id="e_reference_guided_refinement_readiness"></a>
### E_REFERENCE_GUIDED_REFINEMENT_READINESS — Existing canonical reference readback and investigator-directed refinement staging

[Evidence contract](topostitch-periodic.md#w404--separate-a-refinable-proposal-from-recovered-geometry) at [W404](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Existing W391 standard-sugar/NA-Val owners cover299 unique local terms from371 overlapping junction observations on each of six saved/reconstructed poses. All three W403 near-ideal angle examples remain within the independent outer intervals. Initial14 exceptions; W401 returned15 with5 resolved and6 new; no additional exceptions in each corresponding W403 probe. Native ideals/uncertainties and population outer limits are kept distinct. Simon clarifies that consistent strained proposals should enter anchored existing NASolve/Phenix recovery rather than needing final geometry first.
**Limit:** Reference readback is not a calibrated Phenix-entry threshold, pair/stack-plane limit, native readiness receipt or refinement rescue guarantee. W401 remains an unsuccessful local pair-recovery result but is not blanket-disqualified as a refinement seed. No new native calls, models, public behavior or guard relaxation.

<a id="e_anchored_pair_refinement_handoff"></a>
### E_ANCHORED_PAIR_REFINEMENT_HANDOFF — Source-bound finite construction and anchored existing-native recovery

[Evidence contract](topostitch-periodic.md#w405--place-the-bases-and-hand-the-backbone-to-phenix) at [W405](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
One0.10A source-derived placement improves all five intended pair-distance errors. The same851 requests/248 parallelities and full captured native definitions pass actual interpretation. A34-atom sugar/phosphate recovery holds42 base+C1 core atoms and six exterior endpoints;179 physical links,558 source sugar signs and the original2A allowance remain. All five imposed pair gains survive exactly; crossover1.633→1.622A, max original displacement0.756A. Total target35294→33532, but G10 O5–C5 stretches1.560→1.782A and P–O5–C5 reaches146.1deg;14 outer exceptions include four resolved/four new. Technical handoff works; local chemical recovery remains incomplete.
**Limit:** One isolated geometry cycle, not diffraction, complete pair closure, convergence or an end-to-end AutoRefine feature. Held pairs are imposed construction. Native nonbonded reduction is not a clean-geometry certificate. A frozen inherited scope sentence incorrectly describes flexible bases; scope-clarification.json corrects it against the explicit34-atom selection and exact42-core holds without rewriting evidence. Native serialization is not physical-topology authority.

<a id="e_fixed_context_packing_readback"></a>
### E_FIXED_CONTEXT_PACKING_READBACK — Read-only native contact/context audit

[Evidence contract](topostitch-periodic.md#w406--identify-the-held-neighbour-opposing-local-recovery) at [W406](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
All35678 saved final native nonbonded distances, including2655 translated-image records, match direct coordinate reconstruction at printed precision.491 touch the34 native movers. The two shortest involve held C8 O5/OP2 against G10 O5/O4. Their original1.494/1.578A distances become1.855/1.875A after recovery. C8 is declared paired to held B26. The largest mobile native-vdw deficit is C8 P/G10 O4 at2.150A versus3.400A. Six-residue candidate context has two internal/eight exterior physical edges.
**Limit:** Final neighbour list only, not an exact initial nonbonded replay. Geometric overlap rankings are not native force/energy decomposition or exclusive causality. No new native calls/models or movement permission from proximity. Original source and W405 trial unchanged.

<a id="e_neighbour_backbone_accommodation"></a>
### E_NEIGHBOUR_BACKBONE_ACCOMMODATION — Matched existing-native receiving-mask comparison

[Evidence contract](topostitch-periodic.md#w407--share-accommodation-with-the-colliding-paired-context) at [W407](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Same W405 input, actual initial score/gradient/definitions and native budget;16 C8/B26 sugar/phosphate atoms added,50 total movers,63 base+C1 and10 boundary atoms held. All179 physical links,558 sugar signs,eight exterior joins,original2A allowance and held construction survive. Relative to the34-atom control G10 O5–C5 improves1.782→1.690A and P–O5–C5 146.1→141.7deg; C8 OP2/G10 O4 opens1.875→2.243A. C8 O5–C5 reaches1.716A, and common expanded-region outer exceptions21→26. Max original displacement0.594A; one200-iteration geometry cycle91.62s.
**Limit:** Partial redistribution of strain, not a clean repair, pair recovery, convergence or diffraction support. Base placement and phosphorus endpoints remain imposed. Current result does not justify automatic widening or adoption. No public runtime/API change.

<a id="e_c1_anchor_release_comparison"></a>
### E_C1_ANCHOR_RELEASE_COMPARISON — Matched C1-only versus complete-base anchor comparison

[Evidence contract](topostitch-periodic.md#w408--let-bases-turn-around-held-sugar-positions) at [W408](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Same proposed input, actual initial native evaluation/definitions, six-residue context, ten boundary anchors, original2A reference and200-iteration budget. Releasing57 base atoms leaves six C1 anchors,107 movers/3685 held. T:A contacts5.263→4.877A and3.629→3.108A; four of five construction gains remain versus original, one compressed contact ends2.280A versus2.283A original. G10 O5–C5 remains1.697A; common outer exceptions26. All179 physical links,558 source sugar signs, fixedC1/boundaries and cap survive; max original0.646A. Typed readback separates eight declared stacks from two inter-arm crossovers; stack angles0.74–12.19deg.
**Limit:** Partial pair response, not complete repair, data-supported adoption or proof that C1 anchors preserve complete base orientation. The tiny0.003A reversal of one contact is recorded without treating it as a major deterioration. Native jobs are parked. Current3T17 sources are private Phenix trials, not a genuine ordinary AutoRefine checkpoint parent; future transfer must reuse W338 unselected REVIEW-child ownership.

<a id="e_locked_assembly_motion_intake"></a>
### E_LOCKED_ASSEMBLY_MOTION_INTAKE — Read-only locked assembly and installed owner intake

[Evidence contract](topostitch-periodic.md#w409--bind-a-locked-duplex-assembly-to-existing-motion-owners) at [W409](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Frozen 5LNA model retains 3822 atoms, 186 sites, 179 physical links, 15 declared locks and six cross-arm links at 1.606–1.610 A. Three 62-site arms have 1275/1275/1272 atoms. Explicit archived-member hashes and current/installed owner bytes agree. GUI boundary corrected against delivered W319/W324; illustrated timeline distinguishes established scope from open integration.
**Limit:** No finite motion, native job, locked-cage deformation qualification, target fit or ordinary adoption. Need original mask/cap, native mixed chemistry and genuine refinement parent. Whole-arm rigid motion cannot supply internal curvature; join lengths alone cannot preserve adjoining geometry. Actual browser interaction remains unqualified.

<a id="e_ordinary_parent_and_protected_cut_intake"></a>
### E_ORDINARY_PARENT_AND_PROTECTED_CUT_INTAKE — Installed ordinary parent observation and source-owner audit

[Evidence contract](topostitch-periodic.md#w410--read-a-genuine-parent-and-separate-cut-protection-from-link-admission) at [W410](https://github.com/vecchioni-lab/NASolve/commit/6f910ed6083dd71ba7b2f19c372822e9c1aa85ec).
Actual canonical 5LNA refine-001 under manual-001/postmr reads through installed authenticated owners; exact context replay and wrong-model/context refusals, all five input/metadata files unchanged, current remains postmr. Existing protected-site and grouped native-link owners located; absent two-sided modification-clearance and protected-metal-helix policy explicitly queued.
**Limit:** Canonical 1265-atom parent is not the locked W409 model. No chemical/motion/native restart admission, cut view, model edit or diffraction check. Native source limits are defaults, not proof of long-gap recovery. UI interaction and policy implementation remain open.

<a id="e_protected_span_inspector"></a>
### E_PROTECTED_SPAN_INSPECTOR — Installed representative-view protected-span display

[Evidence contract](topostitch-periodic.md#w411--show-declared-protected-spans-without-certifying-a-cut) at [W411](https://github.com/vecchioni-lab/NASolve/commit/fb4dc9814a480748c98b50ad75232962e374db24).
Existing protected node flags and physical routes now produce visible spans, amber atom outlines and focus controls. Route gaps, unassigned sites, missing coordinates and comparison resets retained. Two before-change regression failures; source and relocated-installed viewer panels each133 passes, expanded controller2 passes, smoke165+8 subtests;410 installed files exact.
**Limit:** Display-only. No protected-interval planner, nearest-modification inference, physical cut clearance, schema change, model edit, selection or native run. JavaScript/DOM stand-in is not actual browser usability; P02/P05 remain partial.

<a id="e_campaign_near_neighbour_boundaries"></a>
### E_CAMPAIGN_NEAR_NEIGHBOUR_BOUNDARIES — Installed synthetic near-neighbour identity/topology audit

[Evidence contract](topostitch-periodic.md#w412--distinguish-similar-arms-from-the-same-physical-scheme) at [W412](https://github.com/vecchioni-lab/NASolve/commit/fb4dc9814a480748c98b50ad75232962e374db24).
Five cases retain 24 sites, three four-pair arms, 20 covalent edges and 12 pairs. Routing changes two edges; nick phase changes one. Protected eight-site surrogate keeps the edge graph but changes declared flags; coordinate rename preserves the logical graph. Exact replay and independent saved-file edge reconstruction pass; 28 files and four installed/current owners checked. Unknown coordination fields refused.
**Limit:** Identity-only synthetic single-atom residues, not a physical molecule or metal chemistry. Existing registration and graph reports are descriptive, not cross-design reuse authority. Campaign applicability and typed coordination-context comparison remain planned. No runtime/schema/native changes.

<a id="e_ordinary_return_reader_composition"></a>
### E_ORDINARY_RETURN_READER_COMPOSITION — Restored ordinary return with explicit versioned history reader

[Evidence contract](topostitch-periodic.md#w413--read-the-real-return-with-its-versioned-history-owner) at [W413](https://github.com/vecchioni-lab/NASolve/commit/fb4dc9814a480748c98b50ad75232962e374db24).
Willow v12 reader correctly refuses v14 history. Exact Birch reader composed through the installed observation interface reads manual-001, refine-005 and refine-007; exact contexts replay, wrong model/context/implicit current refuse. Original root access forbidden; 440 restored files and 394 reader files unchanged. Independent graph descent retains 1265 atom identities, two continuation images, five protected sites and four do-not-connect sites.
**Limit:** No installed Willow policy expansion or upstream compatibility qualification. Read-only history and geometric correspondence do not admit chemistry, force replay, native restart or recut. Canonical model; future-lock protection flags are not locked chemistry. Physical centre nick phase remains unresolved.

<a id="e_single_placement_alternate_cut"></a>
### E_SINGLE_PLACEMENT_ALTERNATE_CUT — Installed alternate representative inspection of one measured placement

[Evidence contract](topostitch-periodic.md#w414--inspect-two-cuts-of-one-measured-placement) at [W414](https://github.com/vecchioni-lab/NASolve/commit/fb4dc9814a480748c98b50ad75232962e374db24).
Same mounted 1265-atom source at slot16 and slot9. Fourteen residues/seven pairs (287 atoms) receive one declared C3 image; all11385 full R3 orbit points match modulo lattice and all60 actual O3/P edge lengths are unchanged. Existing inspector compares both immutable packets; an independently searched model refuses as wrong source. All162 source files preserved.
**Limit:** Geometric ASU inspection only; canonical model with protected future modification sites. Centre nick phase unresolved: source G34→G35 represents G51→G1 in one image. No chemical-nick qualification, model serialization, new placement, native run, checkpoint selection or browser usability claim.

<a id="e_joint_versioned_reader_conflict"></a>
### E_JOINT_VERSIONED_READER_CONFLICT — Isolated joint source reader conflict review

[Evidence contract](topostitch-periodic.md#w415--retain-both-worker-snapshots-in-the-joint-reader) at [W415](https://github.com/vecchioni-lab/NASolve/commit/585bff060190ab2e8ae6c6d70f3fae0cf43a7246).
Retaining both adjacent frozen-source blocks with separate updates preserves all12 admitted Birch worker policies, shared10 Willow policies and both legacy expected-source tables exactly. Dropping either safeguard refuses the affected V14/V12 policy. Existing regression extended only for V13/V14;20 focused tests pass. Direct joint source read exactly reproduces W413 refine-007 context;440 files unchanged.
**Limit:** Temporary source-only union, not installed integration or native qualification. Three documentation conflicts remain. Both branches retain their original runtime sources; full joint integration/release qualification still required.

<a id="e_joint_installed_preparation_inspection"></a>
### E_JOINT_INSTALLED_PREPARATION_INSPECTION — Prospective combined installed package qualification

[Evidence contract](topostitch-periodic.md#w416--install-birch-preparation-and-willow-inspection-together) at [W416](https://github.com/vecchioni-lab/NASolve/commit/585bff060190ab2e8ae6c6d70f3fae0cf43a7246).
W415 resolution builds and installs431 source-identical package files. Four installed help commands and five PreMR packet preparation/relocation/refusal tests pass. Relocated W414 packets reopen with original source/packet paths blocked; both core scenes and10 input files unchanged. Requested backbone-intent overlays and complete comparison hashes independently validate.
**Limit:** Scratch union, not a shared merge/release or full joint regression. Documentation sides preserved, editorial consolidation pending. No browser interaction, native execution, chemical nick approval or checkpoint selection.

<a id="e_declared_end_seam_inspector"></a>
### E_DECLARED_END_SEAM_INSPECTOR — Installed declared-end versus display-seam inspection

[Evidence contract](topostitch-periodic.md#w417--distinguish-supplied-strand-ends-from-display-seams) at [W417](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Two before-change failures;63 source and63 relocated-installed checks pass, smoke165+8subtests. Installed410 files match; real W414 scenes and10 input files unchanged. Four chemical endpoints and four representation boundaries remain distinct; missing/unknown inputs visible. Prior combined15487 full tests and W414 browser evidence verified from original archives without rerun. Focused new Chrome158 check passes endpoint focus, cut reset, seam labels and mobile width390 with no page errors or changed input. Read-only follow-through atBirch ebb82f82 identifies the existing mixed-template-adjacency owner and its1.60A false-nick regression; no new detector/replay needed.
**Limit:** UI explanation only; no new endpoint authority, physical-copy nick assignment, terminal chemistry, graph/schema/model change or refinement. Human interpretation remains open; combined full regression predates this asset change.

<a id="e_3gbi_7r96_reference_bend"></a>
### E_3GBI_7R96_REFERENCE_BEND — Mapped public-model reference-guided bend and exact-fit refusal

[Evidence contract](topostitch-periodic.md#w418--bend-a-mapped-3gbi-duplex-toward-7r96) at [W418](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Unique ordered ASU correspondence: 40/42 bases match, GA→AG overhang and D numbering +100 explicit. The existing frame family gives an unaccepted 31.62° finite diagnostic with 855 atoms and 126 sugar signs retained; maximum motion 19.14 Å under the 20 Å cap. Same 38 sugar RMSD in the fixed frame: 7.48→1.64 Å; independently checked best rigid fit: 2.06 Å. The 38 written links span 1.355–1.833 Å. Two fixed reference-image gaps improve 8.52/10.49→1.39/1.96 Å in one finite C3 orbit. 105 correspondence, 14 endpoint, 11 finite-pose and 64 cold checks pass. ChimeraX 1.12 loads three models and executes six controls; offline Chrome 158 SVG/mobile checks pass.
**Limit:** Reference-guided construction only. The exact 0.002 Å endpoint request remains ENDPOINT_REQUEST_UNMET at 1.61/1.77 Å, without tolerance relaxation. Source sequence and physical-nick ambiguity retained; no native recovery, diffraction, ordinary-parent adoption or full periodic chemistry claim. The target itself has 3.22/3.27 Å named image gaps. The isolated-duplex recovery scope does not cover these partner switches.

<a id="e_7r96_matched_work_signal"></a>
### E_7R96_MATCHED_WORK_SIGNAL — Reference-guided fixed-pose working-amplitude comparison

[Evidence contract](topostitch-periodic.md#w419--compare-the-bent-seed-with-rigid-controls-on-working-amplitudes) at [W419](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Same 855 atoms, original B/occupancy and 1,412 primary-mask working observations. Band-normalised CC: proximal rigid 0.272, bent 0.508, global rigid 0.486; four-scale amplitude residual: 0.558, 0.411, 0.423. All 87 original test indices excluded. Phenix 2.2.1-6174 Python/CCTBX completed direct factors with 51 scoped checks; 47 independent Gemmi checks reproduce factors and scores within 3.2e-8 of the largest amplitude. Offline Chrome report/SVG/mobile checks pass.
**Limit:** Reference coordinates informed all placements; no blind solution, map-driven proposal, native refinement, Rfree score, statistical significance or automatic adoption. Highest-resolution band does not improve. Original exact-fit refusal, source sequence and terminal-partner/nick ambiguity remain. No runtime change; periodic context recovery and ordinary parent are still required.

<a id="e_periodic_bend_context"></a>
### E_PERIODIC_BEND_CONTEXT — Saved periodic neighbour and nick-phase audit

[Evidence contract](topostitch-periodic.md#w420--bind-periodic-neighbours-without-inventing-a-central-nick) at [W420](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Source four covalent rows reduce to two relative-image identities. Full target C3 orbit preserves 2565 atoms; all-closed central ring versus three one-nick alternatives and all-open remain explicit. Outer bent gap 1.96 A, four paired residues and six exterior boundaries qualified independently of central phase. Independent matrices/graph and offline Chrome/ChimeraX checks pass.
**Limit:** Reference-guided target images and conditional topology only. No native recovery, new density calculation or routing authority. Central nick, strained phosphate angles and original exact-fit refusal remain. Source operation numbering and target setting are separate.

<a id="e_outer_native_input"></a>
### E_OUTER_NATIVE_INPUT — Conditional periodic outer-junction chemistry

[Evidence contract](topostitch-periodic.md#w421--qualify-one-outer-connection-without-closing-the-centre) at [W421](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Full fixed-coordinate native inventory: four independent matching DT-to-DG links agree on all eight terms; no central or outer bond auto-created. Explicit target frame added without changing855 atom records; cell-free refusal preserved.
**Limit:** Reference-guided diagnostic outer connection. No central nick/chemistry decision, density target, diffraction improvement, convergence or scientific adoption. Local strain remains; native runtime unchanged.

<a id="e_outer_six_atom_recovery"></a>
### E_OUTER_SIX_ATOM_RECOVERY — Conditional periodic outer-junction chemistry

[Evidence contract](topostitch-periodic.md#w422--recover-an-outer-image-connection-with-six-atoms-movable) at [W422](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
One full-native geometry trial, six mobile/849 held, outer gap1.962 to1.667A and improved phosphate angles; C209 O5-C5 stretched to1.710A. All38 internal links and126 sugar signs preserved; 50iteration stop,282 evaluations, exact state/hooks restored.
**Limit:** Reference-guided diagnostic outer connection. No central nick/chemistry decision, density target, diffraction improvement, convergence or scientific adoption. Local strain remains; native runtime unchanged.

<a id="e_outer_sugar_release"></a>
### E_OUTER_SUGAR_RELEASE — Conditional periodic outer-junction chemistry

[Evidence contract](topostitch-periodic.md#w423--allow-the-two-endpoint-sugars-to-relax-while-bases-stay-fixed) at [W423](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Matched same-start native trial,22mobile/833held, all bases fixed. Outer1.638A; two exterior joins1.652/1.609A, all126 sugar signs. Remaining donor136.6degree sugar angle and1.550A glycosidic attachment. 50iteration stop,852evaluations, exact restoration; checked three-state viewer.
**Limit:** Reference-guided diagnostic outer connection. No central nick/chemistry decision, density target, diffraction improvement, convergence or scientific adoption. Local strain remains; native runtime unchanged.

<a id="e_outer_saved_force_readback"></a>
### E_OUTER_SAVED_FORCE_READBACK — Periodic outer-junction convergence diagnostic

[Evidence contract](topostitch-periodic.md#w424--distinguish-unfinished-recovery-from-an-anchor-limitation) at [W424](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Available same-mask target/angle descent, including rank27 bond tangent with39 free directions. Last accepted steps and nonzero gradient show a finite-iteration endpoint; no native calls. Held-base reactions were not saved.
**Limit:** Local geometry only, not density or diffraction. Both donor angles matter; strain redistributes. No anchor-sufficiency, convergence, actual target routing, central nick or adoption claim. No runtime change.

<a id="e_outer_same_mask_restart"></a>
### E_OUTER_SAME_MASK_RESTART — Periodic outer-junction convergence diagnostic

[Evidence contract](topostitch-periodic.md#w425--test-another-bounded-stage-without-freeing-another-atom) at [W425](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Fresh start coordinates,target and66 gradient components exactly reproduce W423. Another50iterations improve donor angle136.6 to121.6degrees and attachments1.593 to1.572A /1.550 to1.516A; neighbouring donor angle worsens114.8 to129.6degrees. All833held/126sugar signs preserved; original caps unchanged. Still iteration-limited, no healthy convergence claim.
**Limit:** Local geometry only, not density or diffraction. Both donor angles matter; strain redistributes. No anchor-sufficiency, convergence, actual target routing, central nick or adoption claim. No runtime change.

<a id="e_outer_bounded_recovery_stop"></a>
### E_OUTER_BOUNDED_RECOVERY_STOP — Bounded atomic recovery refusal with retained endpoint

[Evidence contract](topostitch-periodic.md#w426--let-a-declared-recovery-budget-reach-its-actual-stopping-boundary) at [W426](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Predeclared 500-iteration run stops after 61 accepted steps when C209 OP2 proposes 2.033 Å against original 2 Å cap. Last accepted motion 1.915 Å; donor angles 109.8/127.2 degrees, outer bond 1.639 Å. Failed trial preserved; full and rounded retained-state derivatives pass. No candidate export.
**Limit:** Guard-limited, not convergence or constrained optimum. Attachments remain strained; no wider cap, anchor release, density/diffraction or adoption. W425 remains unchanged.

<a id="e_outer_feasible_direction_boundary"></a>
### E_OUTER_FEASIBLE_DIRECTION_BOUNDARY — Saved-gradient feasibility and atomic-adapter boundary

[Evidence contract](topostitch-periodic.md#w427--distinguish-a-feasible-alternative-from-a-replay-of-the-refused-step) at [W427](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Exact failed L-BFGS direction is unavailable: receipt retains hash and first violation only. A separately declared negative-gradient 0.01 Å probe passes both original caps and all hands, reducing maximum motion 1.91548→1.91486 Å; local geometry trades off. Existing mixed-motion helper refuses pure Cartesian scope as designed.
**Limit:** Zero native calls; predicted decrease is not measured. No shortened replay, scored improvement, chemistry acceptance or extra movement authority. Atomic-compatible feasible-step/native adapter remains unqualified.

<a id="e_outer_explicit_native_step"></a>
### E_OUTER_EXPLICIT_NATIVE_STEP — Explicit Cartesian native receiving refusal

[Evidence contract](topostitch-periodic.md#w428--measure-one-explicit-atomic-step-before-accepting-it) at [W428](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
One feasible 0.01 Å negative-gradient step predicts −9.0567 but measures +2.1486 native target units. Fresh starting parity/derivatives and exact candidate score/gradient replay pass. Private atomic receiving helper refuses sufficient decrease and retains prior state; no candidate export.
**Limit:** One finite step only; no smaller-step test, backtracking or optimizer. Candidate full/rounded derivative audits not run after decrease refusal. No public adapter, additional allowance, diffraction or chemical adoption.

<a id="e_outer_backtracked_native_step"></a>
### E_OUTER_BACKTRACKED_NATIVE_STEP — Bounded native half-step comparison

[Evidence contract](topostitch-periodic.md#w429--the-first-shorter-step-restores-actual-native-decrease) at [W429](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
First declared 0.005 Å step decreases native target by 1.7237 versus predicted 4.5284 decrease; stops before other sizes. Linearization remainder is 0.250294 of W428 at twice the step, consistent with local curvature. All three derivative audits and full/written finite chemistry pass; original caps and prior refusals retained.
**Limit:** One locally accepted step, not sustained recovery, healthy geometry, convergence or public optimizer qualification. Written review PDB remains unselected; no diffraction, density, central nick or adoption.

<a id="e_outer_bounded_atomic_recovery"></a>
### E_OUTER_BOUNDED_ATOMIC_RECOVERY — Bounded atomic recovery consumer

[Evidence contract](topostitch-periodic.md#w430--retain-successive-accepted-atomic-recovery-states) at [W430](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Eight private retention/refusal controls pass. Three fresh-gradient native advances lower target by 3.05 under original limits; full/written derivative checks and per-state finite chemistry pass. Stops by declared three-step budget, net maximum move 0.00570 A.
**Limit:** Private consumer, not installed API or convergence. Donor sugar/attachment strain remains; no density, diffraction, central-nick or ordinary adoption. Native failure retention is covered by separate controls, not the successful trajectory.

<a id="e_native_atomic_request_boundary"></a>
### E_NATIVE_ATOMIC_REQUEST_BOUNDARY — Saved-force native request audit

[Evidence contract](topostitch-periodic.md#w431--observe-the-native-request-without-changing-its-history) at [W431](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Two independent fresh scitbx instances request identical full parameters from the saved W430 state. Maximum atom request 0.53477 A fits original caps; exact-request guard refuses an externally shortened point. No geometry evaluation or accepted move.
**Limit:** Fresh negative-gradient initialization, not curvature history or a scored candidate. Does not reconstruct W426 direction or authorize overwriting native line-search state.

<a id="e_atomic_incomplete_score_retention"></a>
### E_ATOMIC_INCOMPLETE_SCORE_RETENTION — Private consumer malformed-response regression

[Evidence contract](topostitch-periodic.md#w432--retain-the-accepted-state-after-an-incomplete-score-response) at [W432](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Old helper loses returned-state result on missing/noniterable fields. Versioned guard passes ten tests including fourteen malformed-response subcases. Old/new consumer results exactly reproduce W430 twelve recorded calls without native rerun.
**Limit:** Private experimental consumer only. No new force/chemistry measurement, public API, native history adapter or ordinary adoption.

<a id="e_native_failed_request_capture"></a>
### E_NATIVE_FAILED_REQUEST_CAPTURE — Capture an actual failed native request for a separate receiver

[Evidence contract](topostitch-periodic.md#w433--capture-a-real-rejected-request-before-separate-shorter-step-recovery) at [W433](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Actual native analytic caller accepts x=1, refuses x=2.5 beyond original1.5 cap. Full request binds receipt hashes; separate quarter-step receiver accepts x=1.375 after native return. Nine checks, no molecular score.
**Limit:** Analytic caller control only; no native history continuation, reconstructed W426 direction or molecular fallback.

<a id="e_outer_native_recovery_observer"></a>
### E_OUTER_NATIVE_RECOVERY_OBSERVER — Observe five further advances under the existing native owner

[Evidence contract](topostitch-periodic.md#w434--let-the-existing-native-line-search-own-five-further-advances) at [W434](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Five native accepted advances lower target7.6569 with original caps, identities and all derivative audits intact. Nine score returns retain unaccepted intermediates; endpoint has net0.03486 A movement.
**Limit:** Iteration-limited with residual donor-angle/sugar strain. No hard refusal occurred; no molecular fallback, density, diffraction, central-nick or ordinary adoption.

<a id="e_outer_chemical_tangent"></a>
### E_OUTER_CHEMICAL_TANGENT — Find a finite chemically directed local route

[Evidence contract](topostitch-periodic.md#w435--test-a-chemically-directed-route-at-the-actual-endpoint) at [W435](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Existing derivative owner gives a28-rank bond/other-angle diagnostic tangent and38 directions. Independently checked finite probes improve strained donor angle under original caps; unscored.
**Limit:** First-order preservation includes already strained lengths, not production restraints or native decrease.

<a id="e_outer_directed_step_refusal"></a>
### E_OUTER_DIRECTED_STEP_REFUSAL — Retain the larger chemical step refusal

[Evidence contract](topostitch-periodic.md#w436--preserve-the-larger-directed-points-measured-refusal) at [W436](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Collective0.05 A point improves donor angle2.35 degrees but actual native target rises4.3776 against predicted decrease3.3848; sufficient-decrease refusal preserved.
**Limit:** No accepted/exported candidate or final/written audit; not proof of unusable construction for later anchored refinement.

<a id="e_outer_directed_step_accepted"></a>
### E_OUTER_DIRECTED_STEP_ACCEPTED — Score a smaller angle-improving native step

[Evidence contract](topostitch-periodic.md#w437--a-smaller-directed-point-improves-the-angle-and-actual-native-target) at [W437](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Collective0.02 A point improves donor angle127.41 to126.47 degrees with actual target−0.10005, written−0.21776. All derivative, identity, hand and original-cap checks pass.
**Limit:** One local step with residual strain; no production preservation of current lengths, convergence, density, central-nick or ordinary adoption.

<a id="e_outer_native_chemical_target"></a>
### E_OUTER_NATIVE_CHEMICAL_TARGET — Qualify captured chemical targets for one finite native step

[Evidence contract](topostitch-periodic.md#w438--use-captured-chemical-targets-without-freezing-strained-lengths) at [W438](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
75 native bond/angle targets give one finite simultaneous donor/attachment improvement. Predicted full-target change -0.14944; observed -0.14924, written -0.08416. All derivative audits and120 independent checks pass; old W437 evidence unchanged.
**Limit:** Chemical improvements are tiny: no material recovery, convergence, density, central-nick or ordinary adoption. Harmonic subset excludes other native terms; original movement limits remain.

<a id="e_work_bend_profile"></a>
### E_WORK_BEND_PROFILE — Compare fixed-end local bend profiles on working amplitudes

[Evidence contract](topostitch-periodic.md#w439w440--compare-bend-location-and-recover-the-backbone) at [W439](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Seven fixed-flank profiles reuse existing motion owners; late-positive ranks best on 1412 working amplitudes. 60 independent geometry and112 factor checks; 87 original test indices withheld.
**Limit:** Reference-guided ancestry; working reflections used for ranking and comparison. Bases held during recovery; iteration-budget stop, residual strain, unresolved central nick. No density map, significance, diffraction refinement or ordinary adoption.

<a id="e_matched_profile_recovery"></a>
### E_MATCHED_PROFILE_RECOVERY — Recover two bend profiles with the same held bases

[Evidence contract](topostitch-periodic.md#w439w440--compare-bend-location-and-recover-the-backbone) at [W440](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Matched 100-iteration recoveries retain755 held atoms/126 sugar hands. Twelve local O3-P joins finish1.592-1.621 A (zero) and1.594-1.618 A (late). Working CC0.5144/0.5189 versus0.4865 global rigid. 756 chemical checks,47 independent factor checks and native derivative audits pass.
**Limit:** Reference-guided ancestry; working reflections used for ranking and comparison. Bases held during recovery; iteration-budget stop, residual strain, unresolved central nick. No density map, significance, diffraction refinement or ordinary adoption.

<a id="e_mobile_profile_context"></a>
### E_MOBILE_PROFILE_CONTEXT — Qualify composed pair/stack and periodic phosphate context

[Evidence contract](topostitch-periodic.md#w441w442--let-the-interior-bases-and-backbone-recover-together) at [W441](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Both exact native inputs match67declared terms,19planes and original image terms. All615variable derivatives pass;36independent checks. No minimization. A repeated-src path error stops before native interpretation and is retained.
**Limit:** Reference-guided, bounded geometry-only experiment. Native bundle includes its explicit H-bond exclusions. Central nick unresolved, held-flank geometry imposed. Remaining pair/stack/sugar strain; work-ranking data reused for comparison. No diffraction refinement, density support, convergence or adoption.

<a id="e_mobile_profile_recovery"></a>
### E_MOBILE_PROFILE_RECOVERY — Release interior bases in matched bend-profile recovery

[Evidence contract](topostitch-periodic.md#w441w442--let-the-interior-bases-and-backbone-recover-together) at [W442](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Two100iteration recoveries preserve650held/126hands/855identities and originalcaps. Summed pair-normal turning100.6/99.5→60.3/60.7deg with57.7deg imposed endpoint relation.12joins1.595–1.613/1.596–1.616A. WorkCC.50995/.51294, lower than fixed-base returns; residuals essentially tied.1357chemical and47independent factor checks.
**Limit:** Reference-guided, bounded geometry-only experiment. Native bundle includes its explicit H-bond exclusions. Central nick unresolved, held-flank geometry imposed. Remaining pair/stack/sugar strain; work-ranking data reused for comparison. No diffraction refinement, density support, convergence or adoption.

<a id="e_data_recovery_receiver_boundary"></a>
### E_DATA_RECOVERY_RECEIVER_BOUNDARY — Audit the existing data-coupled receiving boundary

[Evidence contract](topostitch-periodic.md#w443--identify-the-data-coupled-receiver-before-expanding-motion) at [W443](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Ten exact Git source files and150 prior evidence files verified. Existing trial driver supports the variables; registered phosphate and counted-native scopes do not establish this205/650window contract. W340 maps include Free coefficients. No native run or model change.
**Limit:** Source audit of Willow188051b3, not proof of absence on other branches. Rowan owns shared receiver compatibility. No new public API, F-model gradient, work-map generation or ordinary adoption.

<a id="e_work_target_cartesian"></a>
### E_WORK_TARGET_CARTESIAN — Qualify the native work-only Cartesian gradient

[Evidence contract](topostitch-periodic.md#w444w445--let-working-diffraction-test-a-local-bend-direction) at [W444](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Two source-bound855-atom contexts pass all615selected derivatives at two step sizes;4928target calls total,51independent readback checks, exact full-gradient replay and nearby stale-score refusal. Initial identity-lifetime refusal retained before scoring.
**Limit:** Reference-guided experimental context; exact original1412work/87excluded test membership. Native single-scale LS is not shell CC, ordinary ML refinement or a density map. No automatic admission, public API change or chemical acceptance.

<a id="e_work_geometry_profile"></a>
### E_WORK_GEOMETRY_PROFILE — Test a jointly descending bend-profile direction

[Evidence contract](topostitch-periodic.md#w444w445--let-working-diffraction-test-a-local-bend-direction) at [W445](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Fresh native work/geometry mode derivatives pass. Only late-positive descends in both at zero. A0.25deg/0.041A move gains work but strains geometry;0.03125deg/0.005A joint gains are lost on PDB rounding. Both written candidates remain refused;62independent geometry checks.
**Limit:** Reference-guided experimental context; exact original1412work/87excluded test membership. Native single-scale LS is not shell CC, ordinary ML refinement or a density map. No automatic admission, public API change or chemical acceptance.

<a id="e_matched_work_recovery"></a>
### E_MATCHED_WORK_RECOVERY — Matched work-coupled flexible bend recovery

[Evidence contract](topostitch-periodic.md#w446--let-working-diffraction-guide-flexible-recovery) at [W446](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
The work-coupled state retains better working agreement than the geometry-only state. Written native work LS: seed 0.19225877, geometry-only 0.19253195, work-coupled 0.18636047. Same 205 mobile/650 held atoms, original bounds and chemical bundle. 60 independent readback checks; retained stopping and chemistry.
**Limit:** One diagnostic weight and bounded native LS recovery, not ordinary AutoRefine, calibrated map guidance, convergence, independent validation or automatic adoption. The reference-guided seed and central nick ambiguity remain.

<a id="e_work_recovered_profile_comparison"></a>
### E_WORK_RECOVERED_PROFILE_COMPARISON — One new matched other-profile recovery; frozen W446 reused

[Evidence contract](topostitch-periodic.md#w447--compare-starting-profiles-after-identical-work-coupled-recovery) at [W447](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Observed final metric order: native least squares: control, then late profile; shell-normalised CC: late profile, then control; four-scale residual: control, then late profile. Same coefficient, work observations, chemistry, mask, original caps and numerical limits. Distinct source-bound policy identities are retained; no W446 rerun.
**Limit:** Shared-work search comparison, reference-guided construction and fixed flanks. No weight default, density-map calibration, convergence or ordinary adoption.

<a id="e_work_only_fixed_map"></a>
### E_WORK_ONLY_FIXED_MAP — Three fixed-coordinate native unweighted work-only maps; independent Fourier readback

[Evidence contract](topostitch-periodic.md#w448--inspect-all-phosphates-in-one-work-only-map) at [W448](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
All1412work indices and no87original test indices. Native signed coefficients and scale agree independently; Gemmi reproduces all site samples within0.000001sigma. Common-map centers become less negative at9/10control and8/10late mobile phosphates; four held sites unchanged. No coordinate refinement.
**Limit:** Model-phased unweighted Fo-Fc under fixed scattering/no solvent, not mFo-DFc or independent validation. Broad negative phosphate residual is not a calibrated detector. Ordinary lineage, map conditioning, local force and central nick remain open.

<a id="e_fixed_pose_scale_control"></a>
### E_FIXED_POSE_SCALE_CONTROL — One fixed-pose anisotropic scale treatment; captured state independently replayed

[Evidence contract](topostitch-periodic.md#w449--condition-the-map-before-interpreting-red-phosphates) at [W449](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Overall P63 scale alone changes11/14phosphate residual signs and12site ranks. Native work LS0.19225877to0.07434724; no coordinate/atomic-ADP/occupancy/phase/data changes. Tensor and full arrays retained, common/own sigma distinguished, all states restored.
**Limit:** A scale-fit gain does not establish bend recovery or identify the physical cause of mismatch. Native two-parameter overall tensor is not a production default; no calibrated detector, ordinary parent or automatic adoption.

<a id="e_shared_scale_pose_comparison"></a>
### E_SHARED_SCALE_POSE_COMPARISON — Saved-factor comparison under one frozen source tensor and scalar

[Evidence contract](topostitch-periodic.md#w450--compare-the-saved-bends-under-one-shared-scale) at [W450](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Both recoveries retain improvement: control 0.074724 to 0.071231; late 0.074347 to 0.071244. The shared-scale global rigid score is 0.103331. Return gap 0.00001276 does not establish a preferred profile. 59 binding/arithmetic checks; no native calls or test reflections scored.
**Limit:** Reference-guided construction and shared working data underpin selection, recovery and comparison. Scale was fitted on the late source. Prior chemical costs remain. No automatic profile adoption or ordinary refinement claim.

<a id="e_installed_profile_replay"></a>
### E_INSTALLED_PROFILE_REPLAY — Installed and relocated explicit paired-window candidate handoff

[Evidence contract](topostitch-periodic.md#w451--replay-explicit-window-proposals-from-an-installed-package) at [W451](https://github.com/vecchioni-lab/NASolve/commit/267a246d8a96b6157aabf76fae1775f5dfc1e060).
Exact seven-candidate/receipt replay after initial kit and build source removal; seven new proposals from retained recovery, 205 movable/650 held, all inherited caps. 89 replay/binding checks, four refusal controls, 118 focused tests. Installed offline viewer works. No new native job or reflection use.
**Limit:** Local example kit over existing public owners, not a new public batch schema or automatic bend selector. Reference-guided ancestry, unknown physical nick and ordinary receiving/lineage remain open. Installation dependencies are recorded, not vendored for offline install.

<a id="e_interior_window_enumeration"></a>
### E_INTERIOR_WINDOW_ENUMERATION — Opt-in logical interval enumeration with installed real-source admission

[Evidence contract](topostitch-periodic.md#w452--enumerate-eligible-interiors-before-choosing-a-bend) at [W452](https://github.com/vecchioni-lab/NASolve/commit/1772cb1b4670682a3d82018013c231aae7d579c8).
Three overlapping five-pair windows pass installed schema3 scope/preview, each123 mobile/732 held; original caps retained. Real crossed/protected interval excluded.50 source/caller checks;152 affected tests. Older-environment chemistry failures reproduced before patch and six pass with only NARestraints1.2.0 overlaid.
**Limit:** Explicit width and profile; no density ranking, pairing inference, simultaneous-window adoption or native refinement. Broader chemistry profile remains a recorded1866-pass/six-failure1.1.3 run, not a full1.2.0 or integration pass.

<a id="e_located_window_work_intake"></a>
### E_LOCATED_WINDOW_WORK_INTAKE — Installed generation followed by private fixed-coordinate work comparison

[Evidence contract](topostitch-periodic.md#w453--receive-all-located-windows-on-one-frozen-work-scale) at [W453](https://github.com/vecchioni-lab/NASolve/commit/d61feb4e378f1bc28902e384b584bdfedd7c2ad1).
All three W452 alternatives and unchanged parent received without selection. Frozen full-scale work LS: parent0.07124, windows0.07137/0.07165/0.07152;85 source/arithmetic checks,1412 work,87 test withheld. Independent factors reproduce saved native parent within the measured propagated discrepancy.
**Limit:** Raw unrefined proposals; no rejection, preferred bend, matched recovery, independent validation or ordinary adoption. Frozen scale objective is distinct from earlier optimal-scalar work target.

<a id="e_straight31_pilot"></a>
### E_STRAIGHT31_PILOT — Installed PreMR and private source-bound bend/recovery pilot

[Evidence contract](topostitch-periodic.md#w454w457--ideal31-to-3t18-search-bending-and-a-placement-refusal) at [W457](https://github.com/vecchioni-lab/NASolve/commit/6be1f0788d17deb67a55f971044ba06c779d7797).
TwoMR searches,40profiles per fullrank1/2,1909work/all143flag0withheld. Matched rank2recovery: bent workLS0.20323 versus straight0.28390;30.025deg endpointpairnormalturn,60links1.603–1.607A,all1265atoms/186sugarhands retained. Depositedreference opened only afterforwardfreeze refusescorrectplacement:rank2labelled31C1RMS47.26→49.14A;closestwrittenrank4=9.12A.
**Limit:** Synthetic complement is not physical target routing. Fixedbases, isolatedgeometry, reusedworkranking, noRfree, noordinaryparent/adoption. Reference-informed futurehistory must remain explicit. No publicruntime change.

<a id="e_straight31_frame_audit"></a>
### E_STRAIGHT31_FRAME_AUDIT — Retrospective saved-coordinate audit; no native run

[Evidence contract](topostitch-periodic.md#w458--crystal-images-strand-roles-and-search-model-alternatives) at [W458](https://github.com/vecchioni-lab/NASolve/commit/2d2b2035daed4554b3968a8e4e1b0958fce87689).
Exact C3 reference images preserve the rank-2 A-only 47.264 A residual. Complementary-strand role hypothesis gives 12.013 A; rank 3 gives 9.069 A. Arbitrary proper shape fit is 5.217 A. Preserve original measurements; the A-only diagnosis is narrower than whole-body placement.
**Limit:** Retrospective role changes are not chemical relabelling authority. Shape fit changes crystal pose. Straight seed still has no demonstrated connected solution; no new search/recovery or milestone closure.

<a id="e_birch_3t18_matched_search"></a>
### E_BIRCH_3T18_MATCHED_SEARCH — Installed matched MR searches and source-bound geometric readback

[Evidence contract](topostitch-periodic.md#w459w461--coherent-search-cuts-partial-fragments-and-a-translation-limit) at [W461](https://github.com/vecchioni-lab/NASolve/commit/e3e2e76baf4e5da38dafb96e7583409d96e984c5).
Two full1265-atom and two partial656-atom searches, four written ranks each, same1909work/all143flag0excluded. Full duplex rank3 gaps8.51/10.28A; best-scoreX56.34/63.11A. ShortX does not rescue placement.32analytic common-translation cases; full duplexrank3 RMSfloor5.907A. All ranks/refusals retained.
**Limit:** No solved structure, target adoption, Rfree, ordinary refinement parent or native recovery. Partial full-parent projections are unscored. Repeated template retains mixed centre-nick chemistry. No public runtime change.

<a id="e_3t18_terminal_reach_packing"></a>
### E_3T18_TERMINAL_REACH_PACKING — Bounded terminal geometry and fixed-scale work readback; no native recovery

[Evidence contract](topostitch-periodic.md#w462w463--terminal-reach-and-neighbour-packing) at [W463](https://github.com/vecchioni-lab/NASolve/commit/579c18b33c89efd7cddc2cbe26bc5ccdf5cf8019).
Two terminal bends of32.47/31.68 degrees bring five sticky contacts from11.64–13.53 to2.07–4.11 A with all six crossovers fixed. Five fractions expose a1.650 A quarter-step phosphate–sugar approach and a0.562 A full-step base collision. All179 links, expanded sugar signs, complete nearby external images and both frozen work subsets retained.
**Limit:** Successful reach is not recovered chemistry or correct packing. Mixed work-score changes select no fraction. All143 original flag-zero indices withheld; no Rfree, density optimization, ordinary parent or adoption. Centre nick phase remains unresolved.

<a id="e_3t18_local_packing_direction"></a>
### E_3T18_LOCAL_PACKING_DIRECTION — Source-bound local linear feasibility and one finite geometric witness

[Evidence contract](topostitch-periodic.md#w464--a-local-approach-that-opens-the-competing-contact) at [W464](https://github.com/vecchioni-lab/NASolve/commit/056df0d1cf96a874b81abc5c3989f9330efd8905).
One0.25-degree parameter-norm step shortens all five long sticky distances, opens OP1-to-image-C4prime1.650→1.669 A and improves both plane angles, with no new close pair in complete neighbouring-image readback. All six junctions and sugar signs retained.
**Limit:** Link strain slightly worsens; raw work changes tiny/mixed. The starting collision remains, and local feasibility does not establish a complete path, recovery or adoption.

<a id="e_3t18_safeguarded_path"></a>
### E_3T18_SAFEGUARDED_PATH — Bounded geometric continuation and independent retained-state readback

[Evidence contract](topostitch-periodic.md#w465--safeguarded-approach-and-a-second-neighbour) at [W465](https://github.com/vecchioni-lab/NASolve/commit/ce5a3a7ac4db12a8ae8c27c1e8eda305f3433f92).
Six accepted advances, twelve stored finite requests. Five sticky distances and both planes improve; OP1-to-image-C4prime opens1.650→1.659 A. Final five trials create a second OP1-to-image-O4prime close contact, so the exact last accepted state is retained.
**Limit:** Conservative path/constraint-set stop, not general impossibility. Exact source-strain guard is not a biological tolerance. PDB rounding fails that diagnostic inequality by0.000034 A; output stays unselected. No native refinement or free-set use.

<a id="e_3t18_bend_location_descriptor"></a>
### E_3T18_BEND_LOCATION_DESCRIPTOR — Read-only retrospective geometry with synthetic and independent arithmetic controls

[Evidence contract](topostitch-periodic.md#w466--do-midpoint-paths-identify-a-bend-location) at [W466](https://github.com/vecchioni-lab/NASolve/commit/c630b61185b0463d53440574bc1eee5e6debbfa9).
The 29-pair deposited midpoint path has a best single-hinge residual of 3.04 A RMS, versus 1.91 A for the drawing control. Short-window tangent profiles change with 3/5/7-pair width and oscillate in both models, preventing a reliable physical hinge/distributed-bend assignment.
**Limit:** 6.31 A coordinates; no calibrated uncertainty, density inference or independent C3 replicates. Window endpoints differ. No new placement/refinement or forward-model change.

<a id="e_3t18_placed_periodic_bridge"></a>
### E_3T18_PLACED_PERIODIC_BRIDGE — Source-only finite bend, native periodic geometry and independent written readback

[Evidence contract](topostitch-periodic.md#w467w469--bridge-the-placed-triangle-and-recover-its-periodic-backbone) at [W469](https://github.com/vecchioni-lab/NASolve/commit/101dea51ed322f8b9199dd71f4d761fd5ae5c909).
Six gaps 8.51/10.28 A close to1.61–1.62 A; all179 strand links1.589–1.627 A, no screened internal/external nonbonded pairs below2.2 A,558 sugar hands retained. Original20 A and cleanup2 A caps pass. Tiny fixed-scale working residual gain.
**Limit:** Fixed bases and assumed nick phase; residual sugar/torsion strain, model-biased parent map and ordinary diffraction support unresolved. No automatic adoption or public runtime change.

<a id="e_3t18_local_bounded_bridge"></a>
### E_3T18_LOCAL_BOUNDED_BRIDGE — Saved-map readback, one local motion, native refusal and fixed-coordinate partial qualification

[Evidence contract](topostitch-periodic.md#w470w473--retain-the-placed-arm-with-a-smaller-local-bridge) at [W473](https://github.com/vecchioni-lab/NASolve/commit/08d9ce0ff04fdd700c7c8f7763f55d995505e39c).
Two six-pair windows retain the exterior. Native recovery connects all joins but exceeds2 A; predeclared80% partial passes at1.976 A, keeps179 links1.433–1.816 A and improves fixed-scale workLS .307982→.295993. Fresh native score verifies358 full-cell joins; all sugar signs retained.
**Limit:** Six fixed-base contacts2.078–2.158 A and phosphate strain remain. Model-phased map is biased. Full endpoint refused, no Free/deposit use, no ordinary refinement or automatic selection here.

<a id="e_3t18_fragment_overlap"></a>
### E_3T18_FRAGMENT_OVERLAP — Saved-placement common-frame overlap and orbit-coverage audit

[Evidence contract](topostitch-periodic.md#w474--compare-shared-fragments-without-counting-a-recut-twice) at [W474](https://github.com/vecchioni-lab/NASolve/commit/d165679ec6635852496d3998e67a0042a267b3c5).
96 rank-pair comparisons,128 overlapping cyclic assignments/768 operation cases; nearest full/short duplex3.58A RMS adds0 orbit sites. Best fullX/duplex20.74A;shortX/duplex18.25A. Compatible relocated and zero-extra-coverage controls pass;0.05A perturbation fails precision equivalence;3846 scalar checks agree.
**Limit:** 160 cyclic assignments have no shared atoms and remain unassessed. No combined pose or additional coverage adopted; no independent subfragment fit, new search, Free/deposit use or native job. Pairwise origin choices do not establish one multi-body frame.

<a id="e_3t18_joint_phosphate_construction"></a>
### E_3T18_JOINT_PHOSPHATE_CONSTRUCTION — Joint named-phosphate construction

[Evidence contract](topostitch-periodic.md#w475w476--make-room-for-both-crossover-phosphates) at [W475](https://github.com/vecchioni-lab/NASolve/commit/1bc7fde1a8d20d08aec4c1e5dee18d3f0c98f11d).
Two translations0.485/0.164A clear nine probe clashes, preserve both enclosures/named signs, all sugar hands and exterior; original cleanup max1.99902A.1292 independent checks.
**Limit:** Four attachments remain1.54-1.58A; donor sugar angle137.28deg. Within-cap strained seed, not chemical acceptance. No observations/Free/deposit.

<a id="e_3t18_joint_phosphate_recovery"></a>
### E_3T18_JOINT_PHOSPHATE_RECOVERY — One periodic recovery and separate ordinary readback

[Evidence contract](topostitch-periodic.md#w475w476--make-room-for-both-crossover-phosphates) at [W476](https://github.com/vecchioni-lab/NASolve/commit/1bc7fde1a8d20d08aec4c1e5dee18d3f0c98f11d).
Geometry cycle retains both enclosures, links1.593-1.650A and no new contacts, but reaches2.790A from original W471; refused.24036 cold checks. Separate W475 ordinary refine018 retains enclosures/all179 links and54/2136 exceptions; Rwork/Rfree.4073/.3847.
**Limit:** Caps checked at endpoints, not enforced by native optimizer; no clipping/reset or new mask. Ordinary follow-through uses its own recipe and leaves compressed sugar attachment/pair strain; gapped control fits better. No model selected.

<a id="e_3t18_conditional_fragments"></a>
### E_3T18_CONDITIONAL_FRAGMENTS — Search a junction and its orbit-disjoint paired core together

[Evidence contract](topostitch-periodic.md#w477w479--place-complementary-fragments-in-one-search) at [W477](https://github.com/vecchioni-lab/NASolve/commit/a2f9a38eadcf0d23ba816638b1fd0f13a96f883f).
Two installed requested orders return the same 1,066-atom solution: TFZ-equivalent 8.3 / LLG 97. The 52 written sites cover 156 of 186 physical sites. Best tested common orbit leaves twelve interfaces 20.76–48.69 Å apart; 228 cross-body/image pairs and 72 directed neighbour contacts are shorter than 2.2 Å. Compatible source maximum 1.606 Å; displaced-core negative 11.25 Å. Independent readback: 126,402 scalar checks.
**Limit:** Phaser renames the core chains; the original installed read_pose refusal is retained. A private unique full-chain identity map validates both rigid transforms. Both native runs try both initial permutations. No assembly, Free/deposit use or ordinary refinement.

<a id="e_3t18_initial_order"></a>
### E_3T18_INITIAL_ORDER — Distinguish initial search order from native permutations

[Evidence contract](topostitch-periodic.md#w477w479--place-complementary-fragments-in-one-search) at [W478](https://github.com/vecchioni-lab/NASolve/commit/a2f9a38eadcf0d23ba816638b1fd0f13a96f883f).
Explicit native order_auto=False starts the core first, then permits the other initial permutation. All 1,066 final native atom records match the automatic result exactly.
**Limit:** Direct native control, not a verified installed numbered run or exclusive-order claim; same fixed inputs, working observations, composition and budgets.

<a id="e_3t18_exclusive_order_boundary"></a>
### E_3T18_EXCLUSIVE_ORDER_BOUNDARY — Retain the failed exclusive-order interpretation

[Evidence contract](topostitch-periodic.md#w477w479--place-complementary-fragments-in-one-search) at [W479](https://github.com/vecchioni-lab/NASolve/commit/a2f9a38eadcf0d23ba816638b1fd0f13a96f883f).
order_auto=False plus permutations=False reaches both native setters, but the native FAST history still tries the alternate initial permutation. Four executions yield byte-identical 1,066 native atom records: one unique final observation. Offline illustrated report passes.
**Limit:** No strict-order support claimed. Rowan owns general PreMR chain mapping and order policy. No further search, geometry panel, selected assembly, public runtime/schema change or Free use.

<a id="e_3t18_fixed_flank_core"></a>
### E_3T18_FIXED_FLANK_CORE — Known-partial synthetic qualification and unresolved experimental core

[Evidence contract](topostitch-periodic.md#w480--hold-the-flanks-and-search-the-core) at [W480](https://github.com/vecchioni-lab/NASolve/commit/f13723d941b6102ebec25c526952197174660e8c).
Synthetic core0.07755A RMS; all527 held atoms preserved after exact whole-return crystal restoration. All8 written work-data alternatives remain disconnected: worst required join71.0-79.1A. Common-B work gains do not establish routing.250661 independent scalar checks; offline illustrated page passes.
**Limit:** Native FIXB/zero relative offset survives but output atomic B changes; internal normalized background factors not independently reconstructed. No model selected, Free/deposit, ordinary refinement or public runtime/schema change.

<a id="e_3t18_local_paired_step"></a>
### E_3T18_LOCAL_PAIRED_STEP — Local unchanged-sequence displacement and chemical refusal

[Evidence contract](topostitch-periodic.md#w481--local-paired-step-displacement-controls) at [W481](https://github.com/vecchioni-lab/NASolve/commit/ed043461632f2a08aeb0b16c41403a14c4d6ba75).
Four source-measured local paired-step controls from refine018 preserve original typed sequences/pairs and fixed exterior; all fail packing/closure/enclosure.183-309 internal contacts, maximum links6.24-8.65A. Best squared work residual improves.21865->.20665 while absolute residual worsens.46253->.47211.13689 independent checks; no native recovery/model selection.
**Limit:** Not literal resequencing; four motions only, not a universal local-repair impossibility. Work readback is in-sample. Old2A backbone contract not reset at ordinary parent; original20A positional extent retained.

<a id="e_3t18_interior_redistribution"></a>
### E_3T18_INTERIOR_REDISTRIBUTION — Original-register bounded work-only bend candidate

[Evidence contract](topostitch-periodic.md#w482w483--separate-interior-redistribution-from-terminal-turn) at [W482](https://github.com/vecchioni-lab/NASolve/commit/961c9fef7a3b24385c8e8918b87066ec4b435b59).
Held-terminal interior candidate improves squared work score only; exact zero, all179 enclosures and no screened contacts retained. Net terminal turn invariant.10699 checks.
**Limit:** Matched ordinary returns now observed by Rowan; terminal improves native work but increases local outliers, common-scale held-out comparison inconclusive. No adoption.

<a id="e_3t18_fixed_crossing_terminals"></a>
### E_3T18_FIXED_CROSSING_TERMINALS — Original-register bounded work-only bend candidate

[Evidence contract](topostitch-periodic.md#w482w483--separate-interior-redistribution-from-terminal-turn) at [W483](https://github.com/vecchioni-lab/NASolve/commit/961c9fef7a3b24385c8e8918b87066ec4b435b59).
Fixed-crossing terminal candidate improves both work residuals, all179 enclosures/orders and zero screened contacts retained. Net chord+0.726deg, pair-normal-3.664deg; separate descriptors.11363 checks.
**Limit:** Matched ordinary returns now observed by Rowan; terminal improves native work but increases local outliers, common-scale held-out comparison inconclusive. No adoption.

<a id="e_3t18_measured_conserved_partial"></a>
### E_3T18_MEASURED_CONSERVED_PARTIAL — Measured-source partial work-only MR comparison

[Evidence contract](topostitch-periodic.md#w484--transfer-a-sequence-exact-measured-duplex-partial) at [W484](https://github.com/vecchioni-lab/NASolve/commit/b8588f1cd7a5a8cffe763b96f0b5712708f5e14e).
Twenty sequence-exact measured pairs versus matched drawing,820atoms each;four actual work-only ranks each; measuredrank2 agrees withW459rank3 at2.45A sugar RMS.120/186sites,all six crossovers incomplete;source3.956A gap retained.10696checks.
**Limit:** Shared-work placement agreement,not solved or chemically closed. No target coordinates,Free selection,ordinary refinement or full builder claim.

<a id="e_3t18_measured_target_duplex"></a>
### E_3T18_MEASURED_TARGET_DUPLEX — Complete target-sequenced measured-arm work-only search

[Evidence contract](topostitch-periodic.md#w485--rebuild-the-target-sequence-on-a-measured-arm-shape) at [W485](https://github.com/vecchioni-lab/NASolve/commit/25449343c78be6fa1de43b5d40d3f0288eecae3b).
Target-sequenced measured arm:14Coot base rebuilds,1265matched atoms,676backbone atoms held. One actual search,4ranks; leading5.23/2.41A crossings but63between-arm clashes and15stretched physical links.28076checks; no adoption.
**Limit:** Search-only pilot,not automatic similar-structure construction or recovered chemistry. All4ranks,both image senses,source/new gaps and real nick retained. No target coordinates or Free selection.

<a id="e_3t18_measured_graph_admission"></a>
### E_3T18_MEASURED_GRAPH_ADMISSION — Admit the full measured-arm graph before moving it

[Evidence contract](topostitch-periodic.md#w486--admit-the-declared-measured-arm-graph-before-moving-it) at [W486](https://github.com/vecchioni-lab/NASolve/commit/3e557bc128ed5b72d10243c08184e3027af3a604).
Nine held-sugar grafts fail a necessary span bound. Actual native default admits334/358 links; private graph-audited6.08A recognition admits358 bonds,1432angles,1074torsions with no extra covalence. Zero optimization.
**Limit:** Necessary bound and local native interpretation only; no recovered model, movement-cap increase, public default or diffraction. Initial exact-coordinate refusal retained.

<a id="e_3t18_measured_fixed_base_recovery"></a>
### E_3T18_MEASURED_FIXED_BASE_RECOVERY — Retain fixed-base recovery and its source-cap refusal

[Evidence contract](topostitch-periodic.md#w487--retain-a-fixed-base-recovery-that-exceeds-its-source-allowance) at [W487](https://github.com/vecchioni-lab/NASolve/commit/3e557bc128ed5b72d10243c08184e3027af3a604).
One full-periodic fixed-base200-iteration cycle closes358 bonds and clears132 screened contacts; written4.448A exceeds declared3.83A allowance. All558 single-molecule sugar signs survive, but3P enclosures and6named orders fail. No adoption.
**Limit:** Raw/projected/written states separate; source-bound closed drawing oxygen reference. No interpolation, restart, work/Free rescue or ordinary refinement.

<a id="e_unbent_mr_end_alignment"></a>
### E_UNBENT_MR_END_ALIGNMENT — Distinguish end repair from unresolved MR placement

[Evidence contract](topostitch-periodic.md#w488--distinguish-end-repair-from-an-unresolved-mr-placement) at [W488](https://github.com/vecchioni-lab/NASolve/commit/8fdc6133fc92fd625c0bf5ae6946db92bf4ae93b).
Two authenticated archived asymmetric searches and two actual four-rank paper-duplex MR controls.119links reconstructed per physical molecule.889/899 GA-TC rigid-cap bounds2.005/4.566A; symmetric six-crossing orbits remain open.764checks, work membership exact; no deformation or adoption.
**Limit:** Asymmetric sources already carry construction shape; only archived top coordinates retained. Symmetric inputs are independent duplexes, not a qualified common parent.2T3 SI/deposit sequences differ;2T7 target overhang differs. No Free selection, bend diagnosis or full-molecule target fit.

<a id="e_end_neighbour_views"></a>
### E_END_NEIGHBOUR_VIEWS — Six physical ends with complete crystal neighbours

[Evidence contract](topostitch-periodic.md#w489--inspect-each-physical-end-with-its-actual-crystal-neighbour) at [W489](https://github.com/vecchioni-lab/NASolve/commit/38e25324a8a10374648ac7140ee7adeed79b995c).
24 source-bound end scenes;132936 coordinate checks;48 offline local/whole views, rotation and atom picking checked.
**Limit:** Symmetric ranks remain diagnostic and routing ambiguous. No new MR, fitting, bend, refinement or adoption.

<a id="e_measured_stem_wing_source"></a>
### E_MEASURED_STEM_WING_SOURCE — Independent source-only stem/wing and image audit

[Evidence contract](topostitch-periodic.md#w490--audit-a-measured-stem-with-two-short-junction-wings) at [W490](https://github.com/vecchioni-lab/NASolve/commit/34fbe54c457681b4d968b126d701bc41e521e35d).
63862 checks;154 four-per-side cut intervals;20+4+4 longest chosen stem,19+4+4 opposite. Unique donor image, exact820-atom shared stem and1148-atom matched long/winged bodies.
**Limit:** Target one-slot reassignment leaves8.236/6.314A gaps. No new MR, target coordinates, reflection or score readback; Birch owns comparison. Full physical G1OH and179links remain distinct from scattering template.

<a id="e_end_motion_network_library"></a>
### E_END_MOTION_NETWORK_LIBRARY — Pure end-frame observations and complete routing controls

[Evidence contract](topostitch-periodic.md#w491--distinguish-end-mismatch-repair-motion-and-complete-routing) at [W491](https://github.com/vecchioni-lab/NASolve/commit/d394a0cd62ac9241129447808aaf0531382c50a7).
221 focused tests;1872 chemistry tests+10subtests;544 cold checks;24end rows. Asymmetric1complete/7partial schemes; symmetric6/28 with2559 atom-orbit coincidences.
**Limit:** No adopted topology or repair;35A diagnostic scope. Raw phase/axial pose uncalibrated. All8 bridge-reference flanks cross arm routes. No new native trajectory or diffraction.

<a id="e_889_local_end_accommodation"></a>
### E_889_LOCAL_END_ACCOMMODATION — Bounded original-end geometry control with retained cap refusal

[Evidence contract](topostitch-periodic.md#w492--try-local-889-end-accommodation-without-moving-the-triangle) at [W492](https://github.com/vecchioni-lab/NASolve/commit/830ead8b6fb23440366e38decc4631c9af0b2b26).
Six grafts exceed3.78A. One96-atom fullP65 native trial retains19acceptedsteps/3.586A before3.849A refusal; moving-contact count126→18, longeststicky6.33A.119P enclosures/orders and378hands survive; stacking/sugar/new contacts remain. Exact derivative and written-frame readbacks, transparent figures.
**Limit:** Geometry-only local decluttering, not closure, convergence, diffraction, accepted scaffold or automatic routing. No cap increase/restart. Pair bundles present; added stacking absent.

<a id="e_local_stack_common_image_intake"></a>
### E_LOCAL_STACK_COMMON_IMAGE_INTAKE — Saved-coordinate stack and common-image receiving check

[Evidence contract](topostitch-periodic.md#w493--receive-relative-stacks-and-gather-an-interface-without-moving-it) at [W493](https://github.com/vecchioni-lab/NASolve/commit/fd61f4ca3d05a7b4d12a35922a64620b2c1d81c9).
Exactly four relative native stack terms;164checks and288derivatives in3savedstates. All186graph edges and2562coordinates preserve their physical image relationships;431atoms gathered and inverse verified.
**Limit:** No optimization/new model/scientific acceptance. Relative planes do not constrain rise/twist. Common-image arithmetic does not admit an isolated P1 native model or independent duplicate ASU freedom.

<a id="e_source_cap_core_and_independent_pair_limits"></a>
### E_SOURCE_CAP_CORE_AND_INDEPENDENT_PAIR_LIMITS — Source-only cap and independent-pair construction refusals

[Evidence contract](topostitch-periodic.md#w494w495--separate-end-core-fitting-from-attachment-and-stack-recovery) at [W495](https://github.com/vecchioni-lab/NASolve/commit/260cfe8fe8c9deec8429fa5255f4f0911a671f3e).
Six intact-cap and six independent-pair fits close pair contacts but all exceed the unchanged3.78A local source allowance; complete coordinates,119link/packing/phosphate/sugar readbacks retained.
**Limit:** Two particular rigid source-copy constructions; no universal repairability claim, native recovery, data, adoption or widened cap.

<a id="e_matched_end_stack_recovery"></a>
### E_MATCHED_END_STACK_RECOVERY — Matched original-end native pair/stack recovery

[Evidence contract](topostitch-periodic.md#w496--compare-local-end-recovery-with-four-relative-stack-terms) at [W496](https://github.com/vecchioni-lab/NASolve/commit/e8900d8bb3e77e068227475709daf1dbb02764e6).
Four relative stacks give a small change in local decluttering; same original cap stops at19 accepted steps. Complete retained/refused states,119links and periodic chemistry are preserved.
**Limit:** No sticky closure, completed optimizer, diffraction support or selected model. Both retained poses differ0.012A RMS over96movers.

<a id="e_paired_end_cap_backbone_recovery"></a>
### E_PAIRED_END_CAP_BACKBONE_RECOVERY — Two-source bounded paired-cap native backbone cleanup

[Evidence contract](topostitch-periodic.md#w497--construct-a-paired-end-before-bounded-backbone-cleanup) at [W497](https://github.com/vecchioni-lab/NASolve/commit/91987bedca0701f68d465f36fc69f386da34d3af).
Existing cap03 under an explicitly separate two-step construction scope keeps paired contacts; fixed-base cleanup improves both exits and packing while retaining119phosphate enclosures/orders and378hands. Six accepted steps, then stage-cap refusal.
**Limit:** Residual sugar/attachment strain and two new unique short image contacts; no completed optimizer, wider motion, diffraction or selected model. Earlier3.78A refusal unchanged.

<a id="e_saved_cap_failed_direction"></a>
### E_SAVED_CAP_FAILED_DIRECTION — Saved failed-direction finite geometry and radial bound

[Evidence contract](topostitch-periodic.md#w498--shorten-the-actual-failed-direction-without-scoring-it) at [W498](https://github.com/vecchioni-lab/NASolve/commit/9c6b8f667eb4f665538dc7f17dfbbe773d1b0f2a).
Actual captured direction has a shorter admissible0.062A probe; attachments improve while donor sugar angle contracts95.8to93.8degrees.22checks, no new neighbour contact.
**Limit:** Predicted native decrease only; no score, coordinatePDB, optimizer continuation, accepted candidate or proof of anchor impossibility.

<a id="e_matched_mobile_base_cap_recovery"></a>
### E_MATCHED_MOBILE_BASE_CAP_RECOVERY — Matched fixed/mobile-base paired-cap native recovery

[Evidence contract](topostitch-periodic.md#w499--compare-fixed-and-mobile-bases-at-the-same-paired-end) at [W499](https://github.com/vecchioni-lab/NASolve/commit/fcede88d4fc64794443b138445342e8cfaf4117a).
Releasing42base/C1atoms from the same cap retains2.79–2.92A pairing and all phosphate/sugar signs; attachment/packing improve but donor angle contracts. Both old caps hold; native stops on a2.053A request after10accepted advances.
**Limit:** Unconverged bounded geometry-only returns with residual sugar strain and one new unique external contact; no diffraction, general repair or model adoption.

<a id="e_end_force_context_889"></a>
### E_END_FORCE_CONTEXT_889 — Paired-end saved force and physical donor analysis

[Evidence contract](topostitch-periodic.md#w500--distinguish-local-sugar-force-tradeoffs-from-arm-motion) at [W500](https://github.com/vecchioni-lab/NASolve/commit/dc4ab355280955646f2688327a2756bc558de195).
Exact284native chemical rows and288saved derivatives separate donor-angle/attachment tradeoffs. All12unscored probes preserve caps and screened neighbours. No new native score.
**Limit:** Tiny simultaneous gain, nonstationary state and unmeasured held-neighbour reactions; no material repair, arm-motion necessity or diffraction claim. Adjacent-site reporting control retained and corrected explicitly.

<a id="e_damped_end_chemistry_refusal"></a>
### E_DAMPED_END_CHEMISTRY_REFUSAL — Damped native-chemical end proposals

[Evidence contract](topostitch-periodic.md#w501--test-a-damped-local-chemical-direction-before-native-scoring) at [W501](https://github.com/vecchioni-lab/NASolve/commit/ffcb4fffd509a9866d1ddbad727987fb6a2b14ea).
Three finite radii preserve caps, phosphate/sugar signs and contact inventory but shorten both attachments while opening donor angle. No eligible native score.
**Limit:** Local harmonic proposal only; no convergence, actual native gain or arm-motion inference.

<a id="e_joint_sugar_attachment_step"></a>
### E_JOINT_SUGAR_ATTACHMENT_STEP — One actual native-scored joint end repair

[Evidence contract](topostitch-periodic.md#w502--receive-one-joint-sugar-and-attachment-repair-under-original-bounds) at [W502](https://github.com/vecchioni-lab/NASolve/commit/df3940a6a9b4d382829b751f2e618ec14f66736a).
One constrained local proposal improves donor angle and both attachments; native target drops436.46 with all original caps,119P orientations,378hands and neighbour identities retained. Exact replay refusal remains visible.
**Limit:** Single geometry step with residual strain and a higher periodic repulsion component. No convergence, diffraction, public API promotion or model adoption.

<a id="e_end_repair_fixed_work"></a>
### E_END_REPAIR_FIXED_WORK — Saved local end repair on one frozen working scale

[Evidence contract](topostitch-periodic.md#w503--check-the-local-end-repair-against-one-frozen-working-scale) at [W503](https://github.com/vecchioni-lab/NASolve/commit/4b15b2ed177111908ca03453f72765660dbab4cc).
Four immutable889 poses on1392work rows: MR0.51336, cap0.50588, cleanup0.50544, finite step0.50546. Last chemical step essentially ties; exact archived policy and independent membership/arithmetic pass.
**Limit:** NeutralB20/Q1 fixed-scale work-only convention; no ordinary refinement, independent prediction, test selection or adoption.

<a id="e_899_two_sided_end_frames"></a>
### E_899_TWO_SIDED_END_FRAMES — Source-only paired-cap receiving comparison

[Evidence contract](topostitch-periodic.md#w504--test-both-899-end-attachments-and-their-held-neighbours) at [W504](https://github.com/vecchioni-lab/NASolve/commit/bf9a8a71abdcf8641310df613775345750ce8585).
Seven899 caps pair the tips but leave attachment/held-neighbour costs; three cross-arm references excluded. Other required tips and complete matching stay fixed. All physical chemistry and competitive images retained.
**Limit:** No native recovery, diffraction or adoption. Rigid-cap failure does not establish a universal bend requirement; AA/TT source exemplar absent.

<a id="e_899_original_flexible_end"></a>
### E_899_ORIGINAL_FLEXIBLE_END — Bounded original899 native end accommodation

[Evidence contract](topostitch-periodic.md#w505--allow-the-original-899-ends-to-accommodate-with-the-arms-held) at [W505](https://github.com/vecchioni-lab/NASolve/commit/35566496c4696e6a4f169a67088de56209dc4409).
62 accepted steps reduce partner-plane mismatch and clear25 unique neighbour contacts; five sticky distances remain6.19–8.69A. All119links, phosphate order/enclosure,378hands and other ends retained; sugar/attachment costs visible.
**Limit:** Original3.75A cap refuses next3.768A request; retained3.6955A state is unselected. No diffraction, general bend requirement or restart.

<a id="e_current_repair_review_draft"></a>
### E_CURRENT_REPAIR_REVIEW_DRAFT — Prepare an unapplied preserving documentation review

[Evidence contract](topostitch-periodic.md#w506--prepare-a-preserving-documentation-reassessment) at [W506](https://github.com/vecchioni-lab/NASolve/commit/24179f0833be3cfef1ec450720f5cfc66e5c41a3).
Ten-document draft passes 1,039 preservation and 102 link checks; all earlier evidence and gates retained.
**Limit:** Not applied; intervening W507 requires a source-checked rebase at the scheduled review.

<a id="e_899_connected_template_reopened"></a>
### E_899_CONNECTED_TEMPLATE_REOPENED — Construct the paired 899 end and relax its actual nicks

[Evidence contract](topostitch-periodic.md#w507--construct-a-paired-end-and-relax-the-restored-nicks) at [W507](https://github.com/vecchioni-lab/NASolve/commit/24179f0833be3cfef1ec450720f5cfc66e5c41a3).
Paired construction and reopened native recovery retain exact physical nick identity; sticky contacts 2.71–2.87 Å, all backbone links 1.552–1.622 Å. Both nicks, paired flanks and neighbours measured.
**Limit:** FAILED; phosphate, sugar, attachment and packing costs retained. No diffraction/adoption or native ligate/refine/reopen API. First execution timed out; identical-input retry only.

<a id="e_current_repair_stage_reassessment"></a>
### E_CURRENT_REPAIR_STAGE_REASSESSMENT — Current Willow/Pine documentation reassessment after W507

[Evidence contract](topostitch-periodic.md#w508--reconcile-current-repair-stages-with-the-retained-evidence) at [W508](https://github.com/vecchioni-lab/NASolve/commit/99bbee4e7bdb256745fd94f9bb06cf2a99f992e5).
Short current handoff/map, updated descriptor/figure and stage-specific next gates preserve all earlier evidence. Explicit branch ownership and 2T3/8DAG source qualifications; W507 construction/reopened chemistry and later diffraction remain separate.
**Limit:** Documentation only. No acceptance status, public runtime, scientific artifact or observation changes. No new trajectory or full-suite claim.

<a id="e_paired_end_method_automatic_boundary"></a>
### E_PAIRED_END_METHOD_AUTOMATIC_BOUNDARY — Paired-end method and prospective explicit-request receiver

[Evidence contract](topostitch-periodic.md#w509--record-paired-end-recovery-and-its-automatic-trial-boundary) at [W509](https://github.com/vecchioni-lab/NASolve/commit/2f4a097e75d14334bcce749f65c12349dbeda339).
W507 paired construction survives recovery after restoring real nicks. Source-derived sequences, chemistry/held inventories and all sealed evidence verified; existing owners and explicit automatic-trial requirements documented with alternatives.
**Limit:** Read-only method/receiving audit. No general runtime, new native science, automatic partner choice, diffraction acceptance or adoption; W507 residual chemistry and cap stop retained.

<a id="e_3t18_paired_junction_template_finite"></a>
### E_3T18_PAIRED_JUNCTION_TEMPLATE_FINITE — Finite paired-template transfer at two true3T18 crossovers

[Evidence contract](topostitch-periodic.md#w510--test-a-paired-junction-template-on-the-placed-3t18-duplex) at [W510](https://github.com/vecchioni-lab/NASolve/commit/af5e612415e8314e508c968abf92639a7aa42e98).
A whole-phosphate graft restores both selected bond lengths/enclosures/orders but leaves attachment costs,9.077A movement,8.814A other gaps and441 screened internal contacts. Exact held atoms, real nicks and all558 sugar signs retained.
**Limit:** Unselected finite construction only, outside prior3.83A comparison. No native optimization, work/Free or solved-coordinate input; not general impossibility. W507 remains a separate successful nicked-end construction.

<a id="e_intact_donor_wing_seam"></a>
### E_INTACT_DONOR_WING_SEAM — Intact measured donor wing work-only search

[Evidence contract](topostitch-periodic.md#w511--intact-donor-wing-control-and-ordinary-x-boundary) at [W511](https://github.com/vecchioni-lab/NASolve/commit/fd23c995f9fa72cc31db6119aa0d794ca8949896).
Four ranks; top TFZ10.9/LLG118 retains donor internal bonds but leaves2.46/5.71A target-slot seams and51.3deg local axis mismatch under one common finite C3.
**Limit:** Wing is not ordinary X; donor/target routes differ. No stitching, refinement or adoption. Ordinary donor midpoint-cut audit remains.

<a id="e_donor_register_repair_sticky_scope"></a>
### E_DONOR_REGISTER_REPAIR_STICKY_SCOPE — Source-restored sticky diagnostic and prospective paired redistribution

[Evidence contract](topostitch-periodic.md#w512--retain-the-donor-scaffold-and-check-restored-sticky-ends) at [W512](https://github.com/vecchioni-lab/NASolve/commit/763ba94bb3235512714bc3520c9d4a0eaf4dc19b).
Useful17bp donor scaffold retained by investigator. Source-anchored unsearched sticky restoration gives9.02–13.48A contacts and47.1/71.2deg plane mismatch. Sequence-correct6/17/6→5/18/6 repair queued at unchanged186nt.
**Limit:** Restored tips were absent fromMR; no target rebuilding, native recovery, diffraction or global-routing acceptance. Initial unanchored extension retained but not admitted.

<a id="e_ordinary_donor_x_search"></a>
### E_ORDINARY_DONOR_X_SEARCH — Ordinary donor X work-only placement and periodic seam check

[Evidence contract](topostitch-periodic.md#w513--ordinary-measured-junction-x-work-only-search) at [W513](https://github.com/vecchioni-lab/NASolve/commit/74a9a473f1ca3b921f9c86b8a7e1039484b57ebf).
One four-rank search. Top TFZ9.2/LLG88, intact donor internal junctions,8.88/3.75A duplex seams and36.8deg mismatch.27 inter-copy and32 directed external short contacts retained.
**Limit:** Donor17bp, not rebuilt target18bp; mixed nick phase is scattering-only. No refinement, target-coordinate input or adoption. All ranks and both C3 senses retained.

<a id="e_donor_mid_duplex_finite"></a>
### E_DONOR_MID_DUPLEX_FINITE — paired donor mid-duplex construction

[Evidence contract](topostitch-periodic.md#w514--paired-donor-mid-duplex-construction) at [W514](https://github.com/vecchioni-lab/NASolve/commit/e268b461971ac0159b55e832e7af88fe6d97a250).
82mobile/1183held,3.153A movement; principal gap8.880→3.207A, opposite3.754→1.069A. Junctions and paired chemistry held; neighbouring steps stretch3.884/3.752A.
**Limit:** One finite source-derived four-pair window; both phosphate enclosures outside, no native recovery/adoption.

<a id="e_donor_native_context_boundary"></a>
### E_DONOR_NATIVE_CONTEXT_BOUNDARY — donor native receiving boundary

[Evidence contract](topostitch-periodic.md#w515--donor-native-receiving-boundary) at [W515](https://github.com/vecchioni-lab/NASolve/commit/e268b461971ac0159b55e832e7af88fe6d97a250).
Existing target/admission receipts do not cover donor14/31/51 and mixedG51/G1. DonorG1 still carriesP/OP1/OP2 in the scattering expansion; held exterior overlaps persist.
**Limit:** Read-only boundary. No native job, no general impossibility claim; new donor-specific native interpretation and separate exterior scope required.

<a id="e_donor_p1_native_admission"></a>
### E_DONOR_P1_NATIVE_ADMISSION — admit the actual donor P1 graph

[Evidence contract](topostitch-periodic.md#w516--admit-the-actual-donor-p1-graph) at [W516](https://github.com/vecchioni-lab/NASolve/commit/2c806b99480fb095325f9a800c9727f25f1cc0bf).
Two actual donor molecules, real G51/G1 and N51/N1 OHs;358bonds/1432angles/1074torsions,734 independent checks. Zero minimization.
**Limit:** Covalent admission only; SS roles recorded but not active. Held clashes and strain remain.

<a id="e_donor_seam_fixed_base_recovery"></a>
### E_DONOR_SEAM_FIXED_BASE_RECOVERY — recover the donor seam with bases held

[Evidence contract](topostitch-periodic.md#w517--recover-the-donor-seam-with-bases-held) at [W517](https://github.com/vecchioni-lab/NASolve/commit/2c806b99480fb095325f9a800c9727f25f1cc0bf).
One native cycle:3.207/1.070 to1.619/1.604A; all58local links1.604–1.634A, local enclosures pass, base/C1/pair/planes fixed.
**Limit:** Over-budget:2.997A seed/4.112A original vs2/3.4A. Held exterior clashes remain; ASU projection differs1.057A. No admission/refinement/adoption.

<a id="e_literal_target_x_search"></a>
### E_LITERAL_TARGET_X_SEARCH — One source-only literal target X work search

[Evidence contract](topostitch-periodic.md#w518--search-one-literal-target-sequenced-junction-x) at [W518](https://github.com/vecchioni-lab/NASolve/commit/39b22285152bd6f4c458bc9decd7f730bed052bd).
62sites/29pairs+4sticky nucleotides, intact1.614A crossovers. One four-rank work-only search: topTFZ8.8/LLG73,7.41/2.16A duplex gaps,26.1deg mismatch.
**Limit:** Three physical Xs not equivalent in coordinates/terminal inventory. Repeated selected X is not exact full-triangle scattering. Internal strain, gaps and crowding remain; no refinement/adoption.

<a id="e_target_end_network"></a>
### E_TARGET_END_NETWORK — Bind the complete target 3T18 end network

[Evidence contract](topostitch-periodic.md#w519--bind-the-complete-target-3t18-end-network) at [W519](https://github.com/vecchioni-lab/NASolve/commit/59aea7d2445c2cccde22927163d7d8bb593ce339).
Two actual P1 molecules; 12 ends, 18 eligible image edges and 125 complete matchings. Chosen geometry hypothesis covers all ends once.
**Limit:** Geometry-only partner choice; no working-data discrimination or universal routing proof.

<a id="e_target_paired_ends"></a>
### E_TARGET_PAIRED_ENDS — Construct the six target sticky ends

[Evidence contract](topostitch-periodic.md#w520--construct-the-six-target-sticky-ends) at [W520](https://github.com/vecchioni-lab/NASolve/commit/59aea7d2445c2cccde22927163d7d8bb593ce339).
Six paired constructions: 30 contacts 2.792–2.893 A; actual nicks restored, 10.245 A maximum move inside the declared 14.4 A source envelope.
**Limit:** Backbone strain, 12 local enclosure failures and new short contacts remain. Construction is not chemical acceptance.

<a id="e_target_end_receiver"></a>
### E_TARGET_END_RECEIVER — Qualify the full target end receiver

[Evidence contract](topostitch-periodic.md#w521--qualify-the-full-target-end-receiver) at [W521](https://github.com/vecchioni-lab/NASolve/commit/59aea7d2445c2cccde22927163d7d8bb593ce339).
Exact 358-bond target graph admitted after verified atom-order permutation; 428 static checks. Full recovery refused 3564 variables before optimization.
**Limit:** Existing driver permits at most 1200 variables; no limit widened or public receiver added.

<a id="e_target_end_single"></a>
### E_TARGET_END_SINGLE — Test one target sticky interface

[Evidence contract](topostitch-periodic.md#w522--test-one-target-sticky-interface) at [W522](https://github.com/vecchioni-lab/NASolve/commit/59aea7d2445c2cccde22927163d7d8bb593ce339).
One 198-atom interface passes 388 preflight and 7600 independent mapping checks. 900-second budget ended during derivative qualification, without a completed optimizer result or adopted state.
**Limit:** Held middle strain persists. End and middle masks are disjoint, but combined chemistry and diffraction remain untested. No restart or promotion of derivative snapshots.

<a id="e_target_combined_context"></a>
### E_TARGET_COMBINED_CONTEXT — Compose the target middle and six paired ends

[Evidence contract](topostitch-periodic.md#w523--compose-the-target-middle-and-six-paired-ends) at [W523](https://github.com/vecchioni-lab/NASolve/commit/007278e2595474056f140700f39aa88deb6128a6).
Independent replay verifies disjoint3930middle/948end atom changes,2706held records, exact crossovers and14physicalOH ends.
**Limit:** Geometry-only composition; native chemistry and held end packing require independent review.

<a id="e_target_combined_native"></a>
### E_TARGET_COMBINED_NATIVE — Receive the combined target in native geometry

[Evidence contract](topostitch-periodic.md#w524--receive-the-combined-target-in-native-geometry) at [W524](https://github.com/vecchioni-lab/NASolve/commit/007278e2595474056f140700f39aa88deb6128a6).
One100iteration native cycle admits358physical links and1732canonical terms; middle seams close to1.607–1.608A. Poutside42→6 and screened contacts361/10→6/0.
**Limit:** 24atoms exceed2Acleanup(max2.531);24long held links,6mobile invalid phosphate enclosures and held end-base overlaps remain. No interpolation/adoption/diffraction.

<a id="e_paired_preparation_replay"></a>
### E_PAIRED_PREPARATION_REPLAY — Generic private paired-template preparation replay

[Evidence contract](topostitch-periodic.md#w525--replay-paired-preparation-from-explicit-generic-requests) at [W525](https://github.com/vecchioni-lab/NASolve/commit/47081c1922cc97b2864e35384ce279748eb4ae0f).
One receiver reproduces saved899 and3T18 candidates byte-for-byte; source/template reorder and rename controls pass, plus a4pair identity arithmetic control. Independent6negative cases refuse after fixing held/write aliasing. Relocated replay passes with original-root reads denied.
**Limit:** Private explicit-request preparation only. Routing/physical incidence, full chemistry, density choice, recovery and ordinary adoption remain separate; only canonical six-pair real controls qualified.

<a id="e_combined_work_only"></a>
### E_COMBINED_WORK_ONLY — Five frozen full-P1 states on one parent working scale

[Evidence contract](topostitch-periodic.md#w526--compare-the-combined-construction-on-one-working-scale) at [W526](https://github.com/vecchioni-lab/NASolve/commit/b84dd97220ac0bf66c5afadd047399779e4c37a2).
Family-balanced squared work residual: original .21550, middle .20762, ends .22304, combined .21240, over-cap return .20630. Same atom/B/Q inventory and four frozen parent scales; 1909 original work families, 1532/377 partition, 143 original test families excluded. Independent factor and family checks pass.
**Limit:** Descriptive fixed-coordinate atomic-factor comparison, not ordinary refinement or independent validation. Correlated P1 equivalents are not new observations; secondary absolute residual rankings differ. Over-cap return remains refused and no model is selected.

<a id="e_full_model_finish"></a>
### E_FULL_MODEL_FINISH — Finish the connected target with restrained mobile bases

[Evidence contract](topostitch-periodic.md#w527--finish-the-connected-model-with-restrained-mobile-bases) at [W527](https://github.com/vecchioni-lab/NASolve/commit/9547930efbd7094f57ecf5bbf103e683c32299dc).
One 300-iteration all-atom native cycle closes all 358 links to 1.601–1.615 Å and removes 60 severe bond outliers. Six phosphate configurations retain 36 severe angle outliers. Same-scale all-work squared residual .193834; arm turn 38.5°.
**Limit:** Separately declared 3.5 Å endpoint allowance from retained W524; old 2 Å refusal remains. Independent local audit and fixed-work comparison, not ordinary diffraction, official OneDep or deposition acceptance.

<a id="e_phosphate_finish"></a>
### E_PHOSPHATE_FINISH — Recover six phosphate frames and audit the written endpoint

[Evidence contract](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint) at [W528](https://github.com/vecchioni-lab/NASolve/commit/9547930efbd7094f57ecf5bbf103e683c32299dc).
Twelve named OP replacements plus one 100-iteration same-force cycle gives zero covalent bond/angle outliers beyond four/five native widths, all 358 links 1.604–1.615 Å, all P enclosed and retained sugar hands/nicks. Fixed all-work squared residual .192942.
**Limit:** Full model remains REVIEW: six long pair contacts 3.915–3.989 Å, other compressed pairs, Probe 55.16/543 and 12 small published-DNA angle excursions. The other 377 working families slightly worsen. No test-amplitude use, ordinary refinement, automatic reference selection or adoption.

<a id="e_installed_paired_preparation"></a>
### E_INSTALLED_PAIRED_PREPARATION — Installed explicit canonical paired-template preparation

[Evidence contract](topostitch-periodic.md#w529--install-explicit-paired-template-preparation-and-cold-inspection) at [W529](https://github.com/vecchioni-lab/NASolve/commit/d7b7fcf09d8f41abe3980706fbbf438597084942).
Actual installed command reproduces saved899/3T18 candidates byte for byte;158/948 changed atoms.358 focused tests pass/1 existing skip;50 API/documentation checks pass.413 installed payloads verified;24 frozen artifact files unchanged after relocated inspection with original-root reads denied.Independent6 historical semantic negatives remain refused.
**Limit:** Preparation only from reviewed canonical windows; no native job, routing inference, general self-image incidence, modified chemistry, graph admission, diffraction or adoption. Focused/installed qualification is distinct from the exact combined full gate. Failed/interrupted development-profile evidence is retained separately.

<a id="e_repaired_ordinary_static_intake"></a>
### E_REPAIRED_ORDINARY_STATIC_INTAKE — Static ordinary receiving and preserved observations

[Evidence contract](topostitch-periodic.md#w530--bind-repaired-models-for-ordinary-refinement-intake) at [W530](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
3T18 lossless full exclusion snapshot and source-order native read admit static planning of 102 sticky terms; 8 controls. 899 retained model binds 1,881 work/88 original test observations with exact rows/flags; existing rebind/native compiler preserves 51 local terms. Independent endpoint reconstruction passes.
**Limit:** No live counted-worker admission, ordinary parent, optimization, diffraction/Free score or adoption. 899 complete pair/stack policy and 3T18 original-data representation remain open.

<a id="e_899_matched_native"></a>
### E_899_MATCHED_NATIVE — Refine the 899 paired end in a complete physical context

[Evidence contract](topostitch-periodic.md#w531--refine-the-899-paired-end-in-a-complete-physical-context) at [W531](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
Matched one-cycle XYZ returns retain all 1,881 work/88 original test reflections and 119 links. Prepared sticky contacts remain 2.819–2.919 Å versus 4.279–8.361 Å from the original MR start; RW/RF .5419/.4735 versus .5383/.4884. Complete 538 background and 51 local terms admitted.
**Limit:** Prepared return retains one outside F21 phosphate/three severe angles. Direct native external-source control, not fabricated ordinary ancestry, independent model selection or deposition.

<a id="e_899_phosphate_recovery"></a>
### E_899_PHOSPHATE_RECOVERY — Repair the surviving 899 phosphate cage

[Evidence contract](topostitch-periodic.md#w532--repair-the-surviving-899-phosphate-cage) at [W532](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
Two same-site source-qualified OP replacements plus one masked Phenix cycle recover F21 while 2,542 held atoms/all paired geometry stay exact. Twenty movers, maximum 0.692 Å; zero native covalent bond/angle outliers, all 119 P enclosed.
**Limit:** Geometry-only local result: no R value inheritance. Native widths and independent population intervals remain distinct; full-model REVIEW.

<a id="e_899_phosphate_diffraction"></a>
### E_899_PHOSPHATE_DIFFRACTION — Test the phosphate repair through matched diffraction

[Evidence contract](topostitch-periodic.md#w533--test-the-phosphate-repair-through-matched-diffraction) at [W533](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
The corrected continuation retains zero native bond/angle outliers and 119 enclosed P, bridge 103.90°, sticky 2.873–3.121 Å; uncorrected retains one outside cage/three severe angles. RW/RF .5386/.4689 versus .5398/.4717 on identical 1,881/88 rows; 147 native evidence files cold-reopen.
**Limit:** Small R differences do not select a model. Supplied-ASU Probe 12.03/48 remains; other ends, high global R, ordinary prepared-root and complete recipe/adoption remain open.

<a id="e_dec11_3t18_complete_force_limits"></a>
### E_DEC11_3T18_COMPLETE_FORCE_LIMITS — Complete 3T18 forces, coherent work and rigid-pair limits

[Evidence contract](topostitch-periodic.md#dec11--complete-3t18-forces-and-retain-the-paired-motion-limits) at [W533](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
Rowan v15 admits 96,425 terms including 102 sticky terms and 39,048 exclusion images; eight small work-coupled steps retain covalent geometry. A separate rigid D19/G1 candidate shortens one contact 3.989→3.582 Å but raises the complete physical target .174823→.175697; work is effectively tied.
**Limit:** Separate Rowan-owned source/installed/full gates and scientific diagnostics; no ordinary Rwork/Rfree, six long-pair whole-model resolution or adoption. Physical P1/P63 ordinary representation remains open.

<a id="e_899_second_construction"></a>
### E_899_SECOND_CONSTRUCTION — Transfer installed paired construction to the second 899 interface

[Evidence contract](topostitch-periodic.md#w534--transfer-installed-paired-construction-to-a-second-interface) at [W534](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
Installed W529 produces a sequence-correct six-pair 2↔3 window: contacts 9.842–18.522 → 2.792–2.893 Å, 158 changed / 2,404 held records, first interface exact.
**Limit:** The 15.260 Å original-source motion is report-only; five outside cages and 33 unique raw short contacts require separate recovery. No new routing or source acceptance.

<a id="e_899_second_recovery"></a>
### E_899_SECOND_RECOVERY — Retain second-interface backbone recovery and its invariant limits

[Evidence contract](topostitch-periodic.md#w535--recover-the-second-backbone-and-retain-the-refusal) at [W535](https://github.com/vecchioni-lab/NASolve/commit/eba841118e965ac7c89717368c0a5a37db7a98d8).
One native cycle with 114 movers preserves 2,448 held records, both paired interfaces and seven real OH ends. All phosphates enclose P and 35 raw short contacts clear.
**Limit:** CAP_REFUSAL: B1 O5′ moves 5.231 Å versus 3.58 Å. Four fixed glycosidic bonds exceed native targets but lie inside broader NA-Val intervals; 26 native angle outliers and Probe 24.32/97 remain. The prior narrow held-link screen did not cover every attachment.

<a id="e_899_corrected_remr"></a>
### E_899_CORRECTED_REMR — Re-search the corrected 899 shape and retain all ranks

[Evidence contract](topostitch-periodic.md#w536--re-search-the-corrected-899-model-without-changing-its-shape) at [W536](https://github.com/vecchioni-lab/NASolve/commit/22b63c1555b66c31e5f377196383df2046ced543).
One P65 search returns a leading pose only 0.3287 Å from W533 with work .5388→.5372; all four ranks and actual image-network costs retained.
**Limit:** Two interface gaps and three new D/E short contacts remain. No Free score or rank adoption.

<a id="e_899_fixed_scale_diagnosis"></a>
### E_899_FIXED_SCALE_DIAGNOSIS — Separate fixed-model scales from atomic recovery

[Evidence contract](topostitch-periodic.md#w537--separate-fixed-model-scaling-from-atomic-refinement) at [W537](https://github.com/vecchioni-lab/NASolve/commit/22b63c1555b66c31e5f377196383df2046ced543).
At fixed W533 XYZ/B/Q the unsaturated native procedure changes work .5387→.5070 and frozen original-test residual .4685→.4397; independent arithmetic replays exactly.
**Limit:** The alternate tensor saturates; original 88 test flags have prior exposure. This is not a new ordinary Rwork/Rfree, solvent absence or model acceptance.

<a id="e_899_matched_screw_hands"></a>
### E_899_MATCHED_SCREW_HANDS — Compare both screw hands on identical original work

[Evidence contract](topostitch-periodic.md#w538--compare-the-two-screw-hands-on-identical-working-data) at [W538](https://github.com/vecchioni-lab/NASolve/commit/22b63c1555b66c31e5f377196383df2046ced543).
Matched P61 search retains four ranks; leading LLG 51 / work .5530 versus P65 63/.5372. Actual P61 network gaps remain 12–32 Å; conditional fixed-body evidence favors P65.
**Limit:** The autoPROC two-lattice handling and sparse axial evidence remain unresolved. No definitive SG decision, raw reintegration, Free selection or new shape adoption.

<a id="e_899_reference_donor_carry"></a>
### E_899_REFERENCE_DONOR_CARRY — Compare solved donors and the whole repaired-model carry

[Evidence contract](topostitch-periodic.md#w539--compare-solved-donors-and-carry-the-repaired-whole-model) at [W539](https://github.com/vecchioni-lab/NASolve/commit/36394f0a63755a839ab010b4777a39ff891251fa).
Manual donor gives19.9/472; four direct Phenix controls retain original flags/graphs but expose saturated scaling. Whole repaired-model relocation does not improve its matched sibling.
**Limit:** Historical9N .1781/.1917 is a saved record; current8N/terminal chemistry differ. No ordinary root, complete-force continuation or deposition qualification.

<a id="e_899_archived_af_mr"></a>
### E_899_ARCHIVED_AF_MR — Place the archived AF-derived shape on current work

[Evidence contract](topostitch-periodic.md#w540--place-the-archived-af-derived-shape-on-current-working-data) at [W540](https://github.com/vecchioni-lab/NASolve/commit/36394f0a63755a839ab010b4777a39ff891251fa).
One current8N P65 search yields11.2/79; all four ranks and actual networks retained. Primary has97 external short contacts and18.94–20.93Å intended gap.
**Limit:** Original providerCIF is not independently authenticated; source strain remains. No new refinement/Free, rescued network or model adoption.

<a id="e_paired_input_cli"></a>
### E_PAIRED_INPUT_CLI — Scientist-authored paired preparation through installed commands

[Evidence contract](topostitch-paired-inputs.md) at [W541](https://github.com/vecchioni-lab/NASolve/commit/0768766c9c53a89d218e6322dc8e14616f47bb6b).
Unmocked regression fails before the adapter; 87 affected tests pass. All 445 branch package files match. Independent 13-command public export/bind/construct/relocation/refusal audit passes without private generators.
**Limit:** Explicit reviewed canonical inputs only. Synthetic example is arithmetic-only; no automatic partner inference, native recovery, ordinary refinement or scientific acceptance. Interrupted broader sandbox profile and eight green permission replays retained; unified full gate is separate.

<a id="e_unified_cli_release"></a>
### E_UNIFIED_CLI_RELEASE — Qualified unified main with non-agentic CLI paths

[Evidence contract](prepared-source-review.md) at [W542](https://github.com/vecchioni-lab/NASolve/commit/55810696dff2de280d365bcd8565f67557a2464e).
PR33 main has the exact full-tested e8d3 tree: 15847 tests plus 330 subtests, 18 skips; installed442, 448 exact package files and 13 launchable worker policies. Both public CLI journeys, refusals and relocation pass. W533 zero-cycle preflight verifies119 links and records7951 native definitions plus51 image additions.
**Limit:** Explicit reviewed canonical inputs only. Paired preparation and prepared-source review remain separate; no automatic transfer, ordinary external-root refinement dispatch or scientific acceptance. First red synthetic prelaunch timeout and fixture-only correction retained.

<a id="e_work_normalization_899"></a>
### E_WORK_NORMALIZATION_899 — Fixed-coordinate work-only normalization and frozen residual map

[Evidence contract](topostitch-periodic.md#w542--test-working-observation-normalization-at-a-fixed-899-model) at [W542](https://github.com/vecchioni-lab/NASolve/commit/55810696dff2de280d365bcd8565f67557a2464e).
One native slow work-only scale procedure with normalization reproduces prior disabled predictions within4.333e-16 relative; amplitude residual .5070 and squared .3989 unchanged, no cap/underflow or solvent contribution. Independent saved-array replay passes. Frozen1881-work plain Fo-Fc map loads with explicit columns in Coot1.3.3.
**Limit:** No coordinate/B/Q change, test-amplitude read, ordinary Rfree or adoption. Numerical equivalence does not validate shape, anisotropy or solvent absence. Plain model-phased Fo-Fc is distinct from old test-inclusive ML maps; own-map contour sigma is not common normalization. General density-guided repair and full-force broader refinement remain open.

<a id="e_prepared_source_written_child"></a>
### E_PREPARED_SOURCE_WRITTEN_CHILD — Installed prepared-source Phenix execution and portable REVIEW child

[Evidence contract](topostitch-periodic.md#w543--return-a-prepared-model-to-phenix-through-the-installed-cli) at [W543](https://github.com/vecchioni-lab/NASolve/commit/fb2757626f126e05596e4c21e4a98a0b8e44afb9).
One installed bounded XYZ cycle returns REVIEW with native Rwork/Rfree .5361/.4679; 119 links, 7,951 native definitions, 51 additions and 1,881/88 original observations retained. All 49 prior files unchanged; 111 archive members and relocated cold CLI inspection verify. Independent coordinate audit retains repaired F21 and the first interface. Saved source/child ML density uses the same physical window. Exact-candidate full suite passes 15,853 tests plus 330 subtests, 18 skips; installed 448-file/13-worker checks and command/refusal/relocation path pass.
**Limit:** Software qualification does not confer scientific acceptance. No ordinary PostMR ancestry, automatic paired transfer, broader ADP/weight policy or deposition acceptance. Two interfaces remain open; no new full bond/angle or Probe audit. ML display includes 88 test rows/model phases and separate own-map sigma; browser interaction unverified due local-file policy.

<a id="e_density_path_phase_control"></a>
### E_DENSITY_PATH_PHASE_CONTROL — Private working-data density-path and omission diagnostic

[Evidence contract](topostitch-periodic.md#w544--test-density-support-before-reconstructing-a-phosphate-path) at [W544](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
All 119 source P sites and exact Fourier controls retain broad/phase-dependent support. A2-A4 regional omission and matched elemental-P addbacks do not localize a site. F3 retains a forward cue: +0.5 A leads full/omit Fo and full signed curve means, while omit signed curve mean leads at source and omitted-map midpoints lead at +1 A. All 13 primary and five secondary curves, original work membership and independent saved-array checks are retained. Three private 3D views and the report are published locally.
**Limit:** No atomic coordinates, topology, force policy or refinement changed; no new Rfree or phosphorus identity established. Working-data-informed selection and historical test exposure remain explicit. Model-derived phases, endpoint assumptions and map-dependent rankings limit inference; browser interaction remains unverified. Private arithmetic is not a released detector. The proposed complete-atom F3 trial is separate W545.

<a id="e_density_guided_f3_survival"></a>
### E_DENSITY_GUIDED_F3_SURVIVAL — Private complete-atom density-guided hypothesis and matched installed XYZ refinement

[Evidence contract](topostitch-periodic.md#w545--carry-one-density-informed-phosphate-hypothesis-through-refinement) at [W545](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
One +0.5 A F3 hypothesis passed a bounded complete-geometry trial with 27 mobile and 2,535 held atoms, with one independent sugar-angle exception explicitly carried into a fresh released prepared-source XYZ child. F3 retains +0.2851 A along the direction and 0.2604 A orthogonal; the F2 angle clears to 115.1 degrees. Both final children have zero frozen native covalent outliers above four widths and zero independent interval exceptions. W545 Rwork/Rfree .5364/.4671 vs W543 .5361/.4679 is small and mixed. All four old-map curve/point readbacks favor W545 over W543 conditionally. Two fixed-map viewers and the local report are sealed.
**Limit:** No adopted model or global R recovery. One new local hydrogen clash remains among 40 vs 41 ASU overlaps; weak end networks persist. Saved maps retain W533 phases and informed proposal selection. Earlier test exposure remains; no new independent validation. Private local construction is not a released density optimizer; prepared-source execution is distinct from ordinary PostMR ancestry. Browser interaction unverified.

<a id="e_899_donor_shape"></a>
### E_899_DONOR_SHAPE — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W546](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
At fixed isotropic B the matched released Phenix XYZ results are 0.3784/0.3565 for the direct transfer, 0.5319/0.4762 for 18 sugar landmarks and 0.5361/0.4679 for the unchanged repair. The full shape advantage persists across all six working shells. All 119 real joins, 378 checked sugar signs and seven 5′ hydroxyls survive.
**Limit:** Direct retains incomplete sticky interfaces and 66 supplied-ASU Probe overlaps. Both models are exploratory prepared-source children. The 88 original test reflections have earlier exposure.

<a id="e_899_directional_scale"></a>
### E_899_DIRECTIONAL_SCALE — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W547](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
Nine work-trained forecasts were fixed before scoring the original test reflections. Basal/axial scaling gives direct 0.3518/0.3205, sparse 0.5050/0.4514 and unchanged 0.5084/0.4423. Adding solvent gives direct 0.3464/0.3261.
**Limit:** These are fixed-coordinate amplitude residuals with a work-trained scalar. All axial-only basal parameters reached zero, and all solvent fits hit two upper bounds. The original test set is historical.

<a id="e_899_donor_four_groups"></a>
### E_899_DONOR_FOUR_GROUPS — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W548](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
With identical 1,881 work inputs, P6₅ gave TFZ 19.9/LLG 472 and no short external contacts. P6₁ gave 12.9/232, 79 unique external contacts below 2.2 Å and a closest distance of 0.440 Å. P6₃ and P6 gave no written placement.
**Limit:** The matched subset excludes the same ten original measured axial absences in each setting. The second lattice orientation and raw detector evidence remain processing questions.

<a id="e_899_twin_work"></a>
### E_899_TWIN_WORK — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W549](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
Five held-work splits by symmetry and twin orbits favor a small conditional mixture under k,h,−l. At fitted fraction 0.0383 on full work, pooled work-fold amplitude R shifts 0.3531 to 0.3484. Larger fixed fractions worsen the squared objective.
**Limit:** The intensity-only estimates disagree, and the 28.5° orientation is not linked to this exact reciprocal operation. The work-calibrated mixture is model dependent.

<a id="e_899_two_seam_graft"></a>
### E_899_TWO_SEAM_GRAFT — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W550](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
A single four-residue graft and 40-atom geometry cycle retain all five desired contacts at 2.87–3.12 Å. The A seam recovers. The F3 O5′–C5′ bond remains 4.76 standard deviations above target and three F-side angles exceed four widths. Geometry review stopped progression to diffraction.
**Limit:** The fixed-base 40-atom scope leaves a 12.35° F2/F3 stacking tilt. Coupled base/sugar movement is a separate prospective experiment. No W550 work score or XYZ refinement was performed.

<a id="e_899_disorder_groups"></a>
### E_899_DISORDER_GROUPS — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W551](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
Across held working rows, direct common/arm/chemical partitions give amplitude R 0.3531/0.3527/0.3496, with a small conditional amplitude benefit for base/sugar/phosphate groups.
**Limit:** The squared-error difference for the chemical grouping includes zero. Observed working rows informed the coordinates, basal estimates reach bounds, and these are calculated effective group coefficients.

<a id="e_899_rigid_translation"></a>
### E_899_RIGID_TRANSLATION — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W552](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
The best basal translation has magnitude 0.0556 Å. Pooled held-work amplitude R shifts 0.3531 to 0.3524. The conditional intervals for both amplitude and squared residual changes include zero.
**Limit:** The model and orientation were fixed, and the search was restricted to ±2 Å along both basal axes. Translation along the polar axis changes the origin-dependent phase.

<a id="e_899_collective_bend"></a>
### E_899_COLLECTIVE_BEND — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W553](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
Seven frozen whole-nucleotide deformations were evaluated. The original direct model led on all work. Five-fold selection slightly worsened pooled amplitude R from 0.3531 to 0.3539. All nonzero states damaged covalent joins.
**Limit:** Only one observed deformation axis was tested. Each nucleotide was held internally rigid. The prospective continuation criteria were unmet.

<a id="e_899_fixed_anisou_xyz"></a>
### E_899_FIXED_ANISOU_XYZ — Private 899-8N structural experiment

[Evidence contract](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) at [W554](https://github.com/vecchioni-lab/NASolve/commit/1daaeb4bb17741bf1f0c1fbcf9336cceaa944c6a).
One matched Phenix XYZ cycle gave native Rwork/Rfree 0.3361/0.3520 versus 0.3784/0.3565 from the same coordinates with isotropic B. All 2,562 fixed tensors survived native interpretation and writing. The two children differ by 0.119 Å RMS at C1′. The original 119 joins and seven 5′ hydroxyls were preserved.
**Limit:** The effective tensor came from a work-only fit and has a near-zero basal component. The historical 88-test improvement is 0.0045. A/F presents the wrong thymine edge and all three end networks are incomplete. The 0.3205 figure belongs to the separate fixed-coordinate forecast.

<a id="e_899_registered_bend"></a>
### E_899_REGISTERED_BEND — Drawing-derived duplex placement and fixed-site register review

[Evidence contract](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction) at [W555](https://github.com/vecchioni-lab/NASolve/commit/f7737aadfc221944d41bf871d0d8b451e94d6fef).
On 1,881 working reflections the public +35° 8N search placed three arms at TFZ 12.6 and LLG 210. All 48 finite reassignments leave at least one O3′–O5′ span of 34.30 Å or more to displayed precision. The best crossover-only periodic proposal hides three 12–15 Å internal breaks.
**Limit:** The placement is tentative. No supported periodic continuation, connected child or matched post-repair diffraction comparison exists for this rank. The two-window example checks construction only.

<a id="e_899_cut_decision"></a>
### E_899_CUT_DECISION — Order, map and native-link controls

[Evidence contract](drawing-to-coot.md#decide-whether-a-phosphate-marks-a-cut) at [W556](https://github.com/vecchioni-lab/NASolve/commit/5f3701fac06826e616073efd0d6a766146cd6f41).
The G10 recut can preserve all bases and six crossovers. The 332 historical recut left one of 159 intended native bonds absent. The 7U3O and 9ZYW working maps detected six of six and zero of six added sticky phosphates at −3σ. Both 7U3O bands gave lower native Rfree for the wrong +2 register.
**Limit:** An occupied-site screen alone cannot assign a break. The ordered oligo lacks a direct historical mount record. The automatic full cyclic repartition and the B08 rigid comparison remain separate proposals.

<a id="e_899_sticky_end_check"></a>
### E_899_STICKY_END_CHECK — Matched three-cycle end restraints and Coot review

[Evidence contract](drawing-to-coot.md#check-the-ends-before-deposition) at [W557](https://github.com/vecchioni-lab/NASolve/commit/41ef0df7e786c05b386a6e818cc4fb9ecb909c1c).
The donor-informed G10 inspection model retained all 119 physical joins. Against the matched three-cycle control, 14 distances and six shared planes increased in-range contacts from four to five. No complete two-base interface survived the full distance test. Coot 1.3.3 displayed 22 stops with 60 Å map and symmetry radii.
**Limit:** The predicted A1/F2 hydrogen collision and G18 phosphate angle require review. The earlier inspection parent stands. The comparison used previously inspected test rows. It confers no deposition approval.

<a id="e_physical_layout_replay"></a>
### E_PHYSICAL_LAYOUT_REPLAY — Installed campaign and native bond-table replay

[Evidence contract](drawing-to-coot.md#start-from-a-transcribed-design) at [W558](https://github.com/vecchioni-lab/NASolve/commit/0fcded27e86873715fc525e2501216b2adc9e785).
The slide 30 Megasym layout reopened after relocation with physical centre D. Coot 1.3.3 made three 42-nt bodies. The separate whole model and the three parts verified against 4,917 original working rows with 250 tests withheld. Seven saved bond checks distinguished a verified G19 backbone from a missing 332 linkage and other review states.
**Limit:** The installed campaign stopped before new searches. Earlier Megasym work-only files lack the original selection record required for reuse. A confirmed bond table alone cannot establish a correct placement or end network.

<a id="e_899_anti_edge"></a>
### E_899_ANTI_EDGE — Same-image 899 inspection on three models

[Evidence contract](drawing-to-coot.md#check-the-ends-before-deposition) at [W559](https://github.com/vecchioni-lab/NASolve/commit/0fcded27e86873715fc525e2501216b2adc9e785).
At the A1 thymine and F2 adenine interface both bases are already anti. A diagnostic 180° F2 turn on model 004 raised the nine-atom mean main-map sample from 1.50 to 2.71 σ yet put O4 and N1 just 1.079 Å apart. Signed density near O4′ reached +3.47 σ, compared with +1.55 σ at the oxygen.
**Limit:** The parent and comparison maps contain historical test coefficients. Neither a nearby feature nor a change in mean density establishes a new sugar pose. Keep 004 for inspection. The integrated command makes no repair decision.

<a id="e_fixed_slots_cyclic_replay"></a>
### E_FIXED_SLOTS_CYCLIC_REPLAY — Installed explicit and campaign comparison, offline display and checked writer

[Evidence contract](drawing-to-coot.md#compare-the-three-assignments-before-a-recut) at [W560](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708).
The comparison traces both rails, every junction and end, protected addresses and the physical centre cut. Two intact 899 ranks gained comparisons without changing either earlier decision. All 24 control comparisons agreed with independently mapped occurrences. Three explicit G19 choices reproduced their previous coordinates. The writer refused a protected change, a modified table and the unavailable 9ZYW choice before writing.
**Limit:** A whole model is required. Both shifted G19 seeds have severe carbon attachments and internal overlaps. The comparison neither redistributes unequal rails nor authorizes a new physical face, phasing or adoption.

<a id="e_899_bent_paired_interiors"></a>
### E_899_BENT_PAIRED_INTERIORS — Retrospective crystal-frame comparison of the public +35° placement with the reviewed 8N coordinates

[Evidence contract](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction) at [W561](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708).
One common polar origin and one proper image per duplex support 31 of 57 pairs within 3 Å at both C1′ sites. Rail and glycosidic directions agree within 23° on those pairs. Requiring full sugar frames within 30° leaves 12. Of the 62 matched sites, 50 change base.
**Limit:** Only one crossover has both sites in the larger set. No connected repair or density qualification follows. The reference and selected windows were exposed, so a blind search must derive its guides independently.

<a id="e_899_hand_valence"></a>
### E_899_HAND_VALENCE — Four native coordinate and graph readbacks, explicit image contacts and within-residue geometry

[Evidence contract](drawing-to-coot.md#distinguish-the-hand-edit-from-the-half-turn) at [W562](https://github.com/vecchioni-lab/NASolve/commit/c1c5d25e86433e5e4e90dbc96541c988130dd708).
All four refined returns retained 119 directed links. The Coot edit reached 4 of 5 distances in range with standard weights and 5 of 5 after tightening A/F. The half-turn control left the edge directions reversed. A paired-template guide also disturbed the inward pair.
**Limit:** Two A1 sugar–base angles exceed five dictionary widths on the tighter return. B/C and D/E remain open. The four-model reader used no maps or score to choose a model. Keep 004 and the failed controls. No automatic sticky-end reconstruction or deposition decision.

<a id="e_checked_seed_junctions"></a>
### E_CHECKED_SEED_JUNCTIONS — Installed strand viewer and read-only seed inspection

[Evidence contract](drawing-to-coot.md#compare-the-three-assignments-before-a-recut) at [W563](https://github.com/vecchioni-lab/NASolve/commit/0bc979e71cd2b729ab0260481cd77b734f2cb88c).
In 899-8N model 004, each proposed turn moves two of the three junctions. Both strand crossings stay at D–F for 120° and B–D for 240°. The browser replay checked 264 endpoint selections across eight views at two widths. All three 9N G19 assignments reopened on a relocated copy. The reader matched the independent junction and crystal measurements and refused the wrong sibling, a protected choice and modified evidence.
**Limit:** Grouping requires opposite crossings on each of the three arm pairs. The JSON counts refer to directed links. A successful inspection grants no chemical acceptance. Both shifted G19 seeds have severely distorted attachments and all three assignments have open crystal contacts.

<a id="e_899_a1_linker_limit"></a>
### E_899_A1_LINKER_LIMIT — Two matched geometry-only tests from the same tightly restrained Coot edit

[Evidence contract](drawing-to-coot.md#distinguish-the-hand-edit-from-the-half-turn) at [W564](https://github.com/vecchioni-lab/NASolve/commit/0bc979e71cd2b729ab0260481cd77b734f2cb88c).
Moving A1 alone reduced its two extreme angles but left one above four dictionary widths. Allowing five more atoms on the A2 linkage cleared all native bond and angle deviations above four widths, preserving the five A/F distances and 119 links. A2 P moved 1.998 Å and two new modeled hydrogen clashes appeared.
**Limit:** Both minimizations hit the iteration cap. No new diffraction evidence supports the shifted phosphate. Keep the pairing hypothesis and treat the strain locally. Preserve 004 as the inspection reference.

<a id="e_private_donor_resume"></a>
### E_PRIVATE_DONOR_RESUME — Eight installed drawing campaign calls with a shared registry and no new searches

[Evidence contract](pre-mr-models.md#consider-a-reviewed-model-from-another-crystal) at [W565](https://github.com/vecchioni-lab/NASolve/commit/e5c26c9d076333ba1fc829d396c9221f615f52b3).
Two copies of the same completed study preserved 281 files each. Plain resumes repeated the on or off choice. The off calls gave no suggestions and no observed private file access. Restoring participation reproduced both original suggestions byte for byte.
**Limit:** Selected Python events were monitored. Both recipients stayed on hold. The 3T17 donor suggests a review of the 899 strands and junctions. No rethreading, new placement, contact qualification or independent crystal transfer was attempted.

<a id="e_p1_register_exercise"></a>
### E_P1_REGISTER_EXERCISE — Installed public register replay, independent P1 sums and offline viewer

[Evidence contract](p1-register-walkthrough.md#follow-the-lowest-reading) at [W566](https://github.com/vecchioni-lab/NASolve/commit/481053315196eeb1ad400723f6552bf07f367458).
The direct sum ranks centre M115 first in 7U3O at −9.42σ. The 120° start there retains the phosphate and moves P by 0.227 Å. The reading refers to the original position. In 9ZYW, E20 leads at −1.90σ despite zero flags. All 239 atom ranks reproduced from the original coefficients. Both 0° seeds reopen with 119 joins. Moving 7U3O preserved 33 files. The 9ZYW 120° request refused four unavailable slots without writing a seed.
**Limit:** Both models and maps come from the deposits, including test coefficients. Two 9ZYW pair slots are explicit hypotheses. This checks the public commands and signed map arithmetic. Molecular replacement, new refinement, unequal-arm rebuilding and an independent choice of register remain open.

<a id="e_a2t7_centre_register"></a>
### E_A2T7_CENTRE_REGISTER — Three matched Phenix returns, direct map sums and installed local density comparison

[Evidence contract](a2t7-centre-register.md#results-on-the-original-measurements) at [W567](https://github.com/vecchioni-lab/NASolve/commit/5d19f1b96ac3d0c81a4fd87acb7936f81c2e5d25).
7U3O physical M115 is the lowest of 120 occupied P sites in the deposit and all three new full-resolution maps. It stays lowest using 8,339 shared working coefficients. At 120° the same site becomes M1 A, retains P and moves 1.344 Å. The signed value changes from −9.35σ in the 0° refit to −8.33σ. The three final writers each retain 119 bonds and all sugar signs. The 120° model has the lowest new Rfree (.2742 vs .2825 at 0° and .2812 at 240°). Weighted test error on the original intensities favours 0°. The installed command generates a separate offline density viewer that also replays the quiet 9ZYW control.
**Limit:** The deposit, prior refinements and historical test set were exposed. Both paired 95% intervals include zero. The published Rfree was .2561 on different working support. These refinements used local scientific runners. The installed tool reads returned models and their own maps. An independent intact-body trial, terminal chemistry test and unequal-arm rebuild remain open.

<a id="e_birch_arm_advice"></a>
### E_BIRCH_ARM_ADVICE — Installed Birch arm comparison and two held drawing campaign recipients

[Evidence contract](pre-mr-models.md#compare-a-donor-and-recipient) at [W568](https://github.com/vecchioni-lab/NASolve/commit/384583cd3725f157999595aeff82124a87b29032).
3T17 and 3T18 each have 31 nt per arm with different paired tracts (6/17/6 and 5/18/6). The apparent angle ordering of 3T16 and 3T18 reverses between three- and seven-pair windows. The P1 references 7U3O and 9ZYW compare 21/21/21 with 20/21/22 nt. The installed review reproduced the two 899 recipient comparisons on resume.
**Limit:** The shortlist is advisory. Counts alone cannot establish packing or chemical continuity. The private campaign check retained earlier searches and made no transfer, placement or refinement. The separate installed checks by Hazel and Rowan used bde2f823 before the final display changes.

<a id="e_3t18_borrowed_arm_repeat"></a>
### E_3T18_BORROWED_ARM_REPEAT — Matched 3T18 repeat searches with a measured local bend, one withheld shape and a separate retrospective check

[Evidence contract](pre-mr-models.md#compare-two-repeat-searches) at [W569](https://github.com/vecchioni-lab/NASolve/commit/0ab636d0eae5d51773315ac7a8594df9a6092125).
The 3T17 shape compressed the 3T18 B15 to B16 bond to 1.131 Å and stopped before search. With the same 1,909 working amplitudes the 3T16 bend raised rank-one LLG from 89 to 108. The longest required O3′–P step fell from 28.05 to 15.01 Å. Short interarm contacts between paired sites fell from 18 to 3. Those touching a tip rose from 9 to 141. Across all ranks, the shortest maximum was 10.68 Å straight and 11.94 Å bent.
**Limit:** All 16 assignments leave both strand crossings open at all three junctions. Every one requires over 4 Å of carbon motion somewhere even if the phosphate is rebuilt. No refinement, selection or adoption followed. The subsequent 8SJS comparison used a familiar reference after freezing the placements. The separate December 8 bends and backbone repairs used a different starting arm.

<a id="e_3t18_flanks_and_tips"></a>
### E_3T18_FLANKS_AND_TIPS — Test separate tip motion and coupled arm bends on the two 3T18 placements

[Evidence contract](pre-mr-models.md#review-a-placed-repeat-after-editing) at [W570](https://github.com/vecchioni-lab/NASolve/commit/53bb6c1f7f046891d57359292cbedd023015ea16).
On 3T18 with the 3T16 shape, tip movement alone reduced short contacts within the molecule from 150 to 48 with no change in junction gaps. Moving flanks and tips shortened the longest crossing from 15.01 to 6.38 Å. Of the 173 other steps, 18 initially and 158 afterwards missed at least one DNA interval.
**Limit:** Each of three junctions still has two open strand crossings. The continuous bounds exclude closure across the tested uniform turns even with the overall movement cap removed. They leave more local changes open. No density test followed. The installed reader verifies the parent and measures supplied edits. It cannot reconstruct how they were made.

<a id="e_3t18_fixed_c1_reach"></a>
### E_3T18_FIXED_C1_REACH — Test a proposed local repair allowance with the C1′ positions fixed

[Evidence contract](pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held) at [W571](https://github.com/vecchioni-lab/NASolve/commit/77e2c3e93926122bda3bd69505630562b3032eda).
On the joint 3T18 edit A8 C1′ to A9 O5′ is 8.67152 Å. Eight DNA intervals bound the covalent span at 6.62443 Å. Even allowing a new phosphate, O5′ must move over 2.046 Å. The other two outer links are symmetry copies. All ten models exclude a 2 Å cleanup with C1′ held under these assumptions.
**Limit:** This is a necessary condition relative to each supplied model. It does not settle a 20 Å limit from the original placement, the effect of releasing C1′ or the feasibility of longer reaches. It confers no chemical clearance.

<a id="e_3t18_native_recognition"></a>
### E_3T18_NATIVE_RECOGNITION — Count intended and false neighbours in a stationary two-molecule 3T18 cell

[Evidence contract](pre-mr-models.md#which-strain-would-a-fixed-model-retain) at [W572](https://github.com/vecchioni-lab/NASolve/commit/77e2c3e93926122bda3bd69505630562b3032eda).
For the joint edit Phenix 2.2.1-6174 recognized 346 of 358 directed links at 3 Å. The input-specific 6.39 Å reading recovered the missing 12, their 48 angles and 36 torsions. All 12 false axial neighbours retained direct repulsion. Every held pyrimidine C1′–N1 was over six native widths, including the central anchors.
**Limit:** A private interpretation check held the coordinates fixed. Recognition did not close the gaps. The larger cutoff is specific to these coordinates. Neither reading exercised a translated nonbonded term. The longer bonds fall inside the broader population intervals.

<a id="e_3t18_native_covalent"></a>
### E_3T18_NATIVE_COVALENT — Separate inherited fixed strain from new bond and angle deviations

[Evidence contract](pre-mr-models.md#which-strain-would-a-fixed-model-retain) at [W573](https://github.com/vecchioni-lab/NASolve/commit/77e2c3e93926122bda3bd69505630562b3032eda).
A private readback reproduced the unnormalized Phenix sums across 8,500 bonds and 13,094 angles. All 186 fixed pyrimidine C1′–N1 deviations predated the bend. Evaluating the same targets on the placement and edit found 244 new bond and 504 new angle deviations beyond four widths, all on noncrossing steps. Eighteen angle deviations cleared.
**Limit:** All active bond and angle images were identity. A general native gate still needs a measured nonidentity case. Only the edited coordinates had this native interpretation. Reclassifying movable atoms changes no coordinates. No refinement or adoption followed.

<a id="e_3t18_stitch_start"></a>
### E_3T18_STITCH_START — Test a 6.5 Å starting gap and recheck the written 3T18 backbone

[Evidence contract](pre-mr-models.md#which-gaps-are-worth-trying) at [W574](https://github.com/vecchioni-lab/NASolve/commit/ac4eea4cd19c797e7eef3457ffbde33d11f244c0).
Installed repeat and Birch reviews screen initial O3′–P spans, routine through 4 Å and caution up to the configurable 6.5 Å maximum. On the two physical 3T18 molecules, the ordinary starting graph missed twelve intended crossings. One private Phenix 2.2.1-6174 geometry cycle held base atoms and released sugars including C1′. The actual file reopened at 3 Å with 358 intended links, 1,432 angles, 1,074 torsions and correct exclusions. No screened interresidue contact remained below 2.2 Å.
**Limit:** Rejected before AutoRefine. All twelve crossings retained the opposite named oxygen order relative to the matched drawing. Six terminal O3′ atoms exceeded the 20 Å displacement limit, reaching 20.439 Å. Of 42 bonds and 108 angles beyond four native widths, 138 are on the crossing residues and twelve on their next centre residues. No projection, map comparison, diffraction scoring or adoption. The public inspection does not fit coordinates.

<a id="e_operator_handoff"></a>
### E_OPERATOR_HANDOFF — Follow a placed arm, a strand assignment and a written bond table through the installed tools

[Evidence contract](README.md#find-a-command-offline) at [W575](https://github.com/vecchioni-lab/NASolve/commit/c4c1487acc914131261e076cff409895d2fb4d45).
The installed guide connects eight tasks to 95 examples. Preparing a 62-site repeat of the 186-site 3T18 design reproduced all 18 straight and bent input files. Four written ranks and two generators each led to 173/179 intended steps in range. Both 899 whole ranks retained crystal-contact holds. Reopening a saved 120° G19 assignment reproduced all seven bridges and their attachment warnings. Six standalone bond checks matched the original reports. A registered historical refinement exposed 81 final rows and lacked a verified preflight.
**Limit:** No placement or strand assignment was selected. The repeated design was checked as a standalone preparation. A positive full-size drawing batch, a complete independent solve through refinement and the final main checks remain open. No new native run or Free assessment.

<a id="e_campaign_repeat"></a>
### E_CAMPAIGN_REPEAT — Prepare one threefold repeat from the saved campaign with the original working reflections

[Evidence contract](pre-mr-models.md#prepare-one-repeat-from-a-saved-search) at [W576](https://github.com/vecchioni-lab/NASolve/commit/d04084982d119236b77652a3cae611b28acdbc62).
The first real positive 3T18 drawing batch built three unplaced duplexes with Coot 1.3.3. An explicit one-arm preparation from the moved campaign reproduced all eight manual files with 62 of 186 sites, 1,909 working amplitudes and all 2,008 original flag assignments. Checking the source rejected a changed working bin. A second installation needed only the 14 saved placement files. The campaign still uses three bodies.
**Limit:** The known 8SJS crystal justifies this repeat as a retrospective control. The drawing supplies the G1 opening. The shared deposited site cannot establish the cut. No new placement, refinement, register choice or release.

<a id="e_checkpoint_density"></a>
### E_CHECKPOINT_DENSITY — Follow the DOHU example from a catalogue search to a registered pair on the saved map

[Evidence contract](dohu-walkthrough.md#compare-the-same-sites) at [W577](https://github.com/vecchioni-lab/NASolve/commit/0634bd01b6743bf82ae80a56dd217ccb42f81b1e).
The four published inputs and W catalogue C:G model reached ordinary placement, Coot 1.3.3, ReadySet and one five-cycle Phenix 2.2.1-6174 refinement on d0408498. The installed viewer reopened the original child after relocation. Both models share one map. Independent interpolation checked the 42-atom pair and 124-atom neighbourhood. Rwork/Rfree improved to 0.1417/0.2068 while the OHU sugar angle fell to 84.54°. All 110 files stayed intact.
**Limit:** Known replay. Phaser and both maps saw all 76 measured Free indices. Doctor returned dictionary REVIEW and 82 final rows OBSERVED without a matching preflight. Direct ASU only, shared origin assumed. No unattended approval, independent blind validation, GUI session or coverage of the full standard panel.

<a id="e_checkpoint_ruler"></a>
### E_CHECKPOINT_RULER — Measure a pair and its neighbours on the saved maps

[Evidence contract](dohu-walkthrough.md#compare-the-same-sites) at [W578](https://github.com/vecchioni-lab/NASolve/commit/e6b91618d286f31b8debb0b768d8e189624ab316).
The same ordered picks now measure both written models. The DOHU OHU sugar angle fell from 107.56° to 84.49° on rounded coordinates. The final Phenix table printed 84.54° against 109.86 ± 3°. The pair and six-residue views passed 868 numerical comparisons and 434 final target checks. Both pages reopened after relocation. A separate installed preparation review retained the 899 hold.
**Limit:** Direct displayed atoms only. Final geometry needs a verified child table and an unambiguous within-residue assignment. The private 899 view used an already identified image without adding a geometry table. No mate selection, fitting, approval or change to either run.

<a id="e_prepared_final_pairs"></a>
### E_PREPARED_FINAL_PAIRS — Inspect the written pairs and their crystal images

[Evidence contract](prepared-source-review.md#inspect-the-written-pairs) at [W579](https://github.com/vecchioni-lab/NASolve/commit/81d531b7385ef9a00329f8b0bc666e0e15d67f5e).
The installed reader reopened all six declared 899 pairs with their original image operators. Across 15 distances and 24 angles, deviations from targets were 0.164 Å and 2.023° RMS. All 111 files survived relocation. Changed coordinates and changed native measurements each stopped inspection. The same installation reopened 3T18 and DOHU.
**Limit:** The six measurements by pair are conditional on a saved final capture. The complete covalent geometry table lacks an authenticated writer link in this case. No new fit, inference at other interfaces or approval.

<a id="e_899_willow_checks"></a>
### E_899_WILLOW_CHECKS — Review both 899 placements and test a centre join after a pause

[Evidence contract](register-doctor.md#review-a-paused-campaign) at [W580](https://github.com/vecchioni-lab/NASolve/commit/41a9401498722f253e9d3ff92f02424f2c87b7d1).
On 899-9N the guided four-cycle G19 writer and a paused full-input Phaser writer both permitted the explicit G2 trial. Restoring drawing G18→19 gave 1.607 Å in each. Both passed the local written checks. All 14 intended sticky contacts stayed unchanged on each parent. The closest was 27.49 Å guided and 27.65 Å after automatic placement. The guided local file review confirmed 119/119 joins in both coordinate formats and flagged six unresolved ends, 148 covalent annotations and incomplete entity data.
**Limit:** The mount label does not select a cut. Both geometry trials reached 400 iterations. The ordinary automatic search used all 136 historical test rows. No adoption, new diffraction fit or external validation. Neither placement supports the intended assembly.

<a id="e_register_queue"></a>
### E_REGISTER_QUEUE — Versioned register priorities and inspection

[Evidence contract](duplex-register.md#which-trial-should-i-repair-first) at [W603](https://github.com/vecchioni-lab/NASolve/commit/9a7ae9b106be9fa3aece27238192bae36c49d22c).
Replayed a scored duplex trace after relocation, including both directed steps and the alternative leaders of each local minimum. The local run preserved the earlier correlation-only order as an explicit replay choice.
**Limit:** This orders equal-length three-arm hypotheses. A short distance, a strong correlation and proximity to a supplied prediction cannot establish the correct register. Private controls record the runtime used and remain outside the distribution.

<a id="e_register_teaching"></a>
### E_REGISTER_TEACHING — Installed teaching workflows

[Evidence contract](README.md#find-a-command-offline) at [W610](https://github.com/vecchioni-lab/NASolve/commit/3ba1ea0c31a36d91979be50905169cdd8de1e363).
Ran both installed 899 searches, moved and replayed a scored set, and checked the junction and assignment controls offline. Reopened a relocated P1 seed, verified the unequal-arm refusal and inspected the DOHU refinement on its own map.
**Limit:** The 899 lesson stops before chemical repair. P1 uses deposited coordinates. DOHU is a known refinement example. A new, blinded test must follow a triangle through selection, repair and matched refinement.

<a id="e_register_budget"></a>
### E_REGISTER_BUDGET — Installed scoring and replay

[Evidence contract](duplex-register.md#limit-diffraction-calculations) at [W611](https://github.com/vecchioni-lab/NASolve/commit/2802416e3b775dad26e197302ddee76bf4242c5c).
An optional reach screen kept all labels and ties for the requested registers. On 899-9N it measured three of 18 labels in about seven seconds versus 19 for all 18. On 899-8N it measured three of nine in about six seconds versus ten. Retained correlations agreed. The new order and the existing versions replayed after relocation.
**Limit:** These times cover scoring and construction from a saved placement. Another register can lead on working correlation. The mixed order needs a new family with matched chemical repair before considering a change of default.

<a id="e_declared_birch_sources"></a>
### E_DECLARED_BIRCH_SOURCES — Installed donor selection and campaign replay

[Evidence contract](birch-source-audit.md) at [W612](https://github.com/vecchioni-lab/NASolve/commit/bfa6104171aa318fd4307b59933444bb125e9aea).
An independent oxygen check covered 2,226 physical links. It caught 3T13 despite a 1.601 Å O3′–P distance, leaving two of 18 whole templates eligible. Family exclusions followed borrowed bends through their declared parents. A moved campaign retained both recommendations without another search. Changed source bytes were refused.
**Limit:** This optional whole-source screen cannot infer undisclosed relatives or select the right junction register. Corrected models remain for inspection. Regenerate version 1 draft audits for new work. Replaying completed searches cannot show whether a transfer improves placement.

<a id="e_junction_path_inspection"></a>
### E_JUNCTION_PATH_INSPECTION — Installed trace inspection and cold replay

[Evidence contract](duplex-register.md#does-the-path-close) at [W613](https://github.com/vecchioni-lab/NASolve/commit/82cbd6d83c1fae7f09bbb44d91d3f8caf4f3b686).
The 899 traces gave 52 direct returns on 9N and 55 direct plus 45 screw paths on 8N. Both 8N leaders used a 24.80 Å axial gap. A separate ±1 view measures the six crossings and the other 113 intended steps. Both original closed reports reproduced byte for byte. The expanded reader verified all 456 views after relocation and refused changed inputs. On 8N three screw paths put the longest gap at the proposed opening, leaving a required 15.05 Å step within this search window.
**Limit:** Complete jointly placed ranks only. Geometry with one nearest axial continuation cannot infer independent copy count, validate a nick, resolve polar origins, establish physical closure or justify release to refinement.

<a id="e_projected_sugar_reach"></a>
### E_PROJECTED_SUGAR_REACH — Installed marker projection and retrospective shortlist comparison

[Evidence contract](duplex-register.md#predict-the-reach-of-the-opposite-sugars) at [W614](https://github.com/vecchioni-lab/NASolve/commit/9f6818e5da2e3b4d163b63f6b59522340c24561d).
Across the two 899 ranks there were 456 views per stepping convention. An independent replay checked all 5,472 sugar spans. In a separate comparison of 1,113 archived assignments, three offers per list found four of five historical duplex labels by reach and five with a directional third offer. The latter found only one of three complete junction labels. Revisiting occupied sites without atlas geometry also found all five duplex labels.
**Limit:** Five lists from two previously examined crystals. An offer counts a proposed label. No repair time or prospective success was measured. Separate flanking projections can give similar lengths and widely separated sugar positions. The optional viewer uses a straight guide and never chooses the assignment, closure or nick.

<a id="e_selected_junction_axes"></a>
### E_SELECTED_JUNCTION_AXES — Installed paired step and physical register controls

[Evidence contract](duplex-register.md#step-one-duplex-at-both-junctions) at [W614](https://github.com/vecchioni-lab/NASolve/commit/8c4f968cd3a51d1fc1ae8688a0271ecef799d57e).
Across five reports on two moved 899 examples, 1,077 views reproduced 6,462 directed crossings, including 828 on a returning copy. Moving D on 9N path 5 by one drawing step gave path 4 at zero. The 8N screw remains a geometry alternative. Repeating the switch for D and F worked in either argument order.
**Limit:** Display and verification only. The unequal-arm comparisons used archived placements and separate readers. Neither the step nor a phosphate pattern establishes the opening, the assembly or an automatic ranking rule.

## Deferred extensions, not hidden blockers

- **Canonical rebuilding / missing-residue generation:** After qualified anchor placement (intact duplex or design-defined junction) and an explicit rebuilding case; source-bound sequence/count/paired register and independently qualified construction chemistry remain required.
- **Regional helicity MR-model construction:** After intact-duplex placement and supported backbone repair; canonical, one-free-end profiles first. Reuse pair-frame bending and Cedar/NARestraints, qualify twist convention, transitions, achieved geometry and fixed-end feasibility. See docs/helical-geometry-plan.json planned_model_generation and docs/topostitch-preview.md#regional-helicity-model-building-planned. Planning only; Current source-chemistry and ordinary execution/lifetime integration stay ahead of this feature.
- **Junction hinges and broader modified/RNA/backbone chemistry:** Explicit capability and native tests; fixed junctions and canonical DNA remain the first supported scope.
- **AlphaFold provider integration:** Separate input-provider work; existing predicted coordinates can be benchmark inputs without an AI runtime dependency.
- **Calibrated negative backbone difference-density detection:** W544 provides source-bound 119-P and omission controls, but no calibrated detector or phosphate identity. Retain positive/negative context, phase sensitivity, spatial correlation, occupancy/ADP and processing uncertainty. Known-positive/negative specificity remains required before an automatic trigger.
- **Direct density-guided fitting:** W545 establishes one conditional full-atom construction and partial survival through the released XYZ path, with small mixed R. It does not implement a general map optimizer. A broader proposal must retain full covalent/periodic forces, work-only generation and a frozen matched control, without selecting on repeated Free reads.
- **Broad emergent topology and global reusable recipe promotion:** After bounded explicit cut/repair workflows and independent held-out evidence; do not make these hidden initial release blockers.
- **Symmetry-spanning phosphate angle enforcement:** W68 narrows the gate: existing symmetry-angle kernels pass synthetic/source-native controls, but ordinary input/reconstruction and proxy persistence remain unqualified. Coordinate a complete image-bearing term lifecycle with Cedar, including exclusions and surrounding terms. Preserve P/OP1/OP2 intent; never activate a symmetry bond alone.
- **Maximally fragmented ASU refinement publication stress test (B11 / PUB05):** Revisit after scoped P03 mixed-image output, P04 complete chemistry and P05 restart qualifications; P06 owns final comparative audit. Existing P03/P04/P05 integration gates remain first. See docs/topostitch.md#maximally-fragmented-asu-refinement-stress-test-planned. Planning only; no new run, physical nick choice, thermal-group split or initial-release blocker.

## Reconciliation: reuse what is already delivered

<details><summary>Earlier implementation references</summary>

- b2ae9dc planning: retain the design, but this queue now owns work order; historical Next paragraphs are not another queue.
- 6b1dbbd through 71af8ad: reuse candidate/coordinate/periodic/contact/pairing/registration/discovery/window modules; missing scientific closure is not a reason to rebuild them.
- 149a82a: explicit bend preview and portable replay are delivered; they do not close local chemistry or refinement.
- aae51be and 3ef2fad: density, forward/reverse shape and NARestraints-reuse requirements remain acceptance obligations, not implemented capabilities.
- ce0a1bf: bounded fitting is delivered and native limitations recorded; S04/S05 remain partial.
- Pine construct-registration and live-check contracts retain semantics/test cases; this linked queue owns TopoStitch scheduling, not unrelated Scout or Cedar work.
- Selected atom-image audit 2d7544b adds bounded coordinate evidence without an identity merge; do not reimplement it as a second symmetry finder. Native MR preflight does not close the diffraction repair gate.
- Periodic fit guard 84cb847 consumes the existing selected-image audit. Tighter native controls establish a contact/strain tradeoff, not scientific closure; preserve the original failed angle result.
- Schema-2 extended backbone patch 6fc4898 preserves schema-1 replay; S04/S05 remain partial pending native image-aware closure and matched refinement.
- Post-transform image guard a3e4978 catches source-clear candidates that collide after fitting. Native bond/angle derivative and fixed-base relaxation diagnostics narrow S05 uncertainty without creating another Cedar engine or closing scientific gates.
- Native plane probe 7255bfd reuses Cedar correction and records raw failures. A plausible energy is not derivative qualification; do not repeat C23–C27 diagnosis or create another plane-correction implementation.
- W508: Rebased current documents against sealed W507. W506 remains the validated but unapplied earlier draft. Every earlier evidence entry, numbered update, milestone status, acceptance criterion and dependency is retained; dated Next paragraphs are historical.

</details>

Modeled on Cedar’s separation of completion queue, capability contract and
evidence ledger. No queue edit grants runtime authority, scientific approval
or permission to merge branches.
