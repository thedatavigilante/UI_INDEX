"""Shared legibility guard for every matplotlib figure in tools/.

Importing this module patches ``Figure.savefig`` so that, just before a figure
is written, no text in it is smaller than a floor tied to the figure's width.

Why: the site shows each PNG at the width of its card (about 1,000 px on a
desktop, 300-330 px on a phone). A 13-inch figure with 8 pt tick labels comes
out at roughly 8 px on a desktop, which is below the 12 px legibility target in
the gap analysis (R3). The floor keeps on-screen text at or above ~11 px on a
desktop; phones get a tap-to-enlarge link to the full-size PNG instead.

Use:  ``import chart_style  # noqa: F401``  near the top of a generate_*.py.
"""
from __future__ import annotations

import matplotlib
from matplotlib.figure import Figure
from matplotlib.text import Text

#: points of text per inch of figure width (13 in wide -> 12.4 pt floor)
FLOOR_PT_PER_IN = 0.95
FLOOR_MIN_PT = 10.0
FLOOR_MAX_PT = 13.0


def text_floor(fig: Figure) -> float:
    width_in = fig.get_size_inches()[0]
    return max(FLOOR_MIN_PT, min(FLOOR_MAX_PT, FLOOR_PT_PER_IN * width_in))


def enforce_min_font(fig: Figure, floor: float | None = None) -> int:
    """Raise every visible text artist in ``fig`` to at least ``floor`` points.

    Returns how many text artists were enlarged.
    """
    floor = text_floor(fig) if floor is None else floor
    fig.canvas.draw()  # materialise tick labels so findobj sees them
    changed = 0
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        if t.get_fontsize() < floor:
            t.set_fontsize(floor)
            changed += 1
    return changed


# Dollar signs are data here, never TeX: "$359 -> $444" must not turn into
# italic math. No generator uses mathtext on purpose.
matplotlib.rcParams["text.parse_math"] = False

_original_savefig = Figure.savefig


def _savefig_with_floor(self: Figure, *args, **kwargs):
    if not getattr(self, "_skip_font_floor", False):
        enforce_min_font(self)
    return _original_savefig(self, *args, **kwargs)


if not getattr(Figure.savefig, "_ui_index_floor", False):
    _savefig_with_floor._ui_index_floor = True  # type: ignore[attr-defined]
    Figure.savefig = _savefig_with_floor  # type: ignore[method-assign]

__all__ = ["enforce_min_font", "text_floor", "matplotlib"]


def spread_positions(values, min_gap):
    """Return label y-positions near ``values`` but at least ``min_gap`` apart.

    Keeps input order. Used for end-of-line labels so two lines that finish close
    together (e.g. 3.8% and 3.6%) get readable, non-overlapping labels.
    """
    order = sorted(range(len(values)), key=lambda i: values[i])
    placed = [0.0] * len(values)
    prev = None
    for i in order:
        y = values[i] if prev is None else max(values[i], prev + min_gap)
        placed[i] = y
        prev = y
    # re-centre the stack on the data so labels don't drift upward
    shift = (sum(placed) - sum(values)) / len(values)
    return [p - shift for p in placed]
