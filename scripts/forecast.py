"""Forecast demand for the next 5 evenings, 17:00 to 22:00."""

import pandas as pd

from scripts.cleaning import CLEAN_FILE

EVENING_HOURS = range(17, 23)
EVENINGS_AHEAD = range(1, 6)

LEARN = slice("2018-01-01", "2023-06-17")
CHOOSE = slice("2023-06-18", "2024-06-17")
TEST = slice("2024-06-18", "2025-06-17")  # used once, at the end


def load_evenings(path=CLEAN_FILE):
    """Return demand with one row per evening and one column per hour.

    The second table is the same, but blank where the value was filled and not measured.
    """
    hourly = pd.read_csv(path, parse_dates=["datetime"])
    hourly["evening"] = hourly["datetime"].dt.normalize()
    hourly["hour"] = hourly["datetime"].dt.hour
    evenings = hourly[hourly["hour"].isin(EVENING_HOURS)]

    demand = evenings.pivot(index="evening", columns="hour", values="demand_mw")
    filled = evenings.pivot(index="evening", columns="hour", values="filled")
    return demand, demand.mask(filled)


def simple_forecasts(demand, ahead):
    """Forecast each evening using only evenings at least `ahead` days earlier."""
    return {
        "Last known evening": demand.shift(ahead),
        "Average of last 7 evenings": demand.rolling(7).mean().shift(ahead),
        "Same hour last week": demand.shift(7),
    }


def percentage_error(forecast, measured, period):
    """Average error as a percentage of the measured demand (MAPE)."""
    error = (forecast - measured).abs() / measured
    return 100 * error.loc[period].stack().mean()


if __name__ == "__main__":
    demand, measured = load_evenings()
    scores = {
        f"Evening {ahead}": {
            name: percentage_error(forecast, measured, CHOOSE)
            for name, forecast in simple_forecasts(demand, ahead).items()
        }
        for ahead in EVENINGS_AHEAD
    }
    table = pd.DataFrame(scores)
    table["Average"] = table.mean(axis=1)
    print(table.round(1).to_string())
