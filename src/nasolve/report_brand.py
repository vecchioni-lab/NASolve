"""The official NASolve mark for self-contained reports."""
from importlib.resources import files


def report_mark() -> str:
    """Embed Split beside visible NASolve text, including on offline workstations."""
    svg = files("nasolve").joinpath("data/nasolve.svg").read_text(encoding="utf-8")
    # HTML supplies the SVG namespace. Keep the report free of external URLs.
    return svg.strip().replace(
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"',
        '<svg class="nasolve-mark" width="26" height="26" aria-hidden="true" focusable="false" '
        'style="vertical-align:middle;margin-right:8px;color:var(--nasolve-ink,#087367)"',
    ).replace('"#087367"', '"currentColor"')


def report_template(name: str) -> str:
    """Expand just the trusted header before inserting user labels or scene data."""
    page = files("nasolve").joinpath("data", name).read_text(encoding="utf-8")
    return page.replace("__NASOLVE_MARK__", report_mark(), 1)
