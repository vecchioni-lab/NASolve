"""Conventional isolated-molecule regularization with the recorded design pairing."""
from collections import Counter
from importlib.metadata import version
import math
from subprocess import TimeoutExpired

from .campaign_process import CampaignProcessError, process_alive, run_owned_command
from .cif_phosphate_angles import visit_printed_angles
from .cif_printed_parallelity import parse_printed_parallelity
from .config import load_config
from .model_assessment import file_sha256
from .nick_register import _json
from .phenix_runtime import discover_phenix
from .postmr import _default_narestraints_builder
from .pre_mr_drawing import _pair_runs
from .pre_mr_whole_geometry import audit_model, read_written
from .refinement_component_planes import _planarity_sections
from .refinement_link_geometry import _model_labels, _printed_rows


def _stacks(order, rods):
    return [((c, i), (c, i + 1)) for c, seq in order.items() for i in range(1, len(seq))
            if rods[c, i] == rods[c, i + 1]]


def _native_inputs(native, raw, order, rods, pairs):
    # At least 40 Å of clearance in each direction separates copies in the isolation box.
    points = [xyz for site in read_written(raw, order).values() for xyz in site.values()]
    lengths = [math.ceil(max(v)-min(v)) + 40 for v in zip(*points, strict=True)]
    box = "CRYST1" + "".join(f"{x:9.3f}" for x in lengths) + "  90.00  90.00  90.00 P 1           1\n"
    model = native / "input.pdb"
    model.write_text(box + raw.read_text("ascii"), encoding="ascii")
    runs = _pair_runs(pairs)
    ranges = native / "base-pairs.txt"
    ranges.write_text("\n".join(f"{c} {i}:{j}\n{s} {m}:{n}\n" for (c,i,j),(s,m,n) in runs), encoding="ascii")
    recipe = native / "paired-bases.phil"
    _default_narestraints_builder(model, ranges, recipe, include_stacking=False)
    lines = recipe.read_text().splitlines()
    if lines[0].strip()!="refinement {" or lines[-1].strip()!="}":
        raise ValueError("Unknown NARestraints PHIL envelope")
    stacks = _stacks(order, rods)
    stacking = ["pdb_interpretation {", "  secondary_structure {", "    enabled = True", "    nucleic_acid {"]
    for (c,i),(d,j) in stacks:
        stacking += ["      stacking_pair {", f"        base1 = chain {c} and resid {i}",
                     f"        base2 = chain {d} and resid {j}", "      }"]
    parameters = ["    }", "  }", "}", "fix_rotamer_outliers=False", "minimization.macro_cycles=2",
                  "minimization.max_iterations=300", "minimization.alternate_nonbonded_off_on=False",
                  "minimization.riding_h=False", "write_geo_file=True", "output_file_name_prefix=regularized"]
    flags = native / "geometry.eff"
    flags.write_text("\n".join(lines[1:-1] + stacking + parameters) + "\n")
    return lengths, model, flags


def _edges(contacts):
    return Counter(tuple(sorted(f"{c}:{i}" for c,i in pair)) for pair in contacts)


