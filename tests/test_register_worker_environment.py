"""The dispatcher supplies binary libraries. The installed wheel supplies NASolve."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

import nasolve


@pytest.mark.parametrize("script", ["register_recovery_native.py", "register_path_recovery_native.py"])
def test_script_loads_own_package_without_importing_other_runtime_extensions(tmp_path, script):
    for dep in ("gemmi", "numpy", "scipy"):
        pytest.importorskip(dep)
    package = Path(nasolve.__file__).parent
    outside = tmp_path / "other Python" / "site-packages"
    worker_dir = outside / "nasolve"
    worker_dir.mkdir(parents=True)
    # Import the actual sibling modules without copying a full installation.
    (worker_dir / "__init__.py").write_text(f"__path__.append({str(package)!r})\n")
    shutil.copyfile(package / script, worker_dir / script)
    for name in ("gemmi", "numpy", "scipy"):
        (outside / (name + ".py")).write_text("raise ImportError('wrong Python binary')\n")
    check = """
from pathlib import Path
import runpy, sys
script = Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script))
import nasolve, gemmi, numpy, scipy
assert Path(nasolve.__file__).parent == script.parent
assert script.parent not in map(Path, sys.path)
assert script.parent.parent not in map(Path, sys.path)
"""
    process = subprocess.run([sys.executable, "-I", "-B", "-c", check, str(worker_dir / script)],
                             cwd=tmp_path, capture_output=True, text=True, timeout=45)
    assert process.returncode == 0, process.stderr
