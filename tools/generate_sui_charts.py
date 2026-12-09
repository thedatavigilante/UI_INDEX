"""
Fig 2.2 — SUI Effective Tax Rate Decline (2010 / 2018 / 2026)
Fig 4.4 — Dual-Axis: SUI Rate × Wage Base % Erosion (twinx, per state)

Both charts use data that has full 3×3 coverage and is NEVER visualized elsewhere.
"""
import json
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import chart_style  # noqa: F401,E402  (legibility floor for every saved figure)
import matplotlib.ticker as mticker
from pathlib import Path

BG      = "#121212"
BG2     = "#1e1e1e"
GRID    = "#2a2a2a"
FG      = "#e8e8e8"
MUTED   = "#888888"
GREEN   = "#00FF41"
LIME    = "#BFFF00"
GOLD    = "#D4AF37"
CRIMSON = "#DC143C"
BLUE    = "#4aa8d8"
ORANGE  = "#F39C12"

YEARS  = [2010, 2018, 2026]
JURIS  = ["MD", "VA", "DC"]
STATE_COLORS = {"MD": BLUE, "VA": GREEN, "DC": GOLD}
JURI_FULL = {"DC": "District of Columbia", "MD": "Maryland", "VA": "Virginia"}

# ── Load SUI rates ─────────────────────────────────────────────────────────────
try:
    with open("data/sui_rates.json") as f:
        raw = json.load(f)
    sui_rates = raw["rates"]
except Exception as e:
    print(f"⚠ SUI fallback: {e}")
    sui_rates = {
        "MD": {"2010": 0.031, "2018": 0.023, "2026": 0.026},
        "VA": {"2010": 0.028, "2018": 0.014, "2026": 0.019},
        "DC": {"2010": 0.024, "2018": 0.019, "2026": 0.021},
    }

# ── Load macro baselines for WBI computation ──────────────────────────────────
try:
    with open("data/dmv_macro_baselines.csv") as f:
        rows = list(csv.DictReader(f))
    macro = {}
    for r in rows:
        abbr = "DC" if "Columbia" in r["Jurisdiction"] else r["Jurisdiction"][:2]
        macro[(abbr, int(r["Year"]))] = r
except Exception as e:
    print(f"⚠ Macro fallback: {e}")
    macro = {}

HARDCODED_WBI = {
    "DC": {2010: 12.2, 2018: 10.4, 2026: 8.0},
    "MD": {2010: 16.6, 2018: 13.9, 2026: 11.8},
    "VA": {2010: 16.5, 2018: 14.0, 2026: 11.8},
}

def wbi(abbr, year):
    key = (abbr, year)
    if key in macro:
        r = macro[key]
        return float(r["Taxable_Wage_Base"]) / float(r["Avg_Annual_Wage"]) * 100
    return HARDCODED_WBI[abbr][year]

output_dir = Path("figures")
output_dir.mkdir(exist_ok=True)

# ─────────────────────────────────────────────────────────────────────
# FIG 23 — SUI Effective Tax Rate Decline (dot-connected multi-line)
# ─────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5.5))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG2)

for abbr in JURIS:
    col  = STATE_COLORS[abbr]
    rates = [sui_rates[abbr][str(yr)] * 100 for yr in YEARS]

    ax.plot(YEARS, rates, color=col, linewidth=2.5, marker="o",
            markersize=9, markeredgecolor=BG, markeredgewidth=1.5,
            label=abbr, zorder=3)

    # Change annotation from 2010→2026
    delta = rates[-1] - rates[0]
    ax.text(2026.4, rates[-1],
            f"{'+' if delta > 0 else ''}{delta:.1f}pp",
            va="center", ha="left", fontsize=8.5, color=col, fontfamily="monospace")

# Point labels: left of each point, spread per year so close values never overlap
from chart_style import spread_positions
for k, yr in enumerate(YEARS):
    vals = [sui_rates[a][str(yr)] * 100 for a in JURIS]
    for a, v, yl in zip(JURIS, vals, spread_positions(vals, min_gap=0.13)):
        ax.text(yr - 0.5, yl, f"{v:.1f}%", ha="right", va="center", fontsize=8.5,
                fontweight="bold", color=STATE_COLORS[a], fontfamily="monospace")

