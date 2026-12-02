# NAV loan and subscription line stress models

![CI](https://github.com/narasimhamungi/fund-finance-stress-models/actions/workflows/ci.yml/badge.svg)

Stress models for the two main fund-finance facilities: **NAV loans**, secured on a fund's portfolio, and **subscription lines**, secured on investors' uncalled commitments. Each model shows how the lender's protections (LTV covenants, cash sweeps, borrowing-base eligibility) behave when the portfolio falls or investors drop out. A third model computes a real closed-end fund's statutory asset coverage and reproduces the figure it reported.

> Inputs in `examples/` are **hypothetical and illustrative**, except `cef_coverage_csq_fy2021.json`, which is taken
> from a public filing (source inside the file). They are not observed market terms, not advice,
> and not any rating agency's methodology.

[![One-page overview](docs/overview.png)](docs/overview.pdf)

Results on the shipped inputs are in `outputs/` (`nav/nav_summary.md`, `subline/subline_summary.md`, `coverage_csq_fy2021/coverage_summary.md`) and summarised on the overview page.

## What is in it

- **NAV facility:** eligible NAV after a single-asset cap and an optional top-N limit, LTV, a diversity covenant, the uniform drawdown to the sweep and breach levels, the cure amount, and scenarios that write off the largest assets.
- **Subscription line:** borrowing base by investor category, availability, mandatory prepayment, uncalled-capital coverage, and scenarios where investors are excluded or default.
- **Closed-end fund asset coverage:** a section 18 calculator that reproduces a real fund's reported coverage, and a memo on the tests, preferred-share covenants and remedies ([`docs/cef_coverage_memo.md`](docs/cef_coverage_memo.md)).
- **Excel twin of the NAV model** ([`excel/nav_facility_stress.xlsx`](excel/nav_facility_stress.xlsx)): formulas, an input sheet, consistency checks and a cross-check against Python. A regression suite of 48 cases (shipped configs, 10 edge cases, 36 seeded random cases) runs the workbook in LibreOffice 24.2 and passes 912 of 912 checks ([`excel/regression/`](excel/regression/)).
- An explainer comparing subscription lines and NAV loans (collateral, advance rates, covenants), with sources: [`docs/explainer.md`](docs/explainer.md).
- Unit tests and CI.
- Not built: a VBA harness that runs the same cases inside Excel. It is specified with acceptance tests in [`docs/vba_regression_harness.md`](docs/vba_regression_harness.md).

## Run it

```bash
pip install -e ".[test]"
pytest -q
fund-finance-lab nav --config examples/nav_facility_hypothetical.json --out outputs/nav
fund-finance-lab subline --config examples/subscription_line_hypothetical.json --out outputs/subline
fund-finance-lab nav --config examples/nav_facility_covenants_hypothetical.json --out outputs/nav_covenants
fund-finance-lab coverage --config examples/cef_coverage_csq_fy2021.json --out outputs/coverage_csq_fy2021
python excel/build_nav_workbook.py   # optional: rebuild the workbook (needs openpyxl)
fund-finance-lab regression-cases    # rebuild excel/regression/cases.csv after any model change
python excel/regression/run_libreoffice.py   # optional: evaluate the workbook on every case (needs LibreOffice)
fund-finance-lab verify-log --log excel/regression/libreoffice_log.csv
python scripts/build_overview.py     # the one-page overview in docs/
```

Each run writes CSVs and a summary (`nav_summary.md`, `subline_summary.md`). To model a different facility, copy an
example file and change the inputs; the units are whatever you enter.

## Layout

| Path | Purpose |
|---|---|
| `src/fundfinancelab/nav_facility.py` | NAV facility: eligibility, LTV, breakeven drawdowns, cure, single-name stress |
| `src/fundfinancelab/subscription_line.py` | Subscription line: borrowing base, availability, coverage, investor scenarios |
| `src/fundfinancelab/asset_coverage.py` | Closed-end fund asset coverage (section 18): ratios, headroom, cure, distribution capacity |
| `src/fundfinancelab/regression.py` | Workbook regression cases with Python-expected outputs, and the log verifier |
| `src/fundfinancelab/cli.py` | Command line and summaries |
| `examples/` | Hypothetical inputs, including a facility with concentration and diversity covenants |
| `excel/` | The NAV model as a formula-driven workbook, and the script that builds it |
| `excel/regression/` | Regression cases, the LibreOffice runner and its log |
| `docs/vba_regression_harness.md` | Contract and acceptance tests for the Excel (VBA) run of the regression cases |
| `docs/explainer.md` | Subscription lines vs NAV loans: collateral, sizing, covenants, how agencies look at them, and where these models are simpler |
| `docs/model_spec.md` | Every formula the models use |
| `docs/cef_coverage_memo.md` | Legal-document review: a leveraged closed-end fund's coverage tests and remedies |
| `docs/limitations.md` | What the models leave out |
