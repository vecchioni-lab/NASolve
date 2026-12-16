"""Ship the same two command references used by the checkout renderer."""
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithGuide(build_py):
    def run(self):
        super().run()
        if self.editable_mode:
            return
        dest = Path(self.build_lib) / "nasolve" / "data"
        self.mkpath(str(dest))
        for source in ("docs/current-behavior.json", "scripts/render_command_guide.html"):
            self.copy_file(source, str(dest / Path(source).name))


setup(cmdclass={"build_py": BuildWithGuide})
