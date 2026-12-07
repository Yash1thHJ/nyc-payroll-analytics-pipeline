"""Build the static HTML report from the dbt marts."""

import html
import logging
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px

from payroll_pipeline import config
from payroll_pipeline.summarize import build_facts, write_summary

logger = logging.getLogger(__name__)

REPORT_PATH = config.PROJECT_ROOT / "reports" / "index.html"


def load_marts() -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Read the report marts and the latest-year distinct headcount from DuckDB."""
    db_path = config.WAREHOUSE_DIR / "payroll.duckdb"
    with duckdb.connect(str(db_path), read_only=True) as con:
        agency = con.execute("select * from mart_agency_year").df()
        pay_basis = con.execute("select * from mart_pay_basis_year").df()
        people_paid = con.execute(
            """
            select count(distinct person_key)
            from stg_payroll
            where fiscal_year = (select max(fiscal_year) from stg_payroll)
            """
        ).fetchone()[0]
    logger.info(
        f"Loaded {len(agency):,} agency rows and {len(pay_basis):,} pay-basis rows"
    )
    return agency, pay_basis, people_paid


def chart_top_ot(agency: pd.DataFrame):
    """Top 10 agencies by overtime paid in the latest year."""
    latest = agency["fiscal_year"].max()
    top10 = (
        agency[agency["fiscal_year"] == latest]
        .sort_values("total_ot_paid", ascending=False)
        .head(10)
    )
    fig = px.bar(
        top10,
        x="total_ot_paid",
        y="agency_name",
        orientation="h",
        title=f"Top 10 agencies by overtime paid (FY{latest})",
        labels={"total_ot_paid": "Overtime paid ($)", "agency_name": ""},
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return fig


def chart_ot_trend(agency: pd.DataFrame):
    """Overtime per employee over time for the top 5 overtime agencies."""
    latest = agency["fiscal_year"].max()
    top5 = (
        agency[agency["fiscal_year"] == latest]
        .sort_values("total_ot_paid", ascending=False)
        .head(5)["agency_name"]
        .tolist()
    )
    trend = agency[agency["agency_name"].isin(top5)].sort_values("fiscal_year")
    first = agency["fiscal_year"].min()
    fig = px.line(
        trend,
        x="fiscal_year",
        y="ot_per_employee",
        color="agency_name",
        markers=True,
        title=f"Overtime per employee, top 5 agencies (FY{first}–FY{latest})",
        labels={
            "ot_per_employee": "Overtime per employee ($)",
            "fiscal_year": "Fiscal year",
            "agency_name": "",
        },
    )
    fig.update_xaxes(dtick=1)
    return fig


def chart_headcount(pay_basis: pd.DataFrame):
    """People paid per pay basis per year (grouped, because headcounts are not additive)."""
    first = pay_basis["fiscal_year"].min()
    latest = pay_basis["fiscal_year"].max()
    fig = px.bar(
        pay_basis.sort_values("fiscal_year"),
        x="fiscal_year",
        y="headcount",
        color="pay_basis",
        barmode="group",
        title=f"Headcount by pay basis (FY{first}–FY{latest})",
        labels={
            "headcount": "People paid",
            "fiscal_year": "Fiscal year",
            "pay_basis": "Pay basis",
        },
    )
    fig.update_xaxes(dtick=1)
    return fig


def chart_avg_pay(pay_basis: pd.DataFrame):
    """Average total pay received per person by pay basis in the latest year."""
    latest = pay_basis["fiscal_year"].max()
    data = pay_basis[pay_basis["fiscal_year"] == latest].sort_values(
        "avg_total_pay_per_employee", ascending=False
    )
    fig = px.bar(
        data,
        x="pay_basis",
        y="avg_total_pay_per_employee",
        text_auto=",.0f",
        title=f"Average total pay received per person, by pay basis (FY{latest})",
        labels={
            "avg_total_pay_per_employee": "Avg total pay received ($)",
            "pay_basis": "Pay basis",
        },
    )
    return fig


def build_kpis(agency: pd.DataFrame, people_paid: int) -> dict:
    """Headline numbers for the latest year."""
    latest = agency["fiscal_year"].max()
    year = agency[agency["fiscal_year"] == latest]
    top = year.sort_values("total_ot_paid", ascending=False).iloc[0]
    return {
        "year": int(latest),
        "total_pay": f"${year['total_pay'].sum() / 1e9:,.1f}B",
        "people_paid": f"{people_paid:,}",
        "top_ot_agency": top["agency_name"].title(),
        "top_ot_paid": f"${top['total_ot_paid'] / 1e9:,.2f}B",
    }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NYC Payroll Report — FY{year}</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 0; background: #f6f7f9; color: #1f2937; }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 32px 20px; }}
  h1 {{ margin: 0 0 4px; }}
  .sub {{ color: #6b7280; margin: 0 0 24px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 24px; }}
  .kpi, .card {{ background: #fff; border-radius: 10px; padding: 16px 20px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .kpi .label {{ color: #6b7280; font-size: 14px; }}
  .kpi .value {{ font-size: 28px; font-weight: 600; margin-top: 4px; }}
  .card {{ margin-bottom: 24px; }}
  .notes li {{ margin-bottom: 6px; }}
  footer {{ color: #6b7280; font-size: 13px; }}
</style>
</head>
<body>
<main>
  <h1>NYC Citywide Payroll — FY{year}</h1>
  <p class="sub">Automated report built from NYC Open Data (dataset k397-673e). Portfolio project.</p>

  <section class="kpis">
    <div class="kpi"><div class="label">Total pay (FY{year})</div><div class="value">{total_pay}</div></div>
    <div class="kpi"><div class="label">People paid (FY{year})</div><div class="value">{people_paid}</div></div>
    <div class="kpi"><div class="label">Top overtime agency</div><div class="value">{top_ot_paid}</div><div class="label">{top_ot_agency}</div></div>
  </section>
  
  <section class="card"><h2>Summary</h2><p>{summary}</p></section>

  <section class="card">{chart_top_ot}</section>
  <section class="card">{chart_ot_trend}</section>
  <section class="card">{chart_headcount}</section>
  <section class="card">{chart_avg_pay}</section>

  <section class="card notes">
    <h2>Notes on the data</h2>
    <ul>
      <li>"People paid" counts everyone who received pay during the year, including people who left or joined mid-year. It is not the number of active staff on a given date.</li>
      <li>Headcounts by pay basis do not add up to the total, because some people are paid on more than one basis.</li>
      <li>Average pay for per-day and per-hour workers reflects pay received in the year, not salary rates; many of these roles are part-time or seasonal.</li>
      <li>Agency names are standardised to each agency's latest name (e.g. agency 858 was renamed in FY2023).</li>
    </ul>
  </section>

  <footer>Generated {generated_at} by payroll-pipeline.</footer>
</main>
</body>
</html>
"""


def fig_to_div(fig) -> str:
    """Turn a plotly figure into an HTML snippet (plotly.js is loaded once in the page head)."""
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_report(output_path: Path = REPORT_PATH) -> Path:
    """Load marts, build charts and write the HTML report."""
    agency, pay_basis, people_paid = load_marts()
    page = HTML_TEMPLATE.format(
        **build_kpis(agency, people_paid),
        chart_top_ot=fig_to_div(chart_top_ot(agency)),
        chart_ot_trend=fig_to_div(chart_ot_trend(agency)),
        chart_headcount=fig_to_div(chart_headcount(pay_basis)),
        chart_avg_pay=fig_to_div(chart_avg_pay(pay_basis)),
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        summary=html.escape(write_summary(build_facts(agency, people_paid))),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(page, encoding="utf-8")
    logger.info(f"Report written to {output_path}")
    return output_path
