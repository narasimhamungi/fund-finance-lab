"""Build the one-page overview (docs/overview.pdf, docs/overview.png) from outputs/ and the
workbook regression log. Every number on the page is read from those files.

The NAV facility and subscription line inputs are hypothetical; the asset-coverage case is a
real closed-end fund's public filing.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
from _page import AXIS, BAD, BLUE, GOOD, INK2, M, ORANGE, W, WARN, Page

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
REPO_URL = "github.com/narasimhamungi/fund-finance-stress-models"
STATUS = {"ok": GOOD, "cash sweep": WARN, "breach": BAD}


def pct(text: str, label: str) -> float:
    return float(re.search(label + r": ([\d.]+)%", text).group(1))


def main() -> None:
    nav_md = (OUT / "nav" / "nav_summary.md").read_text()
    uni = pd.read_csv(OUT / "nav" / "nav_uniform_stress.csv")
    single = pd.read_csv(OUT / "nav" / "nav_single_name_stress.csv")
    sub = pd.read_csv(OUT / "subline" / "subline_scenarios.csv")
    sub_md = (OUT / "subline" / "subline_summary.md").read_text()
    cov = pd.read_csv(OUT / "coverage_csq_fy2021" / "coverage.csv").set_index("measure")["value"]
    cov_title = (OUT / "coverage_csq_fy2021" / "coverage_summary.md").read_text().splitlines()[0]
    log = pd.read_csv(ROOT / "excel" / "regression" / "libreoffice_log.csv")
    passed = log.filter(like="pass").iloc[:, 0].astype(str).str.upper().eq("TRUE")
    sweep_dd, breach_dd = pct(nav_md, "to reach the sweep level"), pct(nav_md, "to reach breach")
    sweep_l, breach_l = (float(x) for x in re.search(r"cash sweep at ([\d.]+)%, breach at ([\d.]+)%", nav_md).groups())
    outstanding = float(re.search(r"outstanding ([\d.,]+)", sub_md).group(1).replace(",", ""))
    base = sub[sub["scenario"] == "base"].iloc[0]
    worst_pp = sub.loc[sub["mandatory_prepayment"].idxmax()]
    debt_cov = cov[[i for i in cov.index if i.startswith("Debt coverage")][0]]
    tot_cov = cov[[i for i in cov.index if i.startswith("Total coverage")][0]]
    fund = re.sub(r"^# Asset coverage: ", "", cov_title).split(",")[0]
    tick = re.search(r"\((\w+)\)", fund).group(1) if "(" in fund else fund

    p = Page("NAV loan and subscription line stress models",
             "Stress models for the two main fund-finance facilities: NAV loans, secured on a fund's portfolio, and "
             "subscription lines, secured on investors' uncalled commitments. Each shows how the lender's protections "
             "(LTV covenants, cash sweeps, borrowing-base eligibility) behave when the portfolio falls or investors drop "
             "out. A third model checks a real closed-end fund's statutory asset coverage.")
    y = p.flow(["Portfolio and\ninvestor\ncommitments", "Eligibility and\nconcentration\nlimits",
                "Eligible NAV,\nborrowing base", "LTV, coverage\nand covenant\ntests", "Stress: drawdowns,\nlost assets,\nlost investors",
                "Excel twin of the\nNAV model,\nreconciled"], p.y0)
    y = p.tiles([(f"{breach_dd:.1f}%", f"uniform NAV fall to the {breach_l:.0f}%\nLTV breach (sweep at {sweep_dd:.1f}%)"),
                 (f"{worst_pp['mandatory_prepayment']:.1f}m", "prepayment forced when the two\nlargest investors drop out"),
                 (f"{debt_cov:.0%}", f"debt asset coverage of {tick},\na real fund (floor 300%)"),
                 (f"{passed.sum()} of {len(passed)}", "Excel-vs-Python checks\npassed (LibreOffice)")], y + 5)

    # chart 1: NAV LTV path
    a1 = p.chart(M + 8, y + 13, 78, 40, "NAV loan: LTV as the portfolio falls (%)")
    a1.plot(uni["drawdown"] * 100, uni["ltv"] * 100, color=INK2, lw=1, zorder=1)
    a1.scatter(uni["drawdown"] * 100, uni["ltv"] * 100, c=[STATUS.get(s, BLUE) for s in uni["status"]], s=22, zorder=2,
               edgecolor="white", linewidth=0.8)
    for lvl, txt in ((sweep_l, "cash sweep"), (breach_l, "breach")):
        a1.axhline(lvl, color=AXIS, ls="--", lw=0.8)
        a1.text(0, lvl + 0.4, f"{txt} {lvl:.0f}%", fontsize=6.0, color=INK2)
    a1.set_xlabel("uniform fall in NAV (%)", fontsize=6.3)
    a1.set_ylim(0, uni["ltv"].max() * 100 * 1.15)

    # chart 2: subscription line borrowing base by scenario
    a2 = p.chart(140, y + 13, W - M - 140, 40, "Subscription line: borrowing base (m)", grid="x")
    names = [s.split(" (")[0].replace("largest contributor", "largest investor") for s in sub["scenario"]][::-1]
    for i, (_, r) in enumerate(sub.iloc[::-1].iterrows()):
        a2.barh(i, r["borrowing_base"], color=BAD if r["mandatory_prepayment"] > 0 else BLUE, height=0.55)
        a2.text(r["borrowing_base"] + 4, i, f"{r['borrowing_base']:.0f}" + (f"  prepay {r['mandatory_prepayment']:.1f}"
                if r["mandatory_prepayment"] > 0 else ""), va="center", fontsize=6.0)
    a2.axvline(outstanding, color=ORANGE, lw=1.2)
    a2.text(outstanding + 3, len(names) - 0.45, f"loan outstanding {outstanding:.0f}", fontsize=6.0, color=INK2)
    a2.set_ylim(-0.6, len(names) + 0.1)
    a2.set_yticks(range(len(names)), [n.capitalize() for n in names], fontsize=6.1)
    a2.set_xlim(0, sub["borrowing_base"].max() * 1.35)
    a2.tick_params(axis="y", length=0)
    a2.spines["left"].set_visible(False)

    # chart 3: largest assets written off
    y2 = y + 13 + 40 + 15
    a3 = p.chart(M + 8, y2, 78, 38, "NAV loan: LTV if the largest assets go to zero (%)")
    bars = a3.bar([f"largest {int(n)}" for n in single["assets_written_down"]], single["ltv"] * 100,
                  color=[STATUS.get(s, BLUE) for s in single["status"]], width=0.55)
    for b, (_, r) in zip(bars, single.iterrows()):
        a3.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{r['ltv']:.1%}\n{r['status']}", ha="center",
                fontsize=6.0)
    a3.axhline(breach_l, color=AXIS, ls="--", lw=0.8)
    a3.set_ylim(0, max(single["ltv"].max() * 100, breach_l) * 1.3)

    # chart 4: closed-end fund coverage
    a4 = p.chart(140, y2, W - M - 140, 38, f"{tick} closed-end fund: asset coverage (%)", grid="x")
    items = [("Debt", debt_cov * 100, 300), ("Debt + preferred", tot_cov * 100, 200)]
    for i, (lab, v, floor) in enumerate(items[::-1]):
        a4.barh(i, v, color=BLUE, height=0.5)
        a4.plot([floor, floor], [i - 0.35, i + 0.35], color=BAD, lw=1.6)
        a4.text(v + 8, i, f"{v:.0f}% (floor {floor}%)", va="center", fontsize=6.2)
    a4.set_yticks(range(len(items)), [x[0] for x in items[::-1]], fontsize=6.4)
    a4.set_xlim(0, max(x[1] for x in items) * 1.45)
    a4.tick_params(axis="y", length=0)
    a4.spines["left"].set_visible(False)
    y3 = y2 + 38 + 11

    per_k = cov[[i for i in cov.index if "per $1,000" in i][0]]
    fall = {i: cov[i] for i in cov.index if i.startswith("Fall in coverage")}
    tightest = min(fall, key=fall.get)
    p.heading("What the stress tests say", M, y3, size=9.5)
    end = p.bullets([
        f"NAV loan: a uniform fall of {sweep_dd:.1f}% in eligible NAV triggers the cash sweep and {breach_dd:.1f}% breaches "
        f"the {breach_l:.0f}% LTV covenant. Losing single assets is quicker: writing off the two largest puts LTV at "
        f"{single.iloc[1]['ltv']:.1%} ({single.iloc[1]['status']}).",
        f"Subscription line: uncalled commitments cover the loan {base['coverage']:.2f} times. Excluding the two largest "
        f"investors from the borrowing base forces a prepayment of {worst_pp['mandatory_prepayment']:.1f}m even though "
        f"coverage is unchanged, because eligibility, not collateral, drives the base.",
        f"{fund}: debt coverage of {debt_cov:.0%} matches the fund's reported {per_k:,.0f} per 1,000 of debt; total "
        f"coverage including preferred shares is {tot_cov:.0%}. The tightest test gives way first after a {fall[tightest]:.1%} fall in coverage assets "
        f"({tightest.split('to ', 1)[1]}).",
    ], y3 + 6.5, width=130, size=7.3)
    p.footer("NAV and subscription line inputs are hypothetical (examples/), not market terms, not advice and not any "
             "rating agency's methodology. The coverage case uses the fund's Form N-CSR/A for FY2021. Built by "
             f"scripts/build_overview.py from outputs/ and excel/regression/. {REPO_URL}", end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
