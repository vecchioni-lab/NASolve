"""Trim and resequence an explicitly registered, continuous canonical DNA coordinate template."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import gzip
from hashlib import sha256
from importlib.resources import files
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import zlib

from .automr_input import read_sequence_file
from .cif_deposition_links import _rows
from .coot_runtime import discover_coot, installation_from_candidate
from .config import load_config
from .junction_population_reference import _BACKBONE, _standard_sugar
from .model_assessment import file_sha256
from .postmr import MutationAction, construct_postmr_model
from .pre_mr_parts import _required_atoms, within_body_link


SCHEMA = "nasolve.measured-scaffold/1"
_TERMINAL_P = {"P", "OP1", "OP2", "OP3"}


@dataclass(frozen=True)
class Atom:
    xyz: tuple[float, float, float]
    occupancy: float
    b_iso: float


def _register(strands, spans):
    """The target strand order is physical. CIF author residue numbers have no role here."""
    if not isinstance(spans, list) or not all(isinstance(s, str) for s in spans):
        raise ValueError("Supply one forward --span TARGET=LABEL:FIRST-LAST per physical target strand.")
    register = {}
    used = set()
    for value in spans:
        m = re.fullmatch(r"([A-Za-z0-9])=([^:=\s]+):([1-9][0-9]*)-([1-9][0-9]*)", value)
        if not m:
            raise ValueError("Expected a measured span in TARGET=LABEL:FIRST-LAST form.")
        target, label, start, end = m.groups()
        first, last = int(start), int(end)
        if target not in strands or target in register or label in used:
            raise ValueError("Map each target once, using distinct measured template strands.")
        sequence = strands[target]
        if not sequence or set(sequence) - set("ACGT") or len(sequence) > 9999:
            raise ValueError(f"Require a canonical DNA target of PDB-representable length on {target}.")
        if last - first + 1 != len(sequence):
            raise ValueError(f"Forward span on {label} must cover the complete physical length of {target}.")
        register[target] = {"source_chain": label, "source_first": first, "source_last": last}
        used.add(label)
    if register.keys() != strands.keys():
        raise ValueError("The measured register must cover every declared target strand.")
    return register


def _validated_residue(code, atoms, position):
    if code not in {"DA", "DC", "DG", "DT"} or atoms.keys() != _required_atoms(code[-1], position):
        raise ValueError(f"Incomplete or noncanonical atom inventory for {code} at physical position {position}.")
    _, problem = _standard_sugar(code, {name: (a.xyz, name[0]) for name, a in atoms.items()},
                                 acceptor=position > 1)
    if problem:
        raise ValueError(problem)


def _link(previous, following, site):
    value = math.dist(previous["O3'"].xyz, following["P"].xyz)
    if not within_body_link(value):
        raise ValueError(f"Measured O3′–P link into {site} is {value:.3f} Å in this image.")
    return value


def _declared_sequence(block, category, chain, position):
    sites = defaultdict(set)
    for row in _rows(block, category):
        try:
            owner, number, base = row[chain], int(row[position]), row["mon_id"]
            if not owner or not base or number < 1:
                raise ValueError
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Incomplete strand or residue declaration in {category}") from exc
        sites[owner, number].add(base)
    return sites


def _template(raw, strands, register):
    try:
        import gemmi
    except ImportError as exc:
        raise ValueError("Install NASolve's topology extra to read a coordinate mmCIF.") from exc
    blocks = [block for block in gemmi.cif.read_string(raw) if block.find_mmcif_category("_atom_site.")]
    if len(blocks) != 1:
        raise ValueError("Supply exactly one coordinate block containing _atom_site rows.")
    block = blocks[0]
    source_map = {(r["source_chain"], r["source_first"] + i - 1): (c, i)
                  for c, r in register.items() for i in range(1, len(strands[c]) + 1)}
    entities = {}
    for row in _rows(block, "_struct_asym."):
        label, entity = row.get("id"), row.get("entity_id")
        if not label or not entity or entities.setdefault(label, entity) != entity:
            raise ValueError("Incomplete or conflicting chain declaration in _struct_asym.")
    declared = _declared_sequence(block, "_entity_poly_seq.", "entity_id", "num")
    scheme = _declared_sequence(block, "_pdbx_poly_seq_scheme.", "asym_id", "seq_id")
    sites, codes, models = defaultdict(dict), {}, set()
    for row in _rows(block, "_atom_site."):
        label, number = row.get("label_asym_id"), row.get("label_seq_id")
        if not number:
            continue
        source = (label, int(number))
        if source not in source_map:
            continue
        target = source_map[source]
        entity = row.get("label_entity_id") or entities.get(label)
        code = row.get("label_comp_id")
        if ((label in entities and entities[label] != entity)
                or (declared and declared.get((entity, source[1])) != {code})
                or (scheme and scheme.get(source) != {code}) or codes.setdefault(target, code) != code):
            raise ValueError(f"Sequence or component identity disagrees at template site {label}/{number}.")
        element, name = row.get("type_symbol"), row.get("label_atom_id")
        if element in {"H", "D"}:
            continue
        if not name or element != name[0] or row.get("label_alt_id") or name in sites[target]:
            raise ValueError(f"Ambiguous conformer, atom or element at template site {label}/{number}.")
        try:
            xyz = tuple(float(row["Cartn_" + a]) for a in "xyz")
            occ, b = float(row["occupancy"]), float(row["B_iso_or_equiv"])
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Missing coordinates, occupancy or B factor at {label}/{number}.") from exc
        if not (all(math.isfinite(v) and len(f"{v:8.3f}") == 8 for v in xyz)
                and 0 < occ <= 1 and float(f"{occ:.2f}") > 0 and math.isfinite(b) and 0 <= b < 999.995):
            raise ValueError(f"Template atom {label}/{number}/{name} cannot be written at PDB precision.")
        models.add(row.get("pdbx_PDB_model_num") or "1")
        sites[target][name] = Atom(xyz, occ, b)
    if len(models) > 1:
        raise ValueError("Select a single measured coordinate model.")
    changes = []
    for chain, sequence in strands.items():
        for i, target_base in enumerate(sequence, 1):
            site = chain, i
            if site not in sites:
                raise ValueError(f"Target {chain}:{i} has an unmeasured template position in this register.")
            original, atoms = codes[site], sites[site]
            if i == 1:
                removed = sorted(atoms.keys() & _TERMINAL_P)
                register[chain]["discarded_5prime_atoms"] = removed
                for name in removed:
                    del atoms[name]
            _validated_residue(original, atoms, i)
            if i > 1:
                _link(sites[chain, i-1], atoms, f"{chain}:{i}")
            if original != "D" + target_base:
                changes.append(MutationAction(f"{chain}:{i}", original, "D" + target_base, "coot-mutate-base"))
    return sites, codes, tuple(changes)


def _write_seed(path, strands, sites, codes):
    rows = []
    serial = 0
    for c, sequence in strands.items():
        for i in range(1, len(sequence) + 1):
            for name, a in sites[c, i].items():
                serial += 1
                if serial > 99999:
                    raise ValueError("One PDB search model can contain at most 99999 atoms.")
                point = "".join(f"{v:8.3f}" for v in a.xyz)
                rows.append(f"ATOM  {serial:5d}  {name:<3s} {codes[c,i]:>3s} {c}{i:4d}    "
                            f"{point}{a.occupancy:6.2f}{a.b_iso:6.2f}          {name[0]:>2}")
        rows.append("TER")
    path.write_text("\n".join([*rows, "END", ""]), encoding="ascii")


def _read_product(model, strands):
    from .pre_mr import _body_count

    if _body_count(model) != sum(map(len, strands.values())):
        raise ValueError("PostMR returned a different number of scaffold residues.")
    product = defaultdict(dict)
    for line in model.read_text(encoding="ascii").splitlines():
        if line[:6] != "ATOM  ":
            continue
        c, i = line[21], int(line[22:26])
        name = line[12:16].strip()
        if (c not in strands or not 1 <= i <= len(strands[c]) or line[26].strip()
                or line[17:20].strip() != "D" + strands[c][i-1]
                or line[76:78].strip() != name[:1] or name in product[c, i]):
            raise ValueError("PostMR returned an unexpected atom, sequence or physical register.")
        xyz = tuple(float(line[k:k+8]) for k in (30, 38, 46))
        b_iso = float(line[60:66])
        if not math.isfinite(b_iso) or b_iso < 0:
            raise ValueError(f"PostMR returned an invalid B factor at {c}:{i}/{name}.")
        product[c, i][name] = Atom(xyz, float(line[54:60]), b_iso)
    return product


def _checks(model, strands, sites, codes, *, measure_open_links=False):
    product = _read_product(model, strands)
    retained, maximum, links = 0, 0.0, []
    reference = files("nasolve").joinpath("data", "chemical_references", "na_val_2026_junctions.json")
    features = json.loads(reference.read_bytes())["features"]
    attachments = []
    measured_links = []
    for c, sequence in strands.items():
        for i, base in enumerate(sequence, 1):
            expected, observed = sites[c, i], product[c, i]
            _validated_residue("D" + base, observed, i)
            if i > 1:
                previous = product[c, i-1]
                if measure_open_links:
                    length = math.dist(previous["O3'"].xyz, observed["P"].xyz)
                    measured_links.append({"donor": f"{c}:{i-1}", "acceptor": f"{c}:{i}",
                                           "distance_A": round(length, 6)})
                else:
                    length = _link(previous, observed, f"{c}:{i}")
                links.append(length)
            keep = expected.keys()
            if codes[c, i] != "D" + base:
                keep = keep & _BACKBONE
                nitrogen = "N9" if base in "AG" else "N1"
                limits = features["D" + base]["C1p-" + nitrogen]
                length = math.dist(observed["C1'"].xyz, observed[nitrogen].xyz)
                attachments.append({"site": f"{c}:{i}", "component": "D" + base, "bond": "C1'-" + nitrogen,
                                    "distance_A": round(length, 6), "reference_A": limits,
                                    "outside_reference": not limits[0] <= length <= limits[1]})
            for name in keep:
                delta = math.dist(expected[name].xyz, observed[name].xyz)
                if delta > 0.003:
                    raise ValueError(f"Retained measured atom {c}:{i}/{name} moved {delta:.4f} Å.")
                if (observed[name].occupancy != float(f"{expected[name].occupancy:.2f}")
                        or observed[name].b_iso != float(f"{expected[name].b_iso:.2f}")):
                    raise ValueError(f"Retained occupancy or B factor changed at {c}:{i}/{name}.")
                maximum = max(maximum, delta)
                retained += 1
    return {"residues": len(product), "retained_heavy_atoms": retained, "max_retained_shift_A": round(maximum, 6),
            "internal_links": len(links), "link_range_A": [round(min(links), 6), round(max(links), 6)] if links else [],
            "substituted_base_attachments": attachments,
            **({"physical_link_measurements": measured_links} if measure_open_links else {})}


def _read_template(path):
    raw = path.read_bytes()
    if raw.startswith(b"\x1f\x8b"):
        try:
            return gzip.decompress(raw)
        except (EOFError, OSError, zlib.error) as exc:
            raise ValueError("Cannot read the complete gzip-compressed coordinate template.") from exc
    return raw


def _mutations(actions):
    return [{"site": a.site, "from": a.before, "to": a.after} for a in actions]


def build_scaffold(target, template, spans, five_prime, out, coot=None):
    if five_prime != "hydroxyl":
        raise ValueError("Declare the physical 5′ hydroxyls to trim a measured scaffold.")
    if out.exists() or out.is_symlink():
        raise FileExistsError(f"Scaffold folder already exists: {out}")
    raw = _read_template(template)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        seq = Path(shutil.copyfile(target, Path(folder) / "target.txt"))
        strands = read_sequence_file(seq)
        register = _register(strands, spans)
        sites, codes, actions = _template(raw, strands, register)
        out.mkdir()
        seq.rename(out / "target.txt")
    (out / "template.cif.gz").write_bytes(gzip.compress(raw, mtime=0))
    native = out / "native"
    native.mkdir()
    seed, returned = native / "registered.pdb", native / "constructed.pdb"
    _write_seed(seed, strands, sites, codes)
    installation = None
    if actions:
        installation = installation_from_candidate(coot) if coot else discover_coot(load_config())
    construct_postmr_model(seed, actions, {}, returned, coot_executable=installation.executable if installation else None,
                           coot_directory=native / "coot", timeout_seconds=300)
    checks = _checks(returned, strands, sites, codes)
    model = returned.rename(out / "model.pdb")
    record = {"schema": SCHEMA, "physical_five_prime": five_prime, "spans": spans, "strands": register,
              "target_sha256": file_sha256(out / "target.txt"), "model_sha256": file_sha256(model),
              "template_sha256": sha256(raw).hexdigest(), "compressed_sha256": file_sha256(out / "template.cif.gz"),
              "coot_version": installation.version if installation else None, "substitutions": _mutations(actions),
              "checks": checks}
    pending = out / ".scaffold.json.tmp"
    pending.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    pending.rename(out / "scaffold.json")
    return record


def verify_scaffold(manifest, target, template, model):
    """Recompute identities, physical links and retained coordinates after moving the files."""
    for path in (manifest, target, template, model):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or redirected measured-scaffold input: {path.name}")
    raw = manifest.read_bytes()
    record = json.loads(raw)
    if (not isinstance(record, dict) or record.get("schema") != SCHEMA
            or record.get("physical_five_prime") != "hydroxyl" or record.get("target_sha256") != file_sha256(target)
            or record.get("model_sha256") != file_sha256(model) or record.get("compressed_sha256") != file_sha256(template)):
        raise ValueError("The measured scaffold, target, template or end chemistry differs from its construction.")
    source = _read_template(template)
    strands = read_sequence_file(target)
    register = _register(strands, record.get("spans"))
    sites, codes, changes = _template(source, strands, register)
    version = record.get("coot_version")
    if (changes and (not isinstance(version, str) or not version.strip())) or (not changes and version is not None):
        raise ValueError("The Coot version record disagrees with the declared substitutions.")
    if (record.get("template_sha256") != sha256(source).hexdigest() or record.get("strands") != register
            or record.get("substitutions") != _mutations(changes) or record.get("checks") != _checks(model, strands, sites, codes)):
        raise ValueError("The measured scaffold disagrees with its declared strand paths or atom checks.")
    return {"schema": SCHEMA, "manifest_sha256": sha256(raw).hexdigest(), "target_sha256": record["target_sha256"],
            "model_sha256": record["model_sha256"], "compressed_sha256": record["compressed_sha256"]}
