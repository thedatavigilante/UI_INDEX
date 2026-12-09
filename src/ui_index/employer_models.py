"""Employer Contribution Gap Calculator

Calculates the per-employee employer contribution gap caused by frozen SUI taxable wage bases.

The logic: If the SUI wage base had kept pace with average wage growth since 2010,
employers would be contributing more per worker. The gap is the difference between
what they *should* pay (inflation-adjusted base) and what they *do* pay (frozen base).

Key outputs:
- Per-employee gap ($/worker/year)
- Aggregate trust fund shortfall ($/state/year)
- Percentage of underfunding

Data sources:
- BLS average annual wages (QCEW) by state
- State DOL statutory SUI taxable wage bases
- BLS covered employment counts
"""
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict

ROOT = Path(__file__).resolve().parents[2]
SUI_RATES_PATH = ROOT / "data" / "sui_rates.json"
BASELINES_PATH = ROOT / "data" / "dmv_macro_baselines.csv"
EMPLOYMENT_PATH = ROOT / "data" / "qcew_covered_employment.json"

_STATE_NAMES = {"MD": "Maryland", "VA": "Virginia", "DC": "District of Columbia"}

# Tier-3 fallback inputs for the 2026 row: (statutory_base, avg_wage, covered_emp).
# These are the original June 2026 estimates, kept so the model runs with no data files.
_HARDCODED_2026_INPUTS = {
    "MD": (8500, 72800, 2840000),
    "VA": (8000, 68200, 3920000),
    "DC": (9000, 112400, 760000),
}

# Documented fallback values (DOL averages) — used when sui_rates.json is absent
_HARDCODED_FALLBACK = {
    "MD": {2010: 0.031, 2018: 0.023, 2026: 0.026},
    "VA": {2010: 0.028, 2018: 0.014, 2026: 0.019},
    "DC": {2010: 0.024, 2018: 0.019, 2026: 0.021},
}
DEFAULT_SUI_RATE = 0.025  # Fallback if state/year not found


def _load_sui_rates() -> Dict[str, Dict[int, float]]:
    """Load SUI rates from data/sui_rates.json, falling back to hardcoded values."""
    if SUI_RATES_PATH.exists():
        with open(SUI_RATES_PATH) as f:
            data = json.load(f)
        raw = data.get("rates", {})
        # JSON keys are strings; convert year keys to int
        return {state: {int(yr): rate for yr, rate in year_rates.items()}
                for state, year_rates in raw.items()}
    return _HARDCODED_FALLBACK


SUI_RATE_MATRIX = _load_sui_rates()


@dataclass
class SUIContributionGap:
    state: str
    year: int
    statutory_wage_base: float
    avg_annual_wage: float
    covered_employment: int
    # Calculated
    wage_base_as_pct_of_avg: float = 0.0
    expected_wage_base: float = 0.0  # If frozen at 2010 ratio
    per_employee_gap: float = 0.0
    aggregate_gap: float = 0.0
    sui_tax_rate: float = DEFAULT_SUI_RATE  # Dynamic DOL-sourced effective rate


def calculate_gap(state: str, year: int, statutory_base: float, avg_wage: float,
                  covered_emp: int, base_year: int = 2010, base_year_pct: float = None) -> SUIContributionGap:
    """
    Calculate the employer contribution gap for a given state and year.
    
    The gap assumes the wage base should have maintained the same ratio
    to average wages as it had in the base year (2010).
    """
    # If base_year_pct not provided, calculate from current statutory base / avg wage
    # This is the "current ratio" approach
    current_ratio = statutory_base / avg_wage if avg_wage > 0 else 0
    
    # Expected base if it kept pace with wage growth from a reference ratio
    # MD 2010: $8,500 base / ~$52,000 avg wage = ~16.3%
    # VA 2010: $8,000 base / ~$48,000 avg wage = ~16.7%
    # DC 2010: $9,000 base / ~$66,000 avg wage = ~13.6%
    reference_ratios = {
        "MD": 0.163,
        "VA": 0.167,
        "DC": 0.136,
    }
    
    ref_ratio = reference_ratios.get(state, current_ratio)
    expected_base = avg_wage * ref_ratio

    # Dynamic DOL-sourced effective SUI tax rate for this state/year
    effective_rate = SUI_RATE_MATRIX.get(state, {}).get(year, DEFAULT_SUI_RATE)
    if effective_rate == DEFAULT_SUI_RATE and (state not in SUI_RATE_MATRIX or year not in SUI_RATE_MATRIX.get(state, {})):
        print(f"⚠️  No DOL rate found for {state}/{year}, falling back to {DEFAULT_SUI_RATE:.1%}")

    # Per-employee gap = (expected_base - statutory_base) * effective_rate
    gap = (expected_base - statutory_base) * effective_rate
    aggregate = gap * covered_emp

    return SUIContributionGap(
        state=state,
        year=year,
        statutory_wage_base=statutory_base,
        avg_annual_wage=avg_wage,
        covered_employment=covered_emp,
        wage_base_as_pct_of_avg=current_ratio,
        expected_wage_base=expected_base,
        per_employee_gap=gap,
        aggregate_gap=aggregate,
        sui_tax_rate=effective_rate,
    )


