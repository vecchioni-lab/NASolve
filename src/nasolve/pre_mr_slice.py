"""Choose an intact duplex or a protected junction cut in a canonical threefold drawing."""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path

from .automr_input import AutoMRInputError, read_intent, read_sequence_file
from .pre_mr_parts import _SEARCH_CHAINS, _body_text, _xyz, select_parts
from .pre_mr_pose import report_bytes, write_new_outputs
from .pre_mr_repeat import describe_repeat


def _label(site):
    return f"{site[0]}:{site[1]}"


def _physical_site(name, strands):
    chain, sep, text = name.partition(":")
    if (not sep or chain not in strands or not text.isascii() or not text.isdecimal()
            or str(int(text)) != text or not 1 <= int(text) <= len(strands[chain])):
        raise ValueError(f"Use a site on a physical target strand (CHAIN:POSITION). Unknown site {name!r}.")
    return chain, int(text)


def _protection(card, extra, strands):
    sites = defaultdict(set)
    digest = None
    sulfur_digest = None
    if card is not None:
        try:
            intent = read_intent(card)
        except AutoMRInputError as exc:
            raise ValueError(str(exc)) from exc
        if intent.sequences and intent.sequences != strands:
            raise ValueError("The mutation card sequences disagree with the physical drawing strands.")
        if intent.sequence_file is not None:
            from .automr_input import _resolve_relative_input
            path = _resolve_relative_input(card.resolve().parent, intent.sequence_file, "Sequence")
            if read_sequence_file(path) != strands:
                raise ValueError("The mutation card's sequence file disagrees with the physical drawing strands.")
        if intent.mirror:
            raise ValueError("This canonical D-DNA constructor cannot supply the requested mirrored frame.")
        if intent.pair or intent.force:
            raise ValueError("A generic pair mutation has no physical site. Supply explicit protected sites.")
        for key, component in intent.mutations.items():
            sites[_physical_site(key, strands)].add(f"mutation {component}")
        for key, mode in intent.backbone_sites.items():
            if mode != "standard":
                sites[_physical_site(key, strands)].add(f"backbone {mode}")
        for key in intent.allow_op3_sites:
            sites[_physical_site(key, strands)].add("declared terminal phosphate")
        if intent.phosphorothioate_recipe is not None:
            import json
            from .phosphorothioate_recipe import resolve_phosphorothioate_recipe

            recipe = resolve_phosphorothioate_recipe(
                card.resolve().parent, intent.phosphorothioate_recipe, intent.mutations,
                intent.allow_op3_sites, intent.backbone_sites,
            )
            sulfur_digest = sha256(recipe.manifest).hexdigest()
            for component in json.loads(recipe.files["recipe.json"])["components"].values():
                for site, declaration in component["sites"].items():
                    for role in ("incoming_site", "outgoing_site"):
                        neighbour = _physical_site(declaration[role], strands)
                        sites[neighbour].add(f"phosphorothioate neighbour of {site}")
        digest = sha256(card.read_bytes()).hexdigest()
    for key in extra:
        sites[_physical_site(key, strands)].add("explicitly protected")
    return sites, digest, sulfur_digest


def _sources(parts, paths):
    atoms = defaultdict(dict)
    for body, path in zip(parts["selected"], paths, strict=True):
        chains = {label: physical for physical, label in body["chain_ids"].items()}
        for row in path.read_text(encoding="ascii").splitlines():
            if row.startswith(("ATOM  ", "HETATM")):
                site = chains[row[21]], int(row[22:26])
                atoms[site][row[12:16].strip()] = row
    return atoms


def _routes(strands, repeat, parts):
    slots, axis = {}, {}
    by_body = {body["id"]: body["axis"] for body in parts["selected"]}
    for row in repeat["sites"]:
        for copy, raw in enumerate(row["physical_sites"]):
            site = tuple(raw)
            slots[site] = (row["slot"], row["side"], copy)
            axis[site] = by_body[repeat["bodies"][copy]]
    members = {assignment: site for site, assignment in slots.items()}
    mates = {}
    for site, (slot, side, copy) in slots.items():
        opposite_side = "B" if side == "A" else "A"
        partner = members.get((slot, opposite_side, copy))
        if partner is not None:
            mates[site] = partner
    links = [((chain, n), (chain, n + 1)) for chain, sequence in sorted(strands.items())
             for n in range(1, len(sequence))]
    junctions = {(r["strand"], r["after"]) for r in parts["strand_crossings"]}
    return slots, axis, mates, links, junctions


