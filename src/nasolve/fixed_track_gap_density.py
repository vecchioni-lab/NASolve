"""Sample signed density on the measured flanks of proposed centre and sticky-end nicks."""
from __future__ import annotations

from math import dist
from pathlib import Path

from .fixed_track_register import _model_residues
from .model_assessment import file_sha256
from .nick_catcher import _atoms_by_name, _compatible_atoms, _difference_grid, _read_model


def sticky_opening_locations(openings: list[dict]) -> dict:
    """Group coincident directed oxygen segments after applying each row's image."""
    # Numerical allowance for crystal-coordinate round trips, in angstroms.
    # A location is compact at both ends even when successive rows are close.
    tolerance = 1e-6
    ends = [(row["points"]["O3"]["xyz_A"], row["points"]["O5"]["xyz_A"]) for row in openings]
    groups: list[list[int]] = []
    for index, (o3, o5) in enumerate(ends):
        for group in groups:
            if all(dist(o3, ends[i][0]) <= tolerance and dist(o5, ends[i][1]) <= tolerance for i in group):
                group.append(index)
                break
        else:
            groups.append([index])
    return {"frame": "fixed_input_model_cartesian", "tolerance_A": tolerance,
            "named_opening_count": len(openings), "location_count": len(groups), "opening_indices": groups}


