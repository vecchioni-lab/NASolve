# Prepare a model for molecular replacement

NASolve's `pre-mr` command prepares an experiment for Phaser. It counts the physical target strands to estimate the scattering in the asymmetric unit. The search can use a whole predicted molecule, one duplex or several independently moving bodies. Each body is searched once, in the specified order. A search packet starts unplaced.

| What do you have? | What to run |
| --- | --- |
| A standard frame and an existing NASolve recipe | Use the ordinary `nasolve automr DATASET` workflow. |
| A drawing for AlphaFold | Use NAPrep to prepare the Server or local AF3 request and import the returned prediction. Supply the checked prediction folder to `pre-mr prepare --naprep-handoff`. |
| A sequence and an experimental pairing design | Use `pre-mr parts` to build a reusable library, then select the intended duplexes with `pre-mr prepare --parts`. |
| A search PDB from a collaborator or a measured scaffold | Supply `--model MODEL.pdb` and `--target-sequences TARGET.txt`. Repeat `--model` only for bodies to place together. |
| Several competing hypotheses | Make a separate packet for each using the same work reflections and complete target. This preserves each candidate and its search order. |

### Make a search packet

Install the NASolve topology extra for Gemmi. NAPrep can run in its own Python environment. Its checked prediction folder contains `nasolve.txt`, the target sequences, the prepared PDB and the original prediction receipt.

```sh
nasolve pre-mr prepare --naprep-handoff PREDICTION_FOLDER --work-mtz work.mtz --out predicted-trial
nasolve pre-mr verify predicted-trial
```

For an explicit input model use the following form.

```sh
nasolve pre-mr prepare --target-sequences target.txt --model duplex.pdb --work-mtz work.mtz --out duplex-trial
nasolve pre-mr verify duplex-trial
(cd duplex-trial && phenix.phaser phaser.eff)
```

Choose a fresh directory for each trial. Both input paths inside the Phaser file and paths in the receipt resolve from that packet. A completed packet has `setup.json`. Interrupted preparations keep any files already written. A new attempt uses a fresh output name. Verification rereads the original construction or prediction record. It checks that the selected axes, strand crossings or AlphaFold design still name the same material, as well as checking coordinate fingerprints, nucleotide counts, reflection inventory and Phaser parameters. A Phaser run writes its output inside its working directory. An independent rerun should start from a fresh packet.

The work MTZ must contain H, K, L and one merged amplitude/sigma pair. The preparer checks those columns, their dataset, the unit cell, the space group and the reflection count. The operator supplies the work-only selection and keeps the original Free-R flags. A table containing only amplitudes cannot establish which rows were withheld. Use `--target-copies` to declare the number of complete targets per asymmetric unit. The default is one. Supplying two search parts requests one placement of each. It does not double the target mass.

### Build separate duplexes

A reviewed layout uses the physical 5′→3′ sequence of each strand, including its nick register. Prepare a chain-labelled NASolve sequence file first. A layout can describe a duplex or a group of arms. Each paired position belongs to one axis strand. Each run lists an ascending interval on one strand and a descending interval on its antiparallel partner. Each unpaired end can extend only its own connected duplex. A gap or mismatch needing new chemical intent is reported.

For two complementary four-base strands A and B, write a JSON card of this form. Replace the hash with the SHA-256 of the exact sequence file and supply the intervals for your design.

```json
{"schema":"nasolve.duplex-layout/1", "target_sha256":"SHA256_OF_TARGET_FILE",
 "physical_five_prime":"hydroxyl", "axes":["A"],
 "pair_runs":[[["A",1,4],["B",4,1]]]}
```

```sh
nasolve pre-mr parts --target-sequences target.txt --layout layout.json --out parts-library
nasolve pre-mr prepare --parts parts-library --body body_001 --work-mtz work.mtz --out one-body-trial
```

Coot builds right-handed canonical B-DNA templates. NASolve assigns the requested heavy atoms to physical residues, keeps sequence positions, and gives every body distinct search-chain labels. Only the true hydroxyl 5′ ends lose their phosphate. At a strand crossing the receiving body retains P, OP1 and OP2. The library records the two bodies and the O3′ and P atoms that must join after placement. Distances between different unplaced bodies carry no structural meaning. Inside each continuous segment the constructor checks for a plausible O3′–P separation. Each source body is reusable across datasets. A prepared search copies only the chosen coordinates, its compact source records and the inputs needed to replay that search.

### Scientific scope and next gates

The alternatives here cover canonical DNA with an explicitly reviewed pairing layout. The native control builds three independent duplexes and the single-body control uses the complete target composition. Construction, independent placement, a physically connected crystal assembly and survival after refinement are four distinct measurements. A useful partial placement can give a starting point for a second search even at modest TFZ. Record the selected placement and inspect work-map support around the missing body. Whole-body crystal images, origin choices, alternative indexing and the physical nick all affect a comparison with a deposited reference.

The previous scaffold, arm-trimming, pairing-register and independent-part prototypes remain pinned at [the NAPrep development checkpoint](https://github.com/kjw378/NAPrep/tree/b683682d518393b1a85de7cc3ed794e9396eb2b6). NASolve now owns their crystallographic successors. The next gates are direct intake of pairing runs from reviewed drawings, measured-frame construction with explicit physical ends, and matched whole-model versus independent-body trials. Pine/Willow receives placed bodies with their transforms for joint contact and register checks. Independent translations and apparently strong scores alone do not establish a connected molecule. A common comparison of both screw hands and all nick registers belongs with MR diagnosis. NAPrep continues to own the experimentally drawn strands, AlphaFold request and verified prediction return.