def _cut_edges(choice, slots, axis, mates, links, junctions, protected, keep):
    images = {site: (copy - choice[slot]) % 3 for site, (slot, _, copy) in slots.items()}
    seams, crossings, blocked = [], [], set()
    for a, b in links:
        step = (images[b] - images[a]) % 3
        if not step and a not in junctions:
            continue
        edge = {"from": _label(a), "to": _label(b), "image_step": step}
        if a in junctions:
            crossings.append(edge.copy())
        if not step:
            continue
        flanks = {a, b} | {mates[site] for site in (a, b) if site in mates}
        nearest = min(
            ((abs(site[1] - other[1]), site, other)
             for site in flanks for other in protected if site[0] == other[0]),
            default=None,
        )
        edge["flanks_and_mates"] = sorted(map(_label, flanks))
        edge["nearest_protection"] = ({"strand_steps": nearest[0], "flank": _label(nearest[1]),
                                       "protected": _label(nearest[2])} if nearest else None)
        blocked.update(f"protected site {_label(s)}" for s in flanks & protected.keys())
        seams.append(edge)
    for chain in keep:
        if len({images[s] for s in slots if axis[s] == chain}) > 1:
            blocked.add(f"protected duplex {chain}")
    return seams, crossings, blocked


def _junction_choices(slots, junctions, named, chosen_slot):
    first_arm = {(slot, side) for slot, side, copy in slots.values() if copy == 0}
    paired = {slot for slot, side in first_arm if side == "A" and (slot, "B") in first_arm}
    for site in sorted(junctions):
        if named is not None and site != named:
            continue
        left, right = sorted((slots[site], slots[(site[0], site[1] + 1)]))
        for cut in range(left[0], right[0]):
            if cut in paired and cut + 1 in paired and (chosen_slot is None or chosen_slot == cut):
                yield site, cut, left[2], right[2]


def _model(reps, atoms, strands):
    """Separate discontinuous fragments into PDB chains while retaining the physical register."""
    sites = sorted(reps)
    ranges = []
    for site in sites:
        if not ranges or site != (ranges[-1][-1][0], ranges[-1][-1][1] + 1):
            ranges.append([])
        ranges[-1].append(site)
    available = iter(c for c in _SEARCH_CHAINS if c not in strands)
    assigned, lines, segment_sequences, model_sites = set(), [], {}, {}
    for fragment in ranges:
        original = fragment[0][0]
        chain = original if original not in assigned else next(available, None)
        if chain is None:
            raise ValueError("This cut needs more fragments than the PDB chain alphabet supports.")
        assigned.add(original)
        records = [{"strand": c, "position": n, "base": strands[c][n - 1]} for c, n in fragment]

        def source(site):
            rows = atoms[site["strand"], site["position"]]
            return rows, rows.keys()

        block = _body_text({"sites": records}, {original: chain}, source)
        lines.extend(line for line in block.splitlines() if line != "END")
        segment_sequences[chain] = "".join(row["base"] for row in records)
        model_sites.update({s: (chain, s[1]) for s in fragment})
    serial = 0
    for i, row in enumerate(lines):
        if row.startswith("ATOM  "):
            serial += 1
            if serial > 99999:
                raise ValueError("The slice exceeds the PDB atom-number limit.")
            lines[i] = row[:6] + f"{serial:5d}" + row[11:]
    return "\n".join([*lines, "END", ""]).encode("ascii"), segment_sequences, model_sites


