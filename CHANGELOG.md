# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - 2026-12-09

### Changed
- Narrative figures recomputed with BLS QCEW 2025 wages and covered employment: WBI MD 10.4%, VA 10.0%, DC 7.0% (was 11.7%, 11.7%, 8.0%); estimated DMV shortfall $899.5M/year (was $601.3M). First-edition values are kept in a dated update note on the site and in the README.
- Unemployment rates: US 4.0% (November 2026); DC 5.4%, MD 3.8%, VA 3.6% (October 2026, preliminary).
- `employer_models.py` reads wages from `dmv_macro_baselines.csv` and employment from `data/qcew_covered_employment.json`, with the June 2026 estimates as the hardcoded fallback. The refresh job now recomputes the gap.

### Fixed (phone and desktop layout, chart labelling)
- Every matplotlib figure now passes through `tools/chart_style.py`: text is raised to a floor tied to figure width (10-13 pt), so labels stay about 11 px or larger on a desktop card. Dollar signs no longer render as TeX math (fig 15 and 17 labels were garbled).
- Axis titles with units added where missing (figs 04-09, 12, 14-17, 23-26); dollar axes use $ and thousands separators.
- Overlap and clipping fixed: fig 05 value label vs. total badge, fig 08 title vs. subtitle, fig 09/16/23/14C end labels (now spread apart), fig 10 names at the plot edge, fig 12 rotated names, fig 13/20/17/25 legends over data, fig 15 stacked labels, fig 19 colorbar captions, fig 22 badge over the needle hub, fig 26 stacked member names.
- Fig 14 is now three stacked panels (reads on a phone) and its panel A legend no longer implies the crimson colour means BAI for every state.
- Fig 24 no longer uses twin y-axes: SUI rate and wage base % are separate rows with one shared scale per row.
- Fig 10 states its sample size and that r = -0.35 with n = 7 is not statistically significant, instead of "Pattern detected".
- Interactive charts: responsive Plotly config, legend under the plot, axis titles on every axis, and the generator no longer crashes on the refreshed `employer_contribution_gap.json` format (figs 05-07 had stopped regenerating).
- Pages: no sideways scrolling at 375 px (methodology and political tables overflowed by 37-83 px), tables scroll inside their own box, 12 px minimum for small labels on phones, one-row swipeable nav, every figure links to its full-size PNG ("Tap to open full size"), and all 26 figures have alt text that names the chart type and what it shows (`css/responsive.css`).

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
