"""Check EURUSD study date proposals using only the frozen plan and exposure labels."""

import argparse
from copy import deepcopy

from forex_demo_lab.trendline import data, study
from forex_demo_lab.trendline.signal_count import admission_status

PLAN = data.ROOT / "config/trendline-study-v1.json"
# Date labels shown incidentally in a vendor support search result. No prices.
EXPOSURE_INTERVALS = (("2018-10-01", "2018-10-06"), ("2018-10-08", "2018-10-09"))


def interval(bounds):
    return dict(zip(("start", "end"), bounds, strict=True))


def assess_proposal(plan, development, validation):
    candidate = deepcopy(plan)
    for name, (warmup_start, period_start, period_end) in (
        ("development", development), ("validation", validation),
    ):
        partition = candidate["partitions"][name]
        partition["warmup"]["interval"] = interval((warmup_start, period_start))
        partition["interval"] = interval((period_start, period_end))
    candidate["history"]["exposures"].extend(
        {"interval": interval(bounds), "kind": "prices", "track": "other", "joint_study_sha256": None}
        for bounds in EXPOSURE_INTERVALS
    )
    preflight = study.assess(candidate)
    phase10 = admission_status(candidate)
    return {
        "partitions": candidate["partitions"],
        "phase_10_feasibility": phase10["feasibility"],
        "phase_10_blockers": [row for row in phase10["development_preflight_issues"] if row["state"] == "BLOCKED"],
        "study_blockers": [row for row in preflight["issues"] if row["state"] == "BLOCKED"],
        "study_status": preflight["status"],
    }


def report():
    plan, digest = data.read_json(PLAN)
    historical = ("2020-01-01", "2021-01-01", "2023-01-01")
    proposals = {
        "earlier_archive": (("2015-01-01", "2016-01-01", "2018-01-01"),
                            ("2017-01-01", "2018-01-01", "2020-01-01")),
        "immediate_forward_validation": (historical, ("2026-01-01", "2027-01-01", "2029-01-01")),
        "historical_development_forward_validation": (historical, ("2027-01-01", "2028-01-01", "2030-01-01")),
        "forward_only": (("2027-01-01", "2028-01-01", "2030-01-01"), ("2029-01-01", "2030-01-01", "2032-01-01")),
    }
    return {
        "kind": "trendline_eurusd_chronology_proposals",
        "canonical_plan_file_sha256": digest,
        "observed_price_date_labels": [interval(bounds) for bounds in EXPOSURE_INTERVALS],
        "minimum_complete_prior_bars": study.policy()["minimum_complete_prior_bars"],
        "proposals": {name: assess_proposal(plan, *spans) for name, spans in proposals.items()},
        "market_data_read": False,
        "capture_authorized": False,
        "study_dates_assigned": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new JSON report path")
    args = parser.parse_args()
    data.write_new(args.output, report())


if __name__ == "__main__":
    main()
