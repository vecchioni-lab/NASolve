"""Distance screen for intended O3′–P steps before a geometry trial."""
import math


DEFAULT_MAX_A = 6.5
ROUTINE_A = 4.


def add_stitch_option(parser):
    parser.add_argument("--stitch-max", type=float, metavar="ANGSTROMS",
                        help=f"maximum starting O3′–P gap for a geometry trial (default {DEFAULT_MAX_A:g} Å, "
                             f"caution above {ROUTINE_A:g} Å). Does not fit atoms or change Phenix.")


def stitch_window(maximum):
    maximum = DEFAULT_MAX_A if maximum is None else maximum
    if not math.isfinite(maximum) or maximum <= 0:
        raise ValueError("Supply a positive finite starting distance in Å for --stitch-max.")
    return {"maximum_A": maximum, "routine_through_A": ROUTINE_A, "ordinary_recognition_A": 3.}


def gap_class(distance, window):
    """Classify the initial separation only, before rounding or any geometry checks."""
    if distance is None:
        return "UNMEASURED"
    if not math.isfinite(distance) or distance < 0:
        raise ValueError("Invalid O3′–P distance.")
    if distance > window["maximum_A"]:
        return "OVER_LIMIT"
    return "CAUTION" if distance > window["routine_through_A"] else "ROUTINE"