ax.set_xlim(2007, 2029)
ax.set_xticks(YEARS)
ax.set_xticklabels(["2010", "2018", "2026"], color=FG, fontsize=11, fontfamily="monospace")
ax.set_xlabel("Year", color=MUTED, fontsize=10)
ax.set_ylabel("Effective employer SUI tax rate (% of taxable wages)", color=MUTED, fontsize=10)
ax.tick_params(colors=MUTED, labelsize=9, length=0)
ax.spines[:].set_color(GRID)
ax.grid(color=GRID, linewidth=0.5, linestyle="--", alpha=0.6, axis="y")

ax.set_title("Effective Employer SUI Tax Rate Decline — 2010 / 2018 / 2026",
             color=LIME, fontsize=13, fontweight="bold", fontfamily="monospace", pad=12)
ax.legend(facecolor=BG2, edgecolor=GRID, labelcolor=FG, fontsize=10, loc="upper right")

ax.text(0.5, -0.2,
        "Source: DOL ETA-5159 State UI Financial Data (effective rate = total contributions ÷ total taxable wages)\n"
        "Note: 2026 row uses 2023 data (latest full published year from DOL).",
        transform=ax.transAxes, ha="center", fontsize=7.5, color=MUTED, fontfamily="monospace")

plt.tight_layout()
plt.savefig(output_dir / "23_sui_rate_decline.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Saved figures/23_sui_rate_decline.png")

# ─────────────────────────────────────────────────────────────────────
# FIG 24 — Dual-Axis: SUI Rate × WBI (wage base %) per state, 3 panels
# ─────────────────────────────────────────────────────────────────────
# Two rows instead of twin y-axes: dual axes with different scales invite false
# comparisons (gap analysis R8). Row 1 = SUI rate, row 2 = wage base %, one shared
# scale per row so the three states compare directly.
fig, axes = plt.subplots(2, 3, figsize=(14, 8), sharey="row")
fig.patch.set_facecolor(BG)
fig.suptitle(
    "Trust Fund Double-Erosion: SUI Rate AND Wage Base Fraction Both Declining",
    color=LIME, fontsize=13, fontweight="bold", fontfamily="monospace", y=1.01
)

for ci, abbr in enumerate(JURIS):
    col = STATE_COLORS[abbr]
    rates  = [sui_rates[abbr][str(yr)] * 100 for yr in YEARS]
    wbis   = [wbi(abbr, yr) for yr in YEARS]
    for ri, (vals, colr, mk, ls) in enumerate([(rates, col, "o", "-"), (wbis, CRIMSON, "s", "--")]):
        ax = axes[ri][ci]
        ax.set_facecolor(BG2)
        ax.plot(YEARS, vals, color=colr, linewidth=2.5, linestyle=ls, marker=mk,
                markersize=8, markeredgecolor=BG, markeredgewidth=1.5, zorder=3)
        for yr, v in zip(YEARS, vals):
            ax.annotate(f"{v:.1f}%", xy=(yr, v), xytext=(0, 9), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8, color=colr,
                        fontfamily="monospace", fontweight="bold")
        ax.set_xlim(2006, 2030)
        ax.set_xticks(YEARS)
        ax.set_xticklabels(["2010", "2018", "2026"], color=FG, fontsize=10, fontfamily="monospace")
        ax.tick_params(colors=MUTED, labelsize=8.5, length=0)
        ax.spines[:].set_color(GRID)
        ax.grid(color=GRID, linewidth=0.5, linestyle="--", alpha=0.5, axis="y")
        ax.margins(y=0.25)
        if ri == 0:
            ax.set_title(abbr, color=col, fontsize=13, fontweight="bold", fontfamily="monospace", pad=8)
        if ri == 1:
            ax.set_xlabel("Year", color=MUTED, fontsize=9)
        if ci == 0:
            ax.set_ylabel(["Effective SUI tax rate (%)", "Wage base as % of avg wage"][ri],
                          color=MUTED, fontsize=9)

fig.text(0.5, -0.04,
         "Both metrics declining simultaneously = compounding trust fund starvation.\n"
         "Source: DOL ETA-5159 (SUI rates) · BLS QCEW (avg wages) · State DOL (wage base statutes)",
         ha="center", fontsize=7.5, color=MUTED, fontfamily="monospace")

plt.tight_layout()
plt.savefig(output_dir / "24_sui_wagbase_dual.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Saved figures/24_sui_wagbase_dual.png")

print("\n✅ Both SUI charts generated.")
