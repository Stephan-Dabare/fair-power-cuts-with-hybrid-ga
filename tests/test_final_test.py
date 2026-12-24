"""Check SR and MBF on a small example that is easy to work out by hand."""

import pandas as pd
import pytest

from scripts.optimisation.final_test import is_success, summarise


def test_success_means_at_least_10_percent_lower_cost():
    smart = 1 / (1 + 0.50)  # cost 0.50, so a success needs a cost of 0.45 or less
    assert is_success(1 / (1 + 0.44), smart)
    assert not is_success(1 / (1 + 0.46), smart)


def test_mbf_and_sr_match_a_calculation_by_hand():
    results = pd.DataFrame(
        [
            ("Smart rota", 1, 0.50),
            ("Hybrid GA", 1, 0.60),  # success
            ("Hybrid GA", 1, 0.51),  # not enough
            ("Smart rota", 2, 0.60),
            ("Hybrid GA", 2, 0.70),  # success
            ("Hybrid GA", 2, 0.72),  # success
        ],
        columns=["method", "day", "fitness"],
    )
    overall, by_day, success_by_day = summarise(results)
    assert overall.loc["Hybrid GA", "MBF"] == pytest.approx((0.60 + 0.51 + 0.70 + 0.72) / 4)
    assert overall.loc["Hybrid GA", "SR %"] == 75
    assert success_by_day["Hybrid GA"].tolist() == [50, 100]
    assert by_day.loc[2, "Smart rota"] == 0.60