def measure_native(model, geo, order, rods, pairs):
    """Remeasure covalent geometry and identify the actual paired and stacked sites."""
    import gemmi

    text = geo.read_text()
    _, labels = _model_labels(model)
    sections, bonds = _printed_rows(text, labels, intra_components={"DA", "DC", "DG", "DT"})
    coords = {ident:xyz for ident, xyz in labels.values()}
    graph = []
    paired_bonds, paired_angles = set(), set()
    maxima = {"bond":0., "angle":0.}
    severe = Counter()
    def observe(kind,z):
        maxima[kind] = max(maxima[kind],z)
        if z>5:
            severe[kind] += 1

    for atoms,origin,values,image in bonds:
        if origin == "User supplied" and image is None:
            paired_bonds.add(tuple(sorted({atom[0] for atom in atoms})))
        if origin != "covalent geometry":
            continue
        if image is not None:
            raise ValueError("Isolated whole-model chemistry acquired a symmetry-related bond")
        a,b = atoms
        observe("bond",abs(math.dist(coords[a],coords[b])-float(values["ideal"]))/float(values["sigma"]))
        if a[0]==b[0]:
            continue
        if (b[2], a[2]) == ("O3'", "P"):
            a,b = b,a
        if (a[2],b[2]) != ("O3'", "P"):
            raise ValueError(f"Unexpected interresidue covalent link in the native writer: {atoms}")
        graph.append((a[0],b[0]))
    expected = [(f"{c}:{i}", f"{c}:{i+1}") for c,s in order.items() for i in range(1,len(s))]
    if Counter(graph) != Counter(expected):
        raise ValueError("Native minimization lost or added a physical phosphodiester link")

    def angle(atoms,ops,origin,values):
        if origin == "User supplied" and not any(ops):
            paired_angles.add(tuple(sorted({atom[0] for atom in atoms})))
        if origin == "covalent geometry":
            if any(ops):
                raise ValueError("A covalent angle unexpectedly crosses the isolation box")
            rad = gemmi.calculate_angle(*(gemmi.Position(*coords[a]) for a in atoms))
            observe("angle",abs(math.degrees(rad)-float(values[0]))/float(values[3]))
    angle_sections = visit_printed_angles(text, labels, angle)
    expected_pairs = _edges(pairs)
    _, groups = _planarity_sections(text, labels)
    pair_planes = Counter(tuple(sorted({key[0] for key in group})) for origin, _, group in groups
                          if origin == "User supplied")
    if set(expected_pairs) != paired_bonds or set(expected_pairs) != paired_angles or expected_pairs != pair_planes:
        raise ValueError("Native pair bonds, angles or planes differ from the physical drawing")
    actual = {}
    for section in parse_printed_parallelity(text)["sections"]:
        edges = Counter()
        for block in section["restraints"]:
            ends = []
            for plane in (block["plane_1"],block["plane_2"]):
                sites = {labels[label[5:-1]][0][0] for label in plane}
                if len(sites)!=1:
                    raise ValueError("A restrained native base-ring plane spans multiple sites")
                ends.append(sites.pop())
            edges[tuple(sorted(ends))] += 1
        actual[section["origin"]] = edges
    if actual != {"User supplied":_edges(pairs), "Stacking parallelity":_edges(_stacks(order,rods))}:
        raise ValueError("The native base-pair or stacking planes differ from the physical drawing")
    return {"covalent_bonds":sections["covalent geometry"], "covalent_angles":angle_sections["covalent geometry"],
            "max_abs_z":maxima, "covalent_above_5sigma":{k:severe[k] for k in maxima},
            "directed_links":[list(edge) for edge in sorted(graph)], "pair_planes":len(pairs),
            "stacking_planes":sum(actual["Stacking parallelity"].values())}


def unplaced_projection(writer):
    """Retain exact Phenix ATOM and TER records, removing its artificial lattice and pair LINKs."""
    rows = [line for line in writer.read_bytes().splitlines() if line[:6].strip() in (b"ATOM", b"TER")]
    return b"\n".join(rows + [b"END", b""])


def regularize_body(stage, raw, order, rods, register, sign, phenix_root, timeout):
    native = stage / "native"
    native.mkdir()
    pairs = register["paired_sites"]
    lengths, model, flags = _native_inputs(native,raw,order,rods,pairs)
    phenix = discover_phenix(load_config(),explicit=phenix_root)
    program = phenix.executables["phenix.refine"].with_name("phenix.geometry_minimization")
    if not program.is_file():
        raise ValueError("The selected Phenix lacks phenix.geometry_minimization")
    plan = {"program":program.name, "version":phenix.version, "dispatcher_sha256":file_sha256(program),
            "NARestraints":version("NARestraints"), "isolation_P1_box_A":lengths,
            "parameters":{"macro_cycles":2, "max_iterations":300, "timeout_seconds":timeout},
            "arguments":[model.name,flags.name],"input_sha256":file_sha256(model),"settings_sha256":file_sha256(flags)}
    _json(native/"plan.json",plan)
    env = dict(phenix.environment)
    for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
        env[name] = "1"
    state = {"geometry_ok":False, "program":program.name, "version":phenix.version}
    process = {}
    def save_process(identity):
        process.update(identity)
        _json(native/"process.json",identity)
    try:
        state["exit_code"] = run_owned_command([str(program),model.name,flags.name],cwd=native,
            environment=env,log_path=native/"native.log",timeout_seconds=timeout,on_process=save_process)
    except (CampaignProcessError, TimeoutExpired) as exc:
        if not getattr(exc, "stopped_verified", False):
            raise
        state["reason"] = str(exc)
    state["process_stopped"] = process_alive(process) is False if process else None
    if state.get("exit_code") != 0:
        state.setdefault("reason","Phenix did not complete the isolated geometry calculation")
        return state,None,None
    result, geo = native/"regularized.pdb",native/"regularized.geo"
    if not result.is_file() or not geo.is_file():
        state["reason"] = "Phenix returned without written coordinates and their geometry"
        return state,None,None
    try:
        measured = measure_native(result,geo,order,rods,pairs)
        state["measured"]=measured
        candidate = native/"unplaced.pdb"
        # Remove the isolation lattice and written pair-restraint LINK records from the search body.
        candidate.write_bytes(unplaced_projection(result))
        audit = audit_model(candidate,order,rods,sign)
        _json(native/"geometry.json",audit)
    except (KeyError,ValueError) as exc:
        state["reason"]=str(exc)
        return state,None,None
    state["geometry_ok"]=not any(measured["covalent_above_5sigma"].values())
    if not state["geometry_ok"]:
        state["reason"]="At least one written native covalent bond or angle exceeds five standard deviations"
    return state,candidate,audit
