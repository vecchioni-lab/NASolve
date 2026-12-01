"""Pin a mutation card's internal deoxy sulfur chemistry before model construction."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from .cif_attachment_sites import _pairs, _site
from .cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from .cif_phosphorothioate_sites import _edge_terms
from .refinement_cif_links import _key, _selection, _source_tables, _term
from .run_context import artifact_reference, resolve_artifact_path


POLICY_ID = "automr-internal-phosphorothioate-recipe-v1"
_MANIFEST = "Model/phosphorothioate/manifest.json"
_HASH = re.compile("[0-9a-f]{64}")
_ORDINARY = {"phosphorus": "P", "carbon_linked_oxygen": "O5'", "retained_oxygen": "OP1"}


def _fields(value, names, label):
    if not isinstance(value, dict) or value.keys() != set(names):
        raise ValueError(f"Missing or unexpected fields in {label}")


def _decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=_pairs)


def _relative(name):
    if (not isinstance(name, str) or not name or any(ord(c) < 32 or c in ":\\" for c in name)
            or any(p in {"", ".", ".."} for p in name.split("/"))):
        raise ValueError(f"Require a safe recipe-relative input path, received {name!r}")
    return name


def _source_path(directory, name):
    path = directory
    # Match each declared path component literally on case-insensitive volumes as well.
    for part in _relative(name).split("/"):
        if not path.is_dir() or not any(child.name == part for child in path.iterdir()):
            raise ValueError(f"Missing recipe input {name!r}; check the spelling and case")
        try:
            path = (path / part).resolve()
        except RuntimeError as exc:
            raise ValueError(f"Unresolvable recipe input {name!r}") from exc
        if not path.is_relative_to(directory):
            raise ValueError(f"Input {name!r} escapes its declared directory")
    if not path.is_file():
        raise ValueError(f"Recipe input {name!r} must be a regular file")
    return path


def _sites(document):
    _fields(document, ("schema_version", "components"), "phosphorothioate recipe")
    components = document["components"]
    if type(document["schema_version"]) is not int or document["schema_version"] != 1 or not isinstance(components, dict) or not components:
        raise ValueError("Require a version-1 phosphorothioate recipe with explicit components")
    site_codes, donors, acceptors = {}, {}, {}
    for code, entry in components.items():
        if not re.fullmatch("[A-Z0-9]{1,3}", code):
            raise ValueError(f"Unsupported phosphorothioate PDB component {code!r}")
        _fields(entry, ("source", "reference", "sites", "links"), f"component {code}")
        if not isinstance(entry["sites"], dict) or not 1 <= len(entry["sites"]) <= 256:
            raise ValueError(f"Require one or more explicit mutation sites for {code}")
        for site, declaration in entry["sites"].items():
            _fields(declaration, ("hand", "incoming_site", "outgoing_site"), f"mutation {site}")
            incoming, outgoing = (_site(declaration[k]) for k in ("incoming_site", "outgoing_site"))
            sites = (_site(site), incoming, outgoing)
            if site in site_codes or len(set(sites)) != 3 or len({s[0] for s in sites}) != 1:
                raise ValueError(f"Require one owner and two distinct same-strand neighbours for {site}")
            if declaration["hand"] not in ("positive", "negative"):
                raise ValueError(f"Require an ordered positive or negative phosphorus hand at {site}")
            site_codes[site] = code
            for donor, acceptor in ((incoming, site), (site, outgoing)):
                if donors.setdefault(donor, acceptor) != acceptor or acceptors.setdefault(acceptor, donor) != donor:
                    raise ValueError(f"Inconsistent covalent partners for O3′ at {donor} or P at {acceptor}")
    return site_codes, donors, acceptors


def _check_mutations(document, mutations, op3_sites, backbones):
    site_codes, donors, acceptors = _sites(document)
    targets = {site: code for site, code in mutations.items() if code in document["components"]}
    if targets != site_codes:
        raise ValueError("The explicitly requested mutation sites and components differ from the sulfur recipe")
    if set(op3_sites).intersection(acceptors):
        raise ValueError("A terminal OP3 request conflicts with a declared incoming O3′–P link")
    for site, mode in backbones.items():
        if site in site_codes or (mode == "experimental_passthrough" and (site in donors or site in acceptors)):
            raise ValueError(f"The backbone declaration at {site} conflicts with the phosphorothioate recipe")


def _link(cif, phil, definitions):
    """Read the existing source CIF and PHIL grammars before occupied coordinates exist."""
    cif_bytes, phil_bytes = cif.read_bytes(), phil.read_bytes()
    selected, sites = _selection(phil_bytes)
    header, rows, _, reasons = _source_tables(cif, cif_bytes)
    if reasons or selected != header["id"] or [s[1] for s in sites] != [header["comp_id_1"], header["comp_id_2"]]:
        raise ValueError("The link CIF and its PHIL selections disagree or contain unsupported instructions")
    digest = sha256(cif_bytes).hexdigest()
    if definitions.setdefault(selected, digest) != digest:
        raise ValueError(f"Conflicting source definitions for CIF link {selected}")
    terms, keys, ids = [], set(), set()
    for index, (kind, row) in enumerate(rows, 1):
        atoms, parameters = _term(kind, row, selected, sites)
        key = _key(kind, atoms)
        identifier = row.get("id")
        if key in keys or (identifier not in (None, ".", "?") and (kind, identifier) in ids):
            raise ValueError(f"Duplicate {kind} restraint in CIF link {selected}")
        keys.add(key)
        ids.add((kind, identifier))
        terms.append(dict(kind=kind, endpoints=atoms, source_parameters=parameters, source_row=index,
                          link_id=selected, source_bond_type=row.get("type", "")))
    return sites, terms, (digest, sha256(phil_bytes).hexdigest())


def _inputs(document, bind, mutations=None):
    site_codes, _, _ = _sites(document)
    result, roles = {}, {}
    for code, entry in document["components"].items():
        source, reference = (bind(entry[key], "cif") for key in ("source", "reference"))
        product = prepare_internal_phosphorothioate(source, reference, code)
        if product["status"] != "PREPARED" or product["roles"]["phosphorus"] != "P":
            raise ValueError(f"Internal deoxy phosphorothioate {code} requires review: " + ", ".join(product["review_reasons"]))
        roles[code] = product["roles"]
        contexts = [dict(site=site, five_prime_state="linked", three_prime_state="linked",
                         incoming_site=d["incoming_site"], outgoing_site=d["outgoing_site"])
                    for site, d in entry["sites"].items()]
        hands = {site: d["hand"] for site, d in entry["sites"].items()}
        links = entry["links"]
        if (not isinstance(links, list) or not 1 <= len(links) <= 2 * len(contexts)
                or any(not isinstance(pair, list) or len(pair) != 2 for pair in links)):
            raise ValueError(f"Require ordered link CIF/PHIL pairs for both flanks of {code}")
        result[code] = dict(source=source, reference=reference, hands=hands, contexts=contexts,
                            links=[(bind(cif, "cif"), bind(phil, "phil")) for cif, phil in links])

    definitions, edge_sources, selected_codes = {}, {}, dict(site_codes)
    for code, component in result.items():
        edges = {(c["incoming_site"], c["site"]) for c in component["contexts"]}
        edges.update((c["site"], c["outgoing_site"]) for c in component["contexts"])
        for cif, phil in component["links"]:
            selected, terms, pair_hashes = _link(cif, phil, definitions)
            for site, selected_code in selected:
                if (selected_codes.setdefault(site, selected_code) != selected_code
                        or (mutations is not None and mutations.get(site, selected_code) != selected_code)):
                    raise ValueError(f"Conflicting component at selected linkage site {site}")
            first, second = [s for s, _ in selected]
            matches = edges.intersection(((first, second), (second, first)))
            if len(matches) != 1:
                raise ValueError(f"Unrequested, ambiguous or repeated link selection {first}, {second}")
            edge, = matches
            edges.remove(edge)
            if edge_sources.setdefault(edge, pair_hashes) != pair_hashes:
                raise ValueError(f"Conflicting explicit definitions for flank {edge}")
            donor, acceptor = edge
            owner = site_codes.get(acceptor)
            hand = result[owner]["hands"][acceptor] if owner else None
            _edge_terms(terms, donor, acceptor, roles.get(owner, _ORDINARY), None, hand)
        if edges:
            raise ValueError(f"Missing explicitly selected O3′–P links for {code}: {sorted(edges)}")
    return result


@dataclass(frozen=True)
class ResolvedPhosphorothioateRecipe:
    selector: str
    manifest: bytes
    files: dict[str, bytes]

    def validate(self, dataset, mutations, op3_sites, backbones, model_sites=None):
        """Recheck the captured original bytes and independent mutation-card authority."""
        path = _source_path(dataset.resolve(), self.selector)
        if path.read_bytes() != self.files["recipe.json"]:
            raise ValueError("The phosphorothioate recipe changed before freezing")
        for label, name in _decode(self.manifest)["files"].items():
            if _source_path(path.parent, label).read_bytes() != self.files[name]:
                raise ValueError(f"Phosphorothioate input {label!r} changed before freezing")
        document = _decode(self.files["recipe.json"])
        _check_mutations(document, mutations, op3_sites, backbones)
        if model_sites is not None:
            _, donors, acceptors = _sites(document)
            missing = (donors.keys() | acceptors.keys()) - model_sites.keys()
            if missing:
                raise ValueError(f"Declared phosphorothioate flanks are absent from the search model: {sorted(missing)}")

    def run_reference(self):
        return {"anchor": "run", "relative_path": _MANIFEST, "sha256": sha256(self.manifest).hexdigest(),
                "size": len(self.manifest)}

    def freeze(self, run):
        path = run / _MANIFEST
        path.parent.mkdir()
        for name, data in self.files.items():
            with (path.parent / name).open("xb") as handle:
                handle.write(data)
        with path.open("xb") as handle:
            handle.write(self.manifest)
        return {**artifact_reference(path, run), "sha256": sha256(self.manifest).hexdigest(), "size": len(self.manifest)}


def resolve_phosphorothioate_recipe(dataset, selector, mutations, op3_sites, backbones):
    path = _source_path(dataset.resolve(), selector)
    raw = path.read_bytes()
    document = _decode(raw)
    _check_mutations(document, mutations, op3_sites, backbones)
    labels, files = {}, {"recipe.json": raw}

    def bind(label, suffix):
        member = _source_path(path.parent, label)
        data = member.read_bytes()
        name = sha256(data).hexdigest() + "." + suffix
        if labels.setdefault(label, name) != name:
            raise ValueError(f"Shared chemical input {label!r} changed or has conflicting roles")
        files[name] = data
        return member

    _inputs(document, bind, mutations)
    manifest = dict(schema_version=1, policy_id=POLICY_ID, selector=selector,
                    recipe_sha256=sha256(raw).hexdigest(), files=labels)
    data = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    recipe = ResolvedPhosphorothioateRecipe(selector, data, files)
    recipe.validate(dataset, mutations, op3_sites, backbones)
    return recipe


def _closure(directory, expected_sha256, mutations=None):
    if directory.is_symlink():
        raise ValueError("A frozen phosphorothioate directory cannot be a symlink")
    root = directory.resolve()

    def read(name):
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or symlinked frozen phosphorothioate input {name!r}")
        return path.read_bytes()

    files = {name: read(name) for name in ("manifest.json", "recipe.json")}
    if sha256(files["manifest.json"]).hexdigest() != expected_sha256:
        raise ValueError("Frozen phosphorothioate manifest checksum differs")
    manifest = _decode(files["manifest.json"])
    _fields(manifest, ("schema_version", "policy_id", "selector", "recipe_sha256", "files"), "recipe manifest")
    _relative(manifest["selector"])
    if (type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1 or manifest["policy_id"] != POLICY_ID
            or not isinstance(manifest["files"], dict) or sha256(files["recipe.json"]).hexdigest() != manifest["recipe_sha256"]):
        raise ValueError("Invalid frozen phosphorothioate manifest or original recipe checksum")
    used = set()

    def bind(label, suffix):
        name = manifest["files"].get(_relative(label))
        if not isinstance(name, str) or not re.fullmatch(r"[0-9a-f]{64}\." + suffix, name):
            raise ValueError(f"Invalid frozen phosphorothioate input reference for {label!r}")
        if name not in files:
            files[name] = read(name)
            if sha256(files[name]).hexdigest() != name.split(".")[0]:
                raise ValueError(f"Frozen phosphorothioate input checksum differs for {label!r}")
        used.add(label)
        return root / name

    document = _decode(files["recipe.json"])
    inputs = _inputs(document, bind, mutations)
    if used != manifest["files"].keys() or files.keys() != {path.name for path in root.iterdir()}:
        raise ValueError("The frozen recipe and chemical input inventory differ")
    if any(read(name) != data for name, data in files.items()):
        raise ValueError("A frozen phosphorothioate input changed during reading")
    return manifest, document, inputs, files


def bound_phosphorothioate_closure(directory: Path, expected_sha256: str) -> tuple[dict, dict[str, bytes]]:
    """Return the reopened selections and the exact closure bytes from the same read."""
    _, _, inputs, files = _closure(directory, expected_sha256)
    return inputs, files


def read_phosphorothioate_closure(directory: Path, expected_sha256: str) -> dict:
    """Reopen a copied manifest and its original inputs without a run or mutable dataset."""
    return bound_phosphorothioate_closure(directory, expected_sha256)[0]


def phosphorothioate_closure_files(directory: Path, expected_sha256: str) -> dict[str, bytes]:
    """Return exact verified relative file names and bytes for an immutable standalone request."""
    return bound_phosphorothioate_closure(directory, expected_sha256)[1]


def phosphorothioate_manifest_path(reference) -> str:
    """Validate the compact run-local manifest reference without accessing a filesystem."""
    _fields(reference, ("anchor", "relative_path", "sha256", "size"), "run-local phosphorothioate reference")
    if (reference["anchor"] != "run" or reference["relative_path"] != _MANIFEST
            or not isinstance(reference["sha256"], str) or not _HASH.fullmatch(reference["sha256"])
            or type(reference["size"]) is not int or reference["size"] <= 0):
        raise ValueError("Invalid run-local phosphorothioate manifest reference")
    return _MANIFEST


def frozen_phosphorothioate_inputs(run: Path, report: dict) -> dict:
    """Reconcile the run-owned chemistry, effective card and PostMR mutation plan."""
    from .automr_input import AutoMRInputError, card_has_phosphorothioate_recipe, read_intent
    from .backbone import requested_backbone_policy
    from .phosphate import requested_op3_sites
    from .residue_aliases import RESIDUE_ALIASES

    plan = report.get("post_mr_plan", {})
    ref = plan.get("phosphorothioate_recipe") if isinstance(plan, dict) else None
    snapshot = run / "nasolve.input.txt"
    manifest_path = run / _MANIFEST
    if ref is None and not manifest_path.parent.exists() and not card_has_phosphorothioate_recipe(snapshot):
        if isinstance(plan, dict) and "phosphorothioate_recipe" in plan:
            raise ValueError("Missing frozen phosphorothioate reference")
        return {}
    manifest_path = run / phosphorothioate_manifest_path(ref)
    if resolve_artifact_path(ref, run) != manifest_path.resolve() or manifest_path.stat().st_size != ref["size"]:
        raise ValueError("Frozen phosphorothioate reference or checksum differs")
    if snapshot.is_symlink() or not snapshot.resolve().is_relative_to(run.resolve()):
        raise ValueError("The frozen phosphorothioate mutation card must be local to its run")
    try:
        card = read_intent(snapshot)
    except AutoMRInputError as exc:
        raise ValueError(f"Cannot read the frozen phosphorothioate mutation card: {exc}") from exc
    mutations = plan.get("mutations")
    if (not isinstance(mutations, dict)
            or not all(isinstance(entry, dict) and isinstance(entry.get("ligand_code"), str) for entry in mutations.values())
            or {site: entry.get("requested") for site, entry in mutations.items()} != card.mutations):
        raise ValueError("The frozen mutation card and post-MR mutation declarations differ")
    codes = {site: entry["ligand_code"] for site, entry in mutations.items()}
    if codes != {site: RESIDUE_ALIASES.get(token, token) for site, token in card.mutations.items()}:
        raise ValueError("The frozen mutation card and post-MR component identities differ")
    manifest, document, inputs, _ = _closure(manifest_path.parent, ref["sha256"], codes)
    if card.phosphorothioate_recipe != manifest["selector"]:
        raise ValueError("The frozen mutation card and phosphorothioate selector differ")
    allowed = requested_op3_sites(report)
    backbone = requested_backbone_policy(report)
    if (not card.op3_sites_explicit or card.allow_op3_sites != allowed or card.backbone_sites != backbone["sites"]
            or card.allow_unreviewed_backbone != backbone["allow_unreviewed"]):
        raise ValueError("The effective mutation card and post-MR terminal or backbone declarations differ")
    _check_mutations(document, codes, allowed, backbone["sites"])
    return inputs