def plan_slice(root: Path, centre: str, *, body=None, junction=None, after_slot=None,
               mutation_card=None, protect_sites=(), keep_duplexes=()):
    """Reconstruct the canonical body, AutoMR card and physical register from their original inputs."""
    if after_slot is not None and (junction is None or type(after_slot) is not int or after_slot < 1):
        raise ValueError("Use a positive --after-slot with --junction.")
    target, paths, parts = select_parts(root, None)
    strands = read_sequence_file(target)
    repeat = describe_repeat(target, root/"layout.json", parts, centre, body)
    slots, axis, mates, links, junctions = _routes(strands, repeat, parts)
    if set(keep_duplexes) - set(axis.values()):
        raise ValueError("A protected duplex must be a physical axis strand in the reviewed drawing.")
    named = None if junction in (None, "auto") else _physical_site(junction, strands)
    if named is not None and named not in junctions:
        raise ValueError("The requested position must precede a real, drawn inter-duplex crossover.")
    protected, card_hash, sulfur_digest = _protection(mutation_card, protect_sites, strands)
    atoms = _sources(parts, paths)
    slot_ids = sorted({v[0] for v in slots.values()})
    choice = dict.fromkeys(slot_ids, 0)
    mode, cut, crossing = "intact_duplex", None, None
    decision = "Start with one intact drawing-defined duplex."
    rejected = Counter()
    if junction is not None and "coordinate_inputs" not in parts:
        decision = "The duplexes have independent coordinate frames. An assembled common parent is required for a junction slice."
        if named is not None or after_slot is not None:
            raise ValueError(decision)
    elif junction is not None:
        best = None
        for site, k, left, right in _junction_choices(slots, junctions, named, after_slot):
            trial = {slot: left if slot <= k else right for slot in slot_ids}
            seams, crosses, reasons = _cut_edges(trial, slots, axis, mates, links, junctions, protected, keep_duplexes)
            for a, b in links:
                if a in junctions and all(slots[s][2] == trial[slots[s][0]] for s in (a, b)):
                    length = math.dist(_xyz(atoms[a]["O3'"]), _xyz(atoms[b]["P"]))
                    if not 1.25 <= length <= 2.10:
                        reasons.add(f"open drawn crossover {_label(a)}–{_label(b)}")
            if reasons:
                rejected.update(sorted(reasons))
                continue
            distances = [s["nearest_protection"]["strand_steps"] for s in seams if s["nearest_protection"]]
            # Keep true crossovers together, favour clearance, then balance the duplex portions.
            score = (sum(e["image_step"] != 0 for e in crosses), len(seams), -min(distances, default=0),
                     abs(2*k-slot_ids[0]-slot_ids[-1]+1), site, k)
            if best is None or score < best[0]:
                best = score, trial, site, k
        if best is None:
            why = ", ".join(sorted(rejected)) or "no eligible cut between two paired slots"
            decision = f"Keep the intact duplex. No eligible junction cut ({why})."
            if named is not None or after_slot is not None:
                raise ValueError(decision)
        else:
            _, choice, crossing, cut = best
            mode = "junction_slice"
            decision = "The retained crossover comes from one common parent. All artificial cut flanks and their drawn mates clear the declared protections."
    seams, crosses, prohibited = _cut_edges(choice, slots, axis, mates, links, junctions, protected, keep_duplexes)
    selected = {site for site,(slot,side,copy) in slots.items() if choice[slot] == copy}
    pdb, sequences, model_sites = _model(selected, atoms, strands)
    reps = []
    orbits = {(row["slot"], row["side"]): row["physical_sites"] for row in repeat["sites"]}
    mapped = {}
    for site in sorted(selected):
        slot, side, copy = slots[site]
        orbit = orbits[slot, side]
        for offset in range(3):
            mapped[_label(orbit[(copy+offset)%3])] = (_label(model_sites[site]),offset)
        orbit_sites = [tuple(orbit[(copy+i)%3]) for i in range(3)]
        reps.append({"slot":slot, "side":side, "base":strands[site[0]][site[1]-1],
                     "physical_site":_label(site), "model_site":_label(model_sites[site]),
                     "physical_sites_by_image":list(map(_label, orbit_sites)),
                     "physical_axes_by_image":[axis[s] for s in orbit_sites]})
    for edge in [*seams, *crosses]:
        source, left = mapped[edge["from"]]
        target, right = mapped[edge["to"]]
        edge.update(source_site=source, source_image=left, target_site=target, target_image=right)
    config = ["[automr]", "mode = nonstandard", "model = model.pdb", "restraint_scope = all", "", "[sequences]"]
    config.extend(f"{chain} = {seq}" for chain,seq in sequences.items())
    card = ("\n".join(config)+"\n").encode("ascii")
    report = {"schema":"nasolve.pre-mr-slice/1", "mode":mode, "decision":decision, "centre":centre,
              "request":{"body":body, "junction":junction, "after_slot":after_slot,
                         "protect_sites":sorted(set(protect_sites)), "keep_duplexes":sorted(set(keep_duplexes))},
              "representative_body":repeat["selected_body"], "requested_junction":junction, "cut_after_slot":cut,
              "retained_junction_after":_label(crossing) if crossing else None,
              "target_sha256":parts["target_sha256"], "layout_sha256":parts["layout_sha256"],
              "parts_sha256":parts["manifest_sha256"], "mutation_card_sha256":card_hash,
              "protected_sites":{_label(s):sorted(v) for s,v in sorted(protected.items())},
              "protected_duplexes":sorted(set(keep_duplexes)), "cut_conflicts":sorted(prohibited),
              "rejected_junctions_by_reason":dict(sorted(rejected.items())),
              "model_sha256":sha256(pdb).hexdigest(), "automr_card_sha256":sha256(card).hexdigest(),
              "coverage":{"representative_sites":len(reps),"physical_sites":len(slots),"physical_links":len(links)},
              "ends":{c:[f"{c}:1",f"{c}:{len(seq)}"] for c,seq in strands.items()},
              "model_pairs":[[_label(model_sites[a]),_label(model_sites[b])] for a,b in sorted(mates.items())
                             if a in selected and slots[a][1]=="A"],
              "design_crossovers":crosses, "seams":seams, "representatives":reps}
    if sulfur_digest is not None:
        report["phosphorothioate_manifest_sha256"] = sulfur_digest
    return report, pdb, card


def build_slice(root: Path, centre: str, out: Path, **options):
    """Write exactly one unplaced MR body and its physical-strand correspondence."""
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(root.resolve(strict=True)):
        raise ValueError("Choose a new slice directory outside the frozen parts library.")
    report, pdb, card = plan_slice(root, centre, **options)
    out.mkdir()
    try:
        write_new_outputs([(out/"model.pdb",pdb),(out/"nasolve.txt",card),(out/"slice.json",report_bytes(report))])
    except BaseException:
        if not any(out.iterdir()):
            out.rmdir()
        raise
    return report
