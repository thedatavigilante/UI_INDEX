# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - 2026-12-09

### Changed
- Narrative figures recomputed with BLS QCEW 2025 wages and covered employment: WBI MD 10.4%, VA 10.0%, DC 7.0% (was 11.7%, 11.7%, 8.0%); estimated DMV shortfall $899.5M/year (was $601.3M). First-edition values are kept in a dated update note on the site and in the README.
- Unemployment rates: US 4.0% (November 2026); DC 5.4%, MD 3.8%, VA 3.6% (October 2026, preliminary).
- `employer_models.py` reads wages from `dmv_macro_baselines.csv` and employment from `data/qcew_covered_employment.json`, with the June 2026 estimates as the hardcoded fallback. The refresh job now recomputes the gap.

## [1.0.0] - 2026-06-11

### Added
- Initial release: BAI, WBI, MIPI, Housing Gap indices for DC, MD, VA
- 13 static visualization charts (matplotlib)
- 2 interactive Jupyter notebooks (root level)
- 4 additional notebooks in `/notebooks/` directory (elite stack)
- 4-page GitHub Pages portfolio site (index, political, methodology, about)
- 11 interactive Plotly charts in `/interactive/`
- County-level Folium choropleth map (`maps/dmv_counties.html`)
- Streamlit dashboard with 5 tabs
- Monthly data refresh GitHub Action (`data_refresh.yml`)
- CI/CD validation workflow (`validate.yml`) — pytest + data integrity checks
- FEC API integration with cycle-filtered 2024 data
- Political accountability layer (Congress.gov + Census ACS enrichment)
- Real Value Index (RVI) — inflation-adjusted benefit values
- Cross-index severity assessment banner
- Lawmaker salary vs. UI benefit contrast table

### Data Sources
- BLS QCEW, LAUS, CPI-U
- DOL ETA-5159
- HUD FMR
- FEC API (2024 cycle)
- Census ACS
- Congress.gov
- USASpending.gov
- FRED (St. Louis Fed)
