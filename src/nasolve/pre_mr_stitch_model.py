"""Build the ordered experimental strands on a proposed reciprocal crossover register."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .config import load_config
from .coot_runtime import discover_coot, installation_from_candidate
from .postmr import MutationAction, construct_postmr_model
from .pre_mr_pose import report_bytes, write_new_outputs
from .pre_mr_scaffold import _checks, _mutations, _read_product, _validated_residue, _write_seed
from .pre_mr_slice import _label, _physical_site
from .pre_mr_stitch import read_register


def build_stitch_model(register, physical_model, offset, output, *, coot=None):
    """Preserve physical identities and ends while assigning each nucleotide its new coordinate site."""
    if output.exists() or output.is_symlink():
        raise ValueError(f"Choose a new stitch-model output directory. {output} already exists.")
    if physical_model.is_symlink() or not physical_model.is_file():
        raise ValueError("Supply a complete physical-strand coordinate PDB.")
    record, strands, files = read_register(register)
    choices = {choice["offset"]: choice for choice in record["alternatives"]}
    if type(offset) is not int or offset not in choices:
        raise ValueError("Select a stitch offset of -1, 0 or +1.")
    choice = choices[offset]
    if choice["status"] == "UNAVAILABLE":
        raise ValueError(choice["reason"])
    source_bytes = physical_model.read_bytes()
    if any(row.startswith((b"ANISOU", b"SIGUIJ")) for row in source_bytes.splitlines()):
        raise ValueError("The stitch constructor accepts isotropic PDB displacement parameters.")
    with TemporaryDirectory() as folder:
        source = Path(folder) / "physical.pdb"
        source.write_bytes(source_bytes)
        atoms = _read_product(source, strands)
    hosts = {site: site for site in atoms}
    for pair in choice["changed_pairs"]:
        hosts[_physical_site(pair["partner_site"], strands)] = _physical_site(pair["previous_partner"], strands)
    if set(hosts.values()) != set(atoms):
        raise ValueError("Every coordinate site must be occupied exactly once by the traced strands.")
    sites, codes, actions, routes = {}, {}, [], {}
    for chain, sequence in strands.items():
        routes[chain] = []
        for i, base in enumerate(sequence, 1):
            site = chain, i
            host_chain, host_i = host = hosts[site]
            before = "D" + strands[host_chain][host_i - 1]
            sites[site], codes[site] = atoms[host], before
            _validated_residue(before, sites[site], i)
            routes[chain].append(_label(host))
            if before != "D" + base:
                actions.append(MutationAction(_label(site), before, "D" + base, "coot-mutate-base"))
    output.mkdir()
    native = output / "native"
    native.mkdir()
    seed, returned = native / "traced.pdb", native / "constructed.pdb"
    _write_seed(seed, strands, sites, codes)
    installation = None
    if actions:
        installation = installation_from_candidate(coot) if coot else discover_coot(load_config())
    construct_postmr_model(seed, tuple(actions), {}, returned,
                          coot_executable=installation.executable if installation else None,
                          coot_directory=native / "coot", timeout_seconds=300)
    # A long proposed link is an observation. The sequence, atom inventory,
    # end chemistry and retained sugar coordinates must still pass in full.
    geometry = _checks(returned, strands, sites, codes, measure_open_links=True)
    model = returned.read_bytes()
    result = {"schema": "nasolve.stitch-model/1", "offset": offset,
              "source_physical_model_sha256": sha256(source_bytes).hexdigest(),
              "register_sha256": sha256(files["register.json"]).hexdigest(),
              "target_sha256": record["target_sha256"], "physical_five_prime": record["physical_five_prime"],
              "physical_ends": record["physical_ends"], "physical_links": geometry["internal_links"],
              "sequences": strands, "coordinate_hosts_in_strand_order": routes,
              "crossovers_after": choice["all_crossovers_after"], "noncanonical_pairs": choice["noncanonical_pairs"],
              "base_substitutions": _mutations(actions), "coot_version": installation.version if installation else None,
              "geometry": geometry, "model_sha256": sha256(model).hexdigest()}
    write_new_outputs([(output / "construction.json", report_bytes(result)), (output / "model.pdb", model)])
    return result
