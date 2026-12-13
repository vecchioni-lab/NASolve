# Put a reviewed triangle drawing on an assembled model

Use the physical strand order and the original drawing to assign every nucleotide to a duplex, face and slot. Supply the seven author chains explicitly. This is the step between a reviewed NAPrep layout and a fixed-track recut preview.

```bash
nasolve-register-ledger assembled.cif reviewed/layout.json \
  --chain A=P --chain B=Q --chain C=R --chain D=S \
  --chain E=T --chain F=U --chain G=V --output registered
```

Use the author chain IDs in the coordinate file. The example has drawing strands A through G and author chains P through V. For a structure containing several coordinate models, add `--model-number N` here and use the same number for subsequent previews.

The layout folder must contain the `layout.json`, original `drawing.json` and physical `target.txt` written by `nasolve premr layout`. The importer verifies their fingerprints and replays the layout from the original base-pair assignments. It follows the three named duplex axes and the reviewed centre start. Each physical strand must match the written canonical DNA sequence in file order. Author numbering gaps, insertion codes and multi-character mmCIF chain IDs are preserved. Each 5′ O5′ must be present and free of modelled phosphate atoms. Every internal site must contain the incoming P, OP1 and OP2. A model with a terminal phosphate or a site needing explicit conformer selection requires the [reviewed manual ledger](fixed-track-register.md#prepare-a-model-bound-ledger).

The new directory contains `ledger.json` for [register previews](fixed-track-register.md), an `identity-preview.json` with all measured joins and the centre seam, the four input files, and a `manifest.json` with relative paths, SHA-256 fingerprints and the seven observed 5′ and 3′ addresses. It is published after a zero-shift replay reproduces every source base, phosphate and directed connection. The command reads coordinates and writes the assignment. The user supplies the crystal placement and strand-to-chain correspondence. On a symmetric drawing, the manifest carries forward any equivalent starts and numbering choice recorded by NAPrep.

An asymmetric seven-strand test checked all 126 assignments and 119 directed joins against an independently assembled site ledger. On the same physical duplexes, one experimentally ordered centre strand mapped its drawing position 10 to author residue 1 and drawing position 9 to author residue 26. The origin-1 model and its own strand file mapped drawing position 1 to author residue 1. These represent different material declarations on the same tracks.