def _load_2026_inputs() -> Dict[str, tuple]:
    """Return {state: (statutory_base, avg_wage, covered_emp, source_note)} for 2026.

    Tier 2: wages and wage bases from data/dmv_macro_baselines.csv (written by
    tools/fetch_bls_baselines.py from BLS QCEW) and covered employment from
    data/qcew_covered_employment.json. Tier 3: the hardcoded June 2026 estimates.
    Each value falls back independently, so a missing file never blanks a state.
    """
    import csv

    rows = {}
    if BASELINES_PATH.exists():
        with open(BASELINES_PATH, newline="") as f:
            for r in csv.DictReader(f):
                if str(r.get("Year")) == "2026":
                    rows[r["Jurisdiction"]] = r
    employment, emp_year = {}, None
    if EMPLOYMENT_PATH.exists():
        with open(EMPLOYMENT_PATH) as f:
            emp = json.load(f)
        employment, emp_year = emp.get("data", {}), emp.get("qcew_year")

    inputs = {}
    for state, (hc_base, hc_wage, hc_emp) in _HARDCODED_2026_INPUTS.items():
        name = _STATE_NAMES[state]
        row = rows.get(name, {})
        try:
            base = float(row["Taxable_Wage_Base"])
            wage = float(row["Avg_Annual_Wage"])
            wage_note = row.get("_wage_source") or "dmv_macro_baselines.csv"
        except (KeyError, TypeError, ValueError):
            base, wage, wage_note = hc_base, hc_wage, "hardcoded June 2026 estimate"
        emp_val = employment.get(name)
        if emp_val:
            emp_note = f"BLS QCEW {emp_year} covered employment"
        else:
            emp_val, emp_note = hc_emp, "hardcoded June 2026 estimate"
        inputs[state] = (base, wage, int(emp_val), f"wage: {wage_note}; employment: {emp_note}")
    return inputs


def generate_dmv_gaps() -> List[SUIContributionGap]:
    """Generate 2026 gaps for the DMV area from the best available inputs."""
    results = []
    for state, (base, wage, emp, note) in _load_2026_inputs().items():
        print(f"   {state} inputs — {note}")
        results.append(calculate_gap(state, 2026, base, wage, emp))
    return results


def save_report(gaps: List[SUIContributionGap], output_dir: Path = None):
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[2] / "data" / "political"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    from datetime import datetime
    output = {
        "_metadata": {
            "generated_by": "employer_contribution_gap.py",
            "generated_at": datetime.now().isoformat(),
            "cycle": 2026,
            "api_version": "v1",
            "reconciliation_status": "CALCULATED",
            "purpose": "Per-state gap between frozen statutory SUI wage base and expected wage-indexed base",
            "methodology": "Gap = (expected_wage_base - statutory_wage_base) × effective SUI tax rate × covered_employment. Expected base derived from 2010 wage-base-to-avg-wage ratio applied to 2026 avg wages.",
            "caveat": "2026 projection; statutory wage bases from state DOL statutes. Average wages and covered employment from the latest annual BLS QCEW (see dmv_macro_baselines.csv and qcew_covered_employment.json; hardcoded estimates if absent). All values are annual."
        },
        "data": [asdict(g) for g in gaps]
    }
    with open(output_dir / "employer_contribution_gap.json", "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"💾 Saved employer contribution gap report to {output_dir / 'employer_contribution_gap.json'}")
    return output_dir


if __name__ == "__main__":
    print("=" * 60)
    print("EMPLOYER CONTRIBUTION GAP ANALYSIS")
    print("=" * 60)
    
    gaps = generate_dmv_gaps()
    total_aggregate = 0
    
    for g in gaps:
        print(f"\n📍 {g.state} ({g.year})")
        print(f"   Statutory wage base: ${g.statutory_wage_base:,.0f}")
        print(f"   Avg annual wage: ${g.avg_annual_wage:,.0f}")
        print(f"   Base as % of avg wage: {g.wage_base_as_pct_of_avg:.1%}")
        print(f"   Expected base (2010 ratio): ${g.expected_wage_base:,.0f}")
        print(f"   Per-employee gap: ${g.per_employee_gap:,.2f}/year")
        print(f"   Covered employment: {g.covered_employment:,}")
        print(f"   💰 AGGREGATE GAP: ${g.aggregate_gap:,.0f}/year")
        total_aggregate += g.aggregate_gap
    
    print(f"\n{'=' * 60}")
    print(f"TOTAL DMV AGGREGATE SHORTFALL: ${total_aggregate:,.0f}/year")
    print(f"{'=' * 60}")
    
    save_report(gaps)
