"""Check that the final test is honest."""

import pandas as pd

from scripts import evaluate_forecast as final


def test_each_year_is_forecast_by_a_model_that_never_saw_it(monkeypatch):
    learned = []
    monkeypatch.setattr(final, "train_model", lambda *inputs: learned.append(inputs[-1]))
    for year in [final.FIRST_SHORTAGE_YEAR, final.CHOOSE, final.TEST]:
        final.train_before(None, None, year)
        assert pd.Timestamp(learned[-1].stop) < pd.Timestamp(year.start)
