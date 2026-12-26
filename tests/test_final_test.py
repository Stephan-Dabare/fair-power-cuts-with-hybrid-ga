"""Check SR and MBF on a small example that is easy to work out by hand."""

import pandas as pd
import pytest

from app.optimisation.final_test import METHODS, summarise


def test_mbf_and_sr_match_a_calculation_by_hand():
    results = pd.DataFrame(
        [
            (1, 0.50, 0.60, 0.53, 0.50),  # a success needs a cost of 0.90 or less
            (1, 0.50, 0.51, 0.52, 0.50),
            (2, 0.80, 0.85, 0.82, 0.80),  # a mild day: a success needs a cost of 0.225 or less
            (2, 0.80, 0.84, 0.80, 0.80),
        ],
        columns=["day", *METHODS],
    )
    mbf, sr = summarise(results)
    climbing = "Hybrid GA with hill climbing"
    assert mbf[climbing].tolist() == pytest.approx([(0.60 + 0.51) / 2, (0.85 + 0.84) / 2])
    assert sr[climbing].tolist() == [50, 100]
    assert sr["Hybrid GA with tabu search"].tolist() == [50, 50]
    assert sr["Plain GA"].tolist() == [0, 0]
