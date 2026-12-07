import pandas as pd

from payroll_pipeline.summarize import build_facts, pct_change, write_summary


def make_agency():
    """Tiny fake mart: 2 agencies x 2 years, so every answer can be worked out by hand."""
    return pd.DataFrame(
        {
            "fiscal_year": [2025, 2025, 2026, 2026],
            "agency_name": ["DEPARTMENT OF CORRECTION", "FIRE DEPARTMENT"] * 2,
            "total_pay": [1000.0, 500.0, 1100.0, 600.0],
            "total_ot_paid": [100.0, 50.0, 120.0, 60.0],
            "ot_per_employee": [10.0, 5.0, 15.0, 6.0],
            "headcount": [10, 10, 8, 10],
        }
    )


def test_pct_change():
    assert pct_change(110, 100) == 10.0
    assert pct_change(90, 100) == -10.0


def test_build_facts():
    facts = build_facts(make_agency(), people_paid=18)

    assert facts["year"] == 2026
    assert facts["total_pay"] == 1700.0  # 1100 + 600
    assert facts["people_paid"] == 18
    assert (
        facts["top_ot_agency"] == "Department of Correction"
    )  # 120 > 60, and "of" lower-case
    assert facts["total_ot_paid"] == 180.0  # 120 + 60
    assert facts["total_ot_change_pct"] == 20.0  # 180 vs 150
    assert (
        facts["riser_agency"] == "Department of Correction"
    )  # 10 -> 15 (+50%) beats 5 -> 6 (+20%)
    assert facts["riser_ot_pe_change_pct"] == 50.0
    assert facts["riser_headcount_change_pct"] == -20.0  # 10 -> 8


def test_write_summary_uses_up_and_fell():
    summary = write_summary(build_facts(make_agency(), people_paid=18))

    assert "up 20.0% on FY2025" in summary
    assert "headcount fell 20.0%" in summary


def test_write_summary_uses_down_and_rose():
    facts = build_facts(make_agency(), people_paid=18)
    facts["total_ot_change_pct"] = -5.0
    facts["riser_headcount_change_pct"] = 3.0

    summary = write_summary(facts)

    assert "down 5.0%" in summary
    assert "headcount rose 3.0%" in summary