class FixedTrackGapMap:
    """One fixed input map, reused for every assignment of the physical duplex tracks."""

    def __init__(self, model_path: Path, map_path: Path, scan: dict):
        import gemmi
        import numpy as np

        paths = {"model": Path(model_path), "coefficients": Path(map_path)}
        self.sources = {role: dict(scan["sources"][role]) for role in paths}
        for role, path in paths.items():
            if file_sha256(path) != self.sources[role]["sha256"]:
                raise ValueError(f"Gap measurement {role} differs from the phosphate screen")
        self.gemmi, self.np = gemmi, np
        structure, model = _read_model(paths["model"], scan["model_number"], gemmi)
        self.model_number = model.num
        self._model = model
        self._operators = {op.triplet() for op in structure.find_spacegroup().operations()}
        self._residues = None
        self._atoms = {}
        meta = scan["map"]
        self.grid, self.meta = _difference_grid(structure, gemmi.read_mtz_file(str(paths["coefficients"])),
                                                meta["amplitude"], meta["phase"], meta["dataset_id"], gemmi, np)
        if self.meta != {k: meta.get(k) for k in self.meta}:
            raise ValueError("Gap map grid, coefficients or normalization differ from the phosphate screen")
        self.cell = structure.cell if structure.cell.explicit_matrices else self.grid.unit_cell
        for role, path in paths.items():
            if file_sha256(path) != self.sources[role]["sha256"]:
                raise ValueError(f"Gap measurement {role} changed while loading inputs")

    def _flank(self, row, names, operation=None):
        key, alt = tuple(row["model"]), row["altloc"]
        if self._residues is None:
            self._residues = _model_residues(self._model, self.gemmi)
        if key not in self._atoms:
            self._atoms[key] = _atoms_by_name(self._residues[key][0])
        points = {}
        for name in names:
            selected = [a for a in _compatible_atoms(self._atoms[key], name, alt) if a.occ > 0]
            if not selected and name == "P":
                continue
            if len(selected) != 1:
                raise ValueError(f"Expected one occupied {name} at author site {key}, conformer {alt!r}")
            coord = selected[0].pos
            if operation is not None:
                frac = self.cell.fractionalize(coord)
                moved = operation.apply_to_xyz(frac.tolist())
                coord = self.cell.orthogonalize(self.gemmi.Fractional(*moved))
            points[name] = self.np.array(coord.tolist(), dtype=float)
        return points

    def _reading(self, xyz):
        frac = self.cell.fractionalize(self.gemmi.Position(*xyz))
        value = self.grid.interpolate_value(frac)
        return {"xyz_A": xyz.tolist(), "sigma": (value - self.meta["mean"]) / self.meta["sigma"]}

    def _gap(self, first, last, operator):
        np = self.np
        if self.gemmi.Op(operator).wrap().triplet() not in self._operators:
            raise ValueError("Opening operator is outside the input space group")
        up = self._flank(first, ("O3'", "C1'"))
        down = self._flank(last, ("O5'", "C1'", "P"), self.gemmi.Op(operator))
        o3, o5 = up["O3'"], down["O5'"]
        mid = (o3 + o5) / 2
        xyz = {"O3": o3, "O5": o5, "upstream_C1": up["C1'"], "downstream_C1": down["C1'"],
               "midpoint": mid, "source_P": down.get("P"),
               "lateral_plus_2A": None, "lateral_minus_2A": None}
        chord = o5 - o3
        length = float(np.linalg.norm(chord))
        if length > 1e-8:
            axis = chord / length
            v1, v2 = up["C1'"] - o3, down["C1'"] - o5
            for direction in (v1 + v2, v1, v2):
                normal = direction - axis * np.dot(axis, direction)
                norm = float(np.linalg.norm(normal))
                if norm > 1e-8:
                    xyz["lateral_plus_2A"] = mid + 2 * normal / norm
                    xyz["lateral_minus_2A"] = mid - 2 * normal / norm
                    break
        sites = {k: {key: row[key] for key in ("model", "altloc", "source_drawing", "target_drawing",
                                                "target_linear")} for k, row in (("O3", first), ("O5", last))}
        points = {k: self._reading(v) if v is not None else None for k, v in xyz.items()}
        return {"ends": sites, "operator_on_O5": operator, "O3_O5_A": length, "points": points}

    def measure(self, preview: dict, junctions: dict | None) -> dict:
        """Measure both centre hypotheses and both directions of each eligible whole-tip mate."""
        if (preview["sources"]["model"]["sha256"] != self.sources["model"]["sha256"]
                or preview["model_number"] != self.model_number):
            raise ValueError("Preview model differs from the phosphate screen")
        if junctions and (junctions["source_model"]["sha256"] != self.sources["model"]["sha256"]
                or junctions["target_centre_start"] != preview["target_centre_start"]
                or junctions["target_rod_to_source_rod"] != preview["target_rod_to_source_rod"]
                or junctions.get("sources", preview["sources"]) != preview["sources"]):
            raise ValueError("Junction register or model differs from the gap preview")
        linear = {tuple(r["target_linear"]): r for r in preview["sites"]}
        source = {tuple(r["source_drawing"]): r for r in preview["sites"]}
        centre = preview["centre"]
        sizes = {k: len(s) for k, s in preview["target_sequences"].items()}
        start = preview["source_centre_start"]
        source_last = (start - 2) % sizes[centre] + 1
        old = self._gap(source[centre, source_last], source[centre, start], "x,y,z")
        target = self._gap(linear[centre, sizes[centre]], linear[centre, 1], "x,y,z")
        sticky = (junctions or {}).get("sticky_ends") or {}
        contacts = sticky.get("topostitch") or {}
        parent_digest = self.sources["model"]["sha256"]
        seed = (junctions or {}).get("seed")
        mate_digest = seed["written_model"]["sha256"] if seed else parent_digest
        if contacts:
            carrier = sticky.get("carrier") or {}
            if (contacts.get("source_model_sha256") != carrier.get("carrier_sha256", mate_digest)
                    or carrier.get("source_sha256", mate_digest) != mate_digest
                    or contacts.get("contact_assessment", {}).get("authoritative_model_sha256", mate_digest) != mate_digest):
                raise ValueError("Sticky mate observations are bound to a different coordinate model")
        ends = {e["end_id"]: e for e in contacts.get("coordinate_assessment", {}).get("assignments", [])}
        measured, unavailable, visited = [], [], set()
        for candidate in contacts.get("periodic_screening", {}).get("candidates", []):
            a, b = candidate["ends"]
            for donor, acceptor, image_key in ((a, b, "target_image"), (b, a, "reciprocal_image")):
                op = candidate[image_key]["operator_xyz"]
                if (donor, acceptor, op) in visited:
                    continue
                visited.add((donor, acceptor, op))
                up = ends[donor]["terminal_pair"][1]
                down = ends[acceptor]["overhang_sites"][0]
                origin = {"end_pair": [donor, acceptor], "candidate_index": candidate["candidate_index"],
                          "operator_on_O5": op}
                if (up["residue_number"] != sizes[up["chain"]] or down["residue_number"] != 1
                        or up.get("insertion_code") or down.get("insertion_code")):
                    unavailable.append({**origin, "reason": "Assigned flanks do not both terminate their target strands"})
                    continue
                measured.append({**origin, **self._gap(linear[up["chain"], up["residue_number"]],
                                                       linear[down["chain"], 1], op)})
        return {"schema": "nasolve.fixed-track-gap-density/1", "sources": self.sources, "map": self.meta,
                "model_number": self.model_number, "target_rod_to_source_rod": preview["target_rod_to_source_rod"],
                "target_centre_start": preview["target_centre_start"], "coordinate_source": "fixed_input_model",
                "source_centre_opening": old, "target_centre_opening": target,
                "sticky_mate_model_sha256": mate_digest if contacts else None,
                "sticky_status": sticky.get("status", "unassessed"), "sticky_reason": sticky.get("reason"),
                "sticky_openings": measured, "sticky_locations": sticky_opening_locations(measured),
                "unmeasured_directions": unavailable}
