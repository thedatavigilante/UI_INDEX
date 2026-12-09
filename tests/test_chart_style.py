"""Locks for tools/chart_style.py, the legibility guard every figure uses."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import chart_style  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402


def test_font_floor_scales_with_width():
    small, wide = plt.figure(figsize=(8, 5)), plt.figure(figsize=(15, 5))
    assert chart_style.text_floor(small) == 10.0
    assert chart_style.text_floor(wide) == 13.0
    plt.close("all")


def test_enforce_min_font_raises_small_text_only():
    fig, ax = plt.subplots(figsize=(10, 5))
    tiny = ax.text(0, 0, "tiny", fontsize=6)
    big = ax.text(0, 0, "big", fontsize=20)
    chart_style.enforce_min_font(fig)
    assert tiny.get_fontsize() >= 9.5
    assert big.get_fontsize() == 20
    plt.close(fig)


def test_dollar_signs_are_not_mathtext():
    assert matplotlib.rcParams["text.parse_math"] is False


def test_spread_positions_keeps_min_gap_and_order():
    vals = [3.8, 3.6, 5.4]
    out = chart_style.spread_positions(vals, min_gap=0.5)
    ordered = sorted(out)
    assert all(b - a >= 0.5 - 1e-9 for a, b in zip(ordered, ordered[1:]))
    assert out[1] < out[0] < out[2]  # original ranking preserved
