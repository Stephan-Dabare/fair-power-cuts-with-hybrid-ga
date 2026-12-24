"""Score the forecast on the final year, and save its errors for the simulation."""

from pathlib import Path

import pandas as pd

from scripts.forecasting.forecast import (
    CHOOSE,
    EVENINGS_AHEAD,
    TEST,
    compare_forecasts,
    load_evenings,
    model_forecast,
    train_model,
)

ERRORS_FILE = Path("data/processed/forecast_errors.csv")
FIRST_SHORTAGE_YEAR = slice("2022-07-19", "2023-06-17")


def train_before(demand, measured, year):
    """Train only on evenings before the given year starts."""
    last_known = pd.Timestamp(year.start) - pd.Timedelta(days=1)
    return train_model(demand, measured, slice("2018-01-01", last_known))


def forecast_errors(model, demand, measured, year):
    """List every forecast for the year beside the measured demand."""
    tables = []
    for ahead in EVENINGS_AHEAD:
        table = pd.DataFrame({
            "forecast_mw": model_forecast(model, demand, ahead).loc[year].stack(),
            "measured_mw": measured.loc[year].stack(),
        })
        table["error_mw"] = table["forecast_mw"] - table["measured_mw"]
        tables.append(table.assign(ahead=ahead))
    return pd.concat(tables).dropna().reset_index()


if __name__ == "__main__":
    demand, measured = load_evenings()
    errors = []
    for year in [FIRST_SHORTAGE_YEAR, CHOOSE, TEST]:
        model = train_before(demand, measured, year)
        errors.append(forecast_errors(model, demand, measured, year))

    # The last model and errors are for the final test year.
    print(compare_forecasts(model, demand, measured, TEST).round(1).to_string())
    final = errors[-1]["error_mw"]
    print(f"Typical error: {final.abs().mean():.0f} MW. Average error: {final.mean():+.0f} MW")

    pd.concat(errors).to_csv(ERRORS_FILE, index=False, float_format="%.1f")
