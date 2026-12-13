"""Compile the physical, linear strand order exactly once and preserve its drawing addresses."""
import json
import shutil

from .automr_input import read_sequence_file
from .drawn_register_constructor import _design_tracks, _starts
from .fixed_track_register import _drawing_paths
from .nick_register import _json, _snapshot
from .pre_mr_drawing import _pair_runs
from .pre_mr_parts import _layout, select_parts
from .topostitch_inspect import _unique_object


def copy_parts(source, dest):
    _, paths, verified = select_parts(source, None)
    if verified["schema"] != "nasolve.duplex-parts/1":
        raise ValueError("The design-only whole body requires independently constructed canonical Coot duplexes")
    names = ["target.txt", "parts.json", "layout.json", *[p.name for p in paths]]
    if "drawing_sha256" in verified:
        names.append("drawing.json")
    dest.mkdir()
    for name in names:
        shutil.copyfile(source/name, dest/name)
    if select_parts(dest, None)[2] != verified:
        raise ValueError("The verified duplex library changed while it was copied")


def physical_design(stage, design, target, axes, centre, starts, layout_order, accepted, five_prime):
    refs = {key:_snapshot(stage,key,src) for key,src in (("design",design),("target",target))}
    card = json.loads((stage/refs["design"]["path"]).read_bytes(),object_pairs_hook=_unique_object)
    if not isinstance(card,dict) or not isinstance(card.get("schema"), str):
        raise ValueError("Expected a NAPrep pair register or a NASolve duplex layout")
    if card.get("schema","").startswith("naprep.") and five_prime != "hydroxyl":
        raise ValueError("Give --five-prime hydroxyl for the ordered canonical strands in the NAPrep drawing")
    if five_prime not in (None, "hydroxyl"):
        raise ValueError("Only declared 5′ hydroxyl strands are supported for independent Coot construction")
    # For a repeating centre even a numbering-equivalent cyclic choice can cut a different phosphate.
    # Establish the set of matching positions before the layout compiler chooses any default.
    order = read_sequence_file(stage/refs["target"]["path"])
    compiler_starts = starts
    if card.get("schema","").startswith("naprep."):
        closed = [row for row in card.get("strands",[]) if row.get("closed_loop_in_drawing") is True]
        if len(closed) == 1 and not starts:
            c = closed[0]["chain"]
            options = _starts(closed[0]["sequence"],order.get(c,""))
            if len(options)>1:
                # Validate the whole reviewed drawing at one known-compatible start, then return the hold.
                compiler_starts = {c:options[0]}
    drawn,centre,axes,tracks = _design_tracks(stage,design,refs,axes,centre,layout_order,accepted,compiler_starts)
    if (len(drawn)!=7 or len(axes)!=3 or len(set(axes))!=3 or centre in axes or centre not in drawn
            or order.keys()!=drawn.keys() or any(order[c]!=seq for c,seq in drawn.items() if c!=centre)):
        raise ValueError("Require seven matching physical strands, one centre and three distinct duplex axes")
    if {track[0] for (strand, _), track in tracks.items() if strand == centre} != set(axes):
        raise ValueError("The centre strand must traverse all three duplexes in the drawing")
    if set(starts)-{centre}:
        raise ValueError("Only the one circular-in-the-drawing centre may have a selected strand start")
    options = _starts(drawn[centre],order[centre])
    if not options:
        raise ValueError("The ordered centre is not a cyclic reading of its drawn sequence")
    if len(options)>1 and centre not in starts:
        return _unresolved(refs,centre,axes,options,accepted)
    start = starts.get(centre,options[0])
    if start not in options:
        raise ValueError(f"The ordered centre must start at one of {options}")
    paths = _drawing_paths(drawn,centre,start)
    physical = {d:(c,i) for c,path in paths.items() for i,d in enumerate(path,1)}
    on_track = {tuple(t):physical[d] for d,t in tracks.items()}
    pairs = [sorted((site,on_track[rod,"B",slot])) for (rod,side,slot),site in on_track.items()
             if side=="A" and (rod,"B",slot) in on_track]
    runs = _pair_runs(pairs)
    layout = {"schema":"nasolve.duplex-layout/1","axes":axes,"physical_five_prime":"hydroxyl",
              "target_sha256":refs["target"]["sha256"],"pair_runs":runs}
    folder = stage/"physical"
    folder.mkdir()
    shutil.copyfile(stage/refs["target"]["path"], folder/"target.txt")
    if (stage/"ordered-layout").is_dir():
        for filename in ("layout.json", "drawing.json"):
            shutil.copyfile(stage/"ordered-layout"/filename, folder/filename)
    elif card["schema"] == "nasolve.duplex-layout/1" and start == 1 and card["target_sha256"] == refs["target"]["sha256"]:
        shutil.copyfile(stage/refs["design"]["path"],folder/"layout.json")
    else:
        _json(folder/"layout.json",layout)
    _,plans = _layout(folder/"target.txt",folder/"layout.json")
    rod_for = {(s["strand"],s["position"]):p["axis"] for p in plans for s in p["sites"]}
    if len(pairs)==0 or any(rod_for[physical[d]]!=tracks[d][0] for d in physical):
        raise ValueError("Physical compilation changed a drawn duplex assignment")
    paired = {site for edge in pairs for site in edge}
    rows = [
        {"physical": list(site), "drawing": list(d), "track": list(tracks[d]),
         "base": order[site[0]][site[1]-1], "paired": site in paired}
        for d, site in sorted(physical.items(), key=lambda row: row[1])
    ]
    overhangs = {}
    for strand, seq in order.items():
        positions = [i for c, i in paired if c == strand]
        overhangs[strand] = {"five_prime_unpaired": list(range(1, min(positions))),
                             "three_prime_unpaired": list(range(max(positions) + 1, len(seq) + 1))}
    return {
        "sources": refs, "accepted_issues": sorted(accepted), "centre": centre, "axes": axes,
        "centre_start": start, "compatible_centre_starts": options, "sites": rows,
        "paired_sites": [list(map(list, edge)) for edge in sorted(pairs)],
        "terminal_overhangs": overhangs, "ordered_sequences": order,
        "physical_five_prime": "hydroxyl",
    }


def _unresolved(refs, centre, axes, options, accepted):
    return {"sources":refs,"centre":centre,"axes":axes,"accepted_issues":sorted(accepted),"compatible_centre_starts":options,
            "status":"HELD_REGISTER","search_model":None,
            "reason":f"Several physical 5′ starts match {centre}. Give --strand-start {centre}=POSITION."}



def crossover_topology(register):
    """Count only physical backbone joins; the nick never supplies a second fitting port."""
    from collections import Counter
    from itertools import combinations

    rods = {tuple(site["physical"]):site["track"][0] for site in register["sites"]}
    crossovers = []
    for strand, sequence in register["ordered_sequences"].items():
        for i in range(1, len(sequence)):
            donor, acceptor = rods[strand,i], rods[strand,i+1]
            if donor != acceptor:
                crossovers.append({"strand":strand, "after":i, "from_rod":donor, "to_rod":acceptor})
    counts = Counter(tuple(sorted((edge["from_rod"],edge["to_rod"]))) for edge in crossovers)
    ports = [{"rods":[a,b], "crossovers":counts[a,b]} for a,b in combinations(sorted(register["axes"]),2)]
    return {"physical_joins":sum(len(seq)-1 for seq in register["ordered_sequences"].values()),
            "crossovers":crossovers, "rod_pairs":ports,
            "two_ports_per_rod_pair":all(edge["crossovers"]==2 for edge in ports)}
