"""Write a plain-English summary of the latest year from the mart numbers."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def pct_change(new: float, old: float) -> float:
    """Percentage change from old to new, rounded to 1 decimal."""
    return round((new - old) / old * 100, 1)


def build_facts(agency: pd.DataFrame, people_paid: int) -> dict:
    """Collect the only numbers the summary is allowed to use."""
    latest = int(agency["fiscal_year"].max())
    this_year = agency[agency["fiscal_year"] == latest]
    last_year = agency[agency["fiscal_year"] == latest - 1]

    top = this_year.sort_values("total_ot_paid", ascending=False).iloc[0]
    total_ot = float(this_year["total_ot_paid"].sum())
    last_total_ot = float(last_year["total_ot_paid"].sum())

    # Biggest rise in OT per employee among the top 5 overtime agencies
    top5 = this_year.sort_values("total_ot_paid", ascending=False).head(5)
    compare = top5.merge(last_year, on="agency_name", suffixes=("", "_prev"))
    compare["ot_pe_change"] = (
        (compare["ot_per_employee"] - compare["ot_per_employee_prev"])
        / compare["ot_per_employee_prev"]
        * 100
    )
    riser = compare.sort_values("ot_pe_change", ascending=False).iloc[0]

    return {
        "year": latest,
        "total_pay": float(this_year["total_pay"].sum()),
        "people_paid": int(people_paid),
        "top_ot_agency": top["agency_name"].title().replace(" Of ", " of "),
        "top_ot_paid": float(top["total_ot_paid"]),
        "total_ot_paid": total_ot,
        "total_ot_change_pct": pct_change(total_ot, last_total_ot),
        "riser_agency": riser["agency_name"].title().replace(" Of ", " of "),
        "riser_ot_pe": float(riser["ot_per_employee"]),
        "riser_ot_pe_change_pct": round(float(riser["ot_pe_change"]), 1),
        "riser_headcount_change_pct": pct_change(
            riser["headcount"], riser["headcount_prev"]
        ),
    }


def write_summary(facts: dict) -> str:
    """Turn the facts into sentences (rule-based, no AI)."""
    direction = "up" if facts["total_ot_change_pct"] >= 0 else "down"
    headcount_word = "rose" if facts["riser_headcount_change_pct"] >= 0 else "fell"
    summary = (
        f"In FY{facts['year']}, New York City paid ${facts['total_pay'] / 1e9:,.1f}B "
        f"to {facts['people_paid']:,} people. "
        f"Citywide overtime totalled ${facts['total_ot_paid'] / 1e9:,.2f}B, "
        f"{direction} {abs(facts['total_ot_change_pct'])}% on FY{facts['year'] - 1}. "
        f"The {facts['top_ot_agency']} paid the most overtime "
        f"(${facts['top_ot_paid'] / 1e9:,.2f}B). "
        f"Among the top five overtime agencies, the {facts['riser_agency']} saw the largest rise "
        f"in overtime per employee ({facts['riser_ot_pe_change_pct']:+}% to "
        f"${facts['riser_ot_pe']:,.0f}), while its headcount {headcount_word} "
        f"{abs(facts['riser_headcount_change_pct'])}%."
    )
    logger.info("Summary written (rule-based)")
    return summary
