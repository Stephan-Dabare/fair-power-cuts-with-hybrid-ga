"""Forecast demand for the next 5 evenings, 17:00 to 22:00."""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from scripts.cleaning import CLEAN_FILE

EVENING_HOURS = range(17, 23)
EVENINGS_AHEAD = range(1, 6)

LEARN = slice("2018-01-01", "2023-06-17")
CHOOSE = slice("2023-06-18", "2024-06-17")
TEST = slice("2024-06-18", "2025-06-17")  # used once, at the end

EID_AL_FITR = pd.to_datetime([
    "2018-06-16", "2019-06-05", "2020-05-25", "2021-05-14",
    "2022-05-03", "2023-04-22", "2024-04-11", "2025-03-31",
])
EID_AL_ADHA = pd.to_datetime([
    "2018-08-22", "2019-08-12", "2020-08-01", "2021-07-21",
    "2022-07-10", "2023-06-29", "2024-06-17", "2025-06-07",
])
INPUTS = [
    "ahead", "hour", "last_evening", "last_week", "last_28_evenings",
    "weekday", "day_of_year", "days_from_fitr", "days_from_adha", "ramadan",
]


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


def days_from_nearest(evenings, festival):
    """Days since the nearest festival (negative if it is still to come), up to 10 each way."""
    days = np.subtract.outer(evenings, festival) / pd.Timedelta(days=1)
    nearest = np.abs(days).argmin(axis=1)
    return days[np.arange(len(days)), nearest].clip(-10, 10)


def is_ramadan(evenings):
    """Ramadan is taken as the 30 days before Eid al-Fitr."""
    days_before = -np.subtract.outer(evenings, EID_AL_FITR) / pd.Timedelta(days=1)
    return ((days_before > 0) & (days_before <= 30)).any(axis=1)


def make_inputs(demand, ahead):
    """One row per evening and hour, using only what is known `ahead` days earlier."""
    usual = demand.rolling(7).mean().shift(ahead)
    recent = {
        "usual": usual,
        "last_evening": demand.shift(ahead) / usual,
        "last_week": demand.shift(7) / usual,
        "last_28_evenings": demand.rolling(28).mean().shift(ahead) / usual,
    }
    inputs = pd.DataFrame({name: table.stack() for name, table in recent.items()})
    evenings = inputs.index.get_level_values("evening")
    inputs["ahead"] = ahead
    inputs["hour"] = inputs.index.get_level_values("hour")
    inputs["weekday"] = evenings.day_of_week
    inputs["day_of_year"] = evenings.day_of_year
    inputs["days_from_fitr"] = days_from_nearest(evenings, EID_AL_FITR)
    inputs["days_from_adha"] = days_from_nearest(evenings, EID_AL_ADHA)
    inputs["ramadan"] = is_ramadan(evenings)
    return inputs


def make_rows(demand, measured, period):
    """Put the inputs beside the measured demand, for every evening ahead."""
    return pd.concat([
        make_inputs(demand, ahead).assign(demand=measured.stack()).loc[period]
        for ahead in EVENINGS_AHEAD
    ]).dropna()


def new_model():
    return HistGradientBoostingRegressor(
        loss="absolute_error", learning_rate=0.05, max_iter=300,
        max_leaf_nodes=15, min_samples_leaf=50, early_stopping=False, random_state=0,
    )


def train_model(demand, measured, period):
    """Learn demand as a share of the usual level (the average of the last 7 evenings)."""
    rows = make_rows(demand, measured, period)
    return new_model().fit(rows[INPUTS], rows["demand"] / rows["usual"])

def model_forecast(model, demand, ahead):
    """Turn the predicted share back into MW, with one row per evening."""
    inputs = make_inputs(demand, ahead)
    share = model.predict(inputs[INPUTS])
    return (share * inputs["usual"]).unstack("hour")


def compare_forecasts(model, demand, measured, period):
    """Score our model and the simple methods on the same evenings."""
    scores = {}
    for ahead in EVENINGS_AHEAD:
        forecasts = simple_forecasts(demand, ahead)
        forecasts["Our model"] = model_forecast(model, demand, ahead)
        scores[f"Evening {ahead}"] = {
            name: percentage_error(forecast, measured, period)
            for name, forecast in forecasts.items()
        }
    table = pd.DataFrame(scores)
    table["Average"] = table.mean(axis=1)
    return table


if __name__ == "__main__":
    demand, measured = load_evenings()
    model = train_model(demand, measured, LEARN)
    print(compare_forecasts(model, demand, measured, CHOOSE).round(1).to_string())
