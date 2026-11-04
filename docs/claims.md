# Claims ledger

Generated 2026-11-04 from the repo's own README Status.

| Claim | Tag | Evidence |
|---|---|---|
| NAV facility and subscription-line stress models with covenants, sweeps, borrowing-base eligibility | Demonstrated | README Status |
| Excel workbook regression: 48 cases, 912/912 checks pass in LibreOffice; caught and fixed a breakeven-check `#DIV/0!` defect | Demonstrated | `excel/regression/` |
| Closed-end fund section 18 asset-coverage calculator reproduces a real fund's reported coverage | Demonstrated, for `cef_coverage_csq_fy2021.json` (sourced from a public filing, cited in-file) | README Status, source note in the example file |
| VBA harness running the same cases inside Excel | Unsupported — explicitly marked not built | README Status (unchecked box), `docs/vba_regression_harness.md` |
| Example inputs reflect observed market terms or any rating agency's methodology | Unsupported, and README already disclaims this explicitly | README header |
| Tagged v1.0.0 (per portfolio-products-plan.md P0-11) | Demonstrated — Bud tagged this and market-risk-lab | portfolio-products-plan.md |

## Action
No overclaim found; disclaimers and the unbuilt-VBA item are already correctly flagged in the README.
