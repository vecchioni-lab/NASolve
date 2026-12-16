"""Small phenix.python worker for the saved refinement map. No model or Fmodel input."""
import hashlib
import json
import math
from pathlib import Path


def _map(array, selection):
    import numpy as np

    indices = np.asarray(list(array.indices()), dtype="<i4")
    if (array.anomalous_flag() or len(indices) != selection["count"] or
            hashlib.sha256(indices[np.lexsort(indices.T[::-1])].tobytes()).hexdigest()
            != selection["indices_sha256"]):
        raise ValueError("Native and MTZ coefficient indices differ.")
    if not np.allclose(array.unit_cell().parameters(), selection["cell"], atol=0.001, rtol=0):
        raise ValueError("Native and MTZ coefficient cells differ.")
    gridding = array.crystal_gridding(resolution_factor=0.25)
    if math.prod(gridding.n_real()) > 64_000_000:
        raise ValueError("Fourfold FFT exceeds the local viewer's grid budget.")
    fft = array.fft_map(crystal_gridding=gridding)
    return fft.apply_sigma_scaling().real_map_unpadded()


def render(request):
    import numpy as np
    from iotbx import reflection_file_reader
    from scitbx import iso_surface
    from scitbx.array_family import flex
    from map_coefficients import describe_complex_array, select_complex_array

    selection = request["selection"]
    extent = np.array(request["extent"], dtype=float)
    origin = np.array(request["center"]) - extent / 2
    shape = tuple(int(2 * n) + 1 for n in extent)
    arrays = reflection_file_reader.any_reflection_file("coefficients.mtz").as_miller_arrays(
        merge_equivalents=False)
    layers, samples, headers = [], {}, []
    n_vertices = n_triangles = 0
    for kind, amplitude, phase in selection["columns"]:
        coeff = select_complex_array(arrays, [amplitude, phase])
        header = describe_complex_array(coeff)
        grid = _map(coeff, selection)
        header["grid"] = list(grid.all())
        headers.append(header)
        cell = coeff.unit_cell()

        def sample(xyz):
            return float(grid.eight_point_interpolation(cell.fractionalize(tuple(xyz))))

        samples[kind] = [sample(xyz) for xyz in request["positions"]]
        local = flex.double(flex.grid(shape))
        for i in np.ndindex(shape):
            local[i] = sample(origin + np.array(i) * 0.5)
        if not all(math.isfinite(v) for v in local):
            raise ValueError("Nonfinite map samples.")
        levels = range(2, 13) if kind == "2mFo-DFc" else (*range(-12, -2), *range(3, 13))
        for tick in levels:
            mesh = iso_surface.triangulation(local, tick / 2, tuple(extent), periodic=False)
            n_vertices += len(mesh.vertices)
            n_triangles += len(mesh.triangles)
            if n_vertices > 250_000 or n_triangles > 500_000:
                raise ValueError("Too many contour vertices. Choose a smaller group of sites.")
            vertices = np.asarray(list(mesh.vertices), dtype=float).reshape(-1, 3)
            triangles = np.asarray(list(mesh.triangles), dtype=int)
            layers.append(dict(type=kind, level=tick / 2, triangles=triangles.ravel().tolist(),
                               vertices=np.round(vertices + origin, 4).ravel().tolist()))
    return dict(layers=layers, samples=samples, headers=headers)


if __name__ == "__main__":
    result = render(json.loads(Path("sites.json").read_bytes()))
    Path("contours.json").write_text(
        json.dumps(result, allow_nan=False, separators=(",", ":")), encoding="utf-8")
