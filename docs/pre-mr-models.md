# PreMR prepares a model for molecular replacement

On the [Birch development branch](https://github.com/vecchioni-lab/NASolve/tree/birch), the `nasolve premr` command prepares an experiment for Phaser. It counts the physical target strands to estimate the scattering in the asymmetric unit. The search can use a whole predicted molecule, one duplex or several independently moving bodies. Each body is searched once, in the specified order. A search packet starts unplaced. The earlier command spelling `nasolve pre-mr` remains an alias.

| What do you have? | What to run |
| --- | --- |
| A standard frame and an existing NASolve recipe | Use the ordinary `nasolve automr DATASET` workflow. |
| A drawing for AlphaFold | Use NAPrep to prepare the Server or local AF3 request and import the returned prediction. Supply the checked prediction folder to `premr prepare --naprep-handoff`. |
| A sequence and an experimental pairing design | Read the drawing with `naprep pairs`, compare its strands with `premr layout`, and build a reusable library with `premr parts`. A manually reviewed layout also works. |
| A search PDB from a collaborator or a measured scaffold | Supply `--model MODEL.pdb` and `--target-sequences TARGET.txt`. Repeat `--model` only for bodies to place together. |
| Several competing hypotheses | Make a separate packet for each using the same work reflections and complete target. This preserves each candidate and its search order. |

### Make a search packet

Install Birch in a fresh Python environment for the experimental commands. The topology extra supplies Gemmi.

```sh
python -m pip install 'NASolve[topology] @ git+https://github.com/vecchioni-lab/NASolve.git@birch'
```

NAPrep can run in its own Python environment. Its checked prediction folder contains `nasolve.txt`, the target sequences, the prepared PDB and the original prediction receipt. The drawing-register command ships in [NAPrep 0.3.0](https://github.com/kjw378/NAPrep/releases/tag/v0.3.0).

```sh
nasolve premr prepare --naprep-handoff PREDICTION_FOLDER --work-mtz work.mtz --out predicted-trial
nasolve premr verify predicted-trial
```

For an explicit input model use the following form.

```sh
nasolve premr prepare --target-sequences target.txt --model duplex.pdb --work-mtz work.mtz --out duplex-trial
nasolve premr verify duplex-trial
(cd duplex-trial && phenix.phaser phaser.eff)
```

Choose a fresh directory for each trial. Both input paths inside the Phaser file and paths in the receipt resolve from that packet. A completed packet has `setup.json`. Interrupted preparations keep any files already written. A new attempt uses a fresh output name. Verification rereads the original construction or prediction record. It checks that the selected axes, strand crossings or AlphaFold design still name the same material, as well as checking coordinate fingerprints, nucleotide counts, reflection inventory and Phaser parameters. A Phaser run writes its output inside its working directory. An independent rerun should start from a fresh packet.

The work MTZ must contain H, K, L and one merged amplitude/sigma pair. The preparer checks those columns, their dataset, the unit cell, the space group and the reflection count. The operator supplies the work-only selection and keeps the original Free-R flags. A table containing only amplitudes cannot establish which rows were withheld. Use `--target-copies` to declare the number of complete targets per asymmetric unit. The default is one. Supplying two search parts requests one placement of each. It does not double the target mass.

### Keep alternative Phaser orientations

For a near-symmetric model with distinguishable strand ends, a lower-ranked placement can put the nick on the correct arm. To inspect this possibility, prepare a second packet with the same inputs. In the fresh directory copy `phaser.eff` to `retain-orientations.eff`. Add the following three lines **inside the existing** `phaser.keywords` block of the copy.

```text
topfiles = 4
purge_rnp.enable = False
purge_translation.enable = False
```

Run `phenix.phaser retain-orientations.eff` from that fresh directory and keep the additional parameter file with the resulting models. Phaser can return fewer than four placements. The prepared packet's `verify` command checks the original search recipe. Compare every retained placement under the same reflection and composition choices. A nick-register decision for a new structure still needs evidence from the physical strands and matched refinement.

### Build separate duplexes

#### Read the register from a drawing

NAPrep 0.3.0 can export one drawing's base pairs, including the strand and position of each letter. Supply a separate sequence file in physical 5′→3′ order for the material used in the experiment. Chain IDs follow the NAPrep strand list. Each duplex needs one declared axis strand.

```sh
naprep pairs PROJECT DESIGN DRAWING.pptx --out pairs.json
nasolve premr layout --drawing pairs.json --target-sequences target.txt --axis A --five-prime hydroxyl --out reviewed
nasolve premr parts --target-sequences reviewed/target.txt --layout reviewed/layout.json --out parts-library
```

Repeat `--axis` for additional duplexes. An open drawing strand must match the corresponding physical sequence from its 5′ end. For a closed drawing path, PreMR compares rotations of that strand in its original direction. A unique sequence match sets the position of the physical 5′ end. Repeats can leave multiple positions possible. Supply the one-based drawing position from the experimental design with `--strand-start G=POSITION`. The layout records both the resolved starts and the starts you supplied.

Review an open drawing issue before acknowledging its exact code with `--accept-issue CODE`. An unresolved pair group still needs a corrected drawing or a separately reviewed manual layout. The output contains the original drawing-register bytes, the physical target and the translated pair ranges. After relocation, the library and the Phaser packet each recheck the drawing, the ranges and the strand crossings.

In a seven-strand 8–9–9 control, the drawing reproduced all 57 reviewed pairs. Coot rebuilt the same three 42-nucleotide search bodies and six inter-body strand crossings. A neighboring 8–8–9 drawing also had 57 pairs; its sequence mismatch was caught before construction. In a 17–17–7 control, the target centre strand began at drawing position 41. All 87 physical pairs agreed with the earlier reviewed register. The Coot comparison checks model construction. Diffraction placement and refinement have separate evidence below.

#### Supply a manual register

A reviewed layout uses the physical 5′→3′ sequence of each strand, including its nick register. Prepare a chain-labelled NASolve sequence file first. A layout can describe a duplex or a group of arms. Each paired position belongs to one axis strand. Each run lists an ascending interval on one strand and a descending interval on its antiparallel partner. Each unpaired end can extend only its own connected duplex. A gap or mismatch needing new chemical intent is reported.

For two complementary four-base strands A and B, write a JSON card of this form. Replace the hash with the SHA-256 of the exact sequence file and supply the intervals for your design.

```json
{"schema":"nasolve.duplex-layout/1", "target_sha256":"SHA256_OF_TARGET_FILE",
 "physical_five_prime":"hydroxyl", "axes":["A"],
 "pair_runs":[[["A",1,4],["B",4,1]]]}
```

```sh
nasolve premr parts --target-sequences target.txt --layout layout.json --out parts-library
nasolve premr prepare --parts parts-library --body body_001 --work-mtz work.mtz --out one-body-trial
```

Coot builds right-handed canonical B-DNA templates. NASolve assigns the requested heavy atoms to physical residues, keeps sequence positions, and gives every body distinct search-chain labels. Only the true hydroxyl 5′ ends lose their phosphate. At a strand crossing the receiving body retains P, OP1 and OP2. The library records the two bodies and the O3′ and P atoms that must join after placement. Distances between different unplaced bodies carry no structural meaning. Inside each continuous segment the constructor checks for a plausible O3′–P separation. Each source body is reusable across datasets. A prepared search copies only the chosen coordinates, its compact source records and the inputs needed to replay that search.

### Scientific scope and next gates

The alternatives here cover canonical DNA with an explicitly reviewed pairing layout. The native control builds three independent duplexes and the single-body control uses the complete target composition. Construction, independent placement, a physically connected crystal assembly and survival after refinement are four distinct measurements. A useful partial placement can give a starting point for a second search even at modest TFZ. Record the selected placement and inspect work-map support around the missing body. Whole-body crystal images, origin choices, alternative indexing and the physical nick all affect a comparison with a deposited reference.

The previous scaffold, arm-trimming, pairing-register and independent-part prototypes remain pinned at [the NAPrep development checkpoint](https://github.com/kjw378/NAPrep/tree/b683682d518393b1a85de7cc3ed794e9396eb2b6). NASolve now owns their crystallographic successors. The remaining construction gates are building from a measured frame with explicit physical ends and comparing whole-model and independent-body searches on matched reflections. Pine/Willow receives placed bodies with their transforms for joint contact and register checks. Independent translations and apparently strong scores alone do not establish a connected molecule. A common comparison of both screw hands and all nick registers belongs with MR diagnosis. NAPrep continues to own the experimentally drawn strands, AlphaFold request and verified prediction return.


### Validation and handoff

The drawing-register change passed 43 focused tests and 12 subtests with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests/test_pre_mr*.py tests/test_phaser.py tests/test_release_guide.py`. The smoke profile passed 165 tests and eight subtests. An installed NAPrep 0.3.0 and an installed Birch wheel read the laboratory drawing and ran Coot 1.3.3 on all three duplexes. After the original input directory moved, the installed reader verified the complete search and prepared a new one-body search from the relocated library. The three PDBs, work amplitudes and Phaser control file matched the previous native search inputs byte for byte. The related 8–8–9 drawing with the 8–9–9 strand file was refused at the first mismatched strand.

The December 2026 controls used the tagged NAPrep 0.2.1 wheel, Coot 1.3.3, Phenix 2.2.1-6174 (Phaser 2.9.0) and Gemmi 0.7.5. These were complete molecular-replacement searches. NAPrep prepared both request formats and imported an existing AlphaFold Server return. A second search used a complete PDB previously constructed from a measured neighbour. Both searched the same work amplitudes with byte-identical target sequences and Phaser parameters. On retrospective comparison, a lower-ranked pose from each search matched the labelled sugars in the known crystal. In a different crystal a three-duplex placement scored strongly and failed all six designed backbone joins in the joint image search. Keep alternative placements available for inspection before choosing a register. Diffraction refinement remains a separate test.

The new commands add the versioned layout, parts and search records shown above. Existing AutoMR inputs and checkpoints need no migration. Source code, tests and general operating instructions are in Git. The lab's drawings, fold archive, diffraction files and generated placements stay with the local dataset. An operator can use the experimental measured constructor's complete PDB through the supplied-model route today. Rebuilding one directly inside NASolve is a future step.

On runtime revision `15defebd6f6f319331463973b01c4fd14aac759c`, the following focused checks exercised the public commands and the existing Phaser parameter writer.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests/test_pre_mr*.py tests/test_phaser.py tests/test_release_guide.py
python scripts/run_tests.py smoke
```

The first command passed 31 tests and 12 subtests. The smoke profile passed 165 tests and eight subtests. Separate wheel installation passed the 11 PreMR tests and `pip check`. The installed reader verified one-body, three-body and returned-prediction packets after moving the source folders and all three packets off their original paths. All three duplex PDBs, the work MTZ and the search parameters in the relocated three-body packet matched the files supplied to native Phaser byte for byte.

The full suite also exposed an existing environment difference. With the older installed NARestraints 1.1.3, the unfiltered branch run returned 13,534 passes, 321 passing subtests, two skips, 17 failures and 11 fixture errors. Those same 28 sugar-chemistry and pyrimidine checks reproduced on clean main `bbe2cc60`. With the released NARestraints 1.1.4 wheel, all 28 passed on the Birch branch. The previous unfiltered result on the Cedar runtime integrated into main was recorded at `199f49d8cf971c309cc0fd2051a3da418ff65ec4`.

**Unfiltered run with NARestraints 1.1.4.** The branch runtime passed all 13,562 collected tests that ran and 321 subtests. Two opt-in native modules were skipped. The command was `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src PYTEST_ADDOPTS= OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q -n 8 --dist=loadfile -p no:cacheprovider` in an isolated environment with Gemmi 0.7.5 and pytest-xdist 3.8.0. The scientific controls above separately ran real Coot and Phaser.
