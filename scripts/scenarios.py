"""Create many possible weeks of demand and shortages for the 5 evenings being planned."""

import numpy as np
import pandas as pd

from scripts.cleaning import CLEAN_FILE
from scripts.evaluate_forecast import ERRORS_FILE
from scripts.forecast import EVENING_HOURS, EVENINGS_AHEAD

FIRST_SHORTAGE_DAY = "2022-07-19"  # shortages are barely recorded before this
SHORT_HOURS = 3                    # plan only after an evening with this many short hours
SIMILAR_WEEKS = 60


def load_shortages(path=CLEAN_FILE):
    """Return the shortage as a share of demand, with one row per evening and one column per hour."""
    hourly = pd.read_csv(path, parse_dates=["datetime"])
    hourly["evening"] = hourly["datetime"].dt.normalize()
    hourly["hour"] = hourly["datetime"].dt.hour
    hourly["shortage_share"] = hourly["load_shedding"] / hourly["demand_mw"]
    evenings = hourly[hourly["hour"].isin(EVENING_HOURS) & (hourly["evening"] >= FIRST_SHORTAGE_DAY)]
    return evenings.pivot(index="evening", columns="hour", values="shortage_share")


def make_weeks(errors, shortages):
    """List each planning day with the forecast and what really happened over its 5 evenings."""
    table = errors.merge(shortages.stack().rename("shortage_share").reset_index())
    table["demand_ratio"] = table["measured_mw"] / table["forecast_mw"]
    table["planning_day"] = table["evening"] - pd.to_timedelta(table["ahead"] - 1, unit="D")
    weeks = table.pivot(index="planning_day", columns=["ahead", "hour"],
                        values=["forecast_mw", "demand_ratio", "shortage_share"])
    weeks = weeks.sort_index(axis=1).dropna()

    # shift(1) means that only evenings before the planning day are used.
    short_last_evening = (shortages > 0).sum(axis=1).shift(1) >= SHORT_HOURS
    recent_shortage = shortages.mean(axis=1).rolling(7, min_periods=4).mean().shift(1)
    weeks["recent_shortage", "", ""] = recent_shortage
    return weeks[short_last_evening.reindex(weeks.index)].dropna()


def similar_weeks(weeks, planning_day):
    """Pick the past weeks with the closest recent shortage, all finished before the planning day."""
    past = weeks[weeks.index <= planning_day - pd.Timedelta(days=len(EVENINGS_AHEAD))]
    if len(past) < SIMILAR_WEEKS:
        raise ValueError(f"Only {len(past)} past weeks before {planning_day:%Y-%m-%d}")
    difference = (past["recent_shortage"] - weeks["recent_shortage"][planning_day]).abs()
    return past.loc[difference.nsmallest(SIMILAR_WEEKS).index]


def make_scenarios(weeks, planning_day, count, seed=0):
    """Return demand and shortage in MW, both shaped scenarios x evenings x hours."""
    def by_evening(table):
        return table.to_numpy().reshape(-1, len(EVENINGS_AHEAD), len(EVENING_HOURS))

    past = similar_weeks(weeks, planning_day)
    random = np.random.default_rng(seed)
    error_week, shortage_week = random.integers(SIMILAR_WEEKS, size=(2, count))

    forecast = by_evening(weeks.loc[[planning_day], "forecast_mw"])
    demand = forecast * by_evening(past["demand_ratio"])[error_week]
    shortage = demand * by_evening(past["shortage_share"])[shortage_week]
    return demand, shortage


if __name__ == "__main__":
    errors = pd.read_csv(ERRORS_FILE, parse_dates=["evening"])
    weeks = make_weeks(errors, load_shortages())
    print(f"{len(weeks)} planning days, {weeks.index[0]:%Y-%m-%d} to {weeks.index[-1]:%Y-%m-%d}")

    planning_day = pd.Timestamp("2024-05-02")
    demand, shortage = make_scenarios(weeks, planning_day, count=1000)
    evenings = pd.DataFrame(shortage.mean(axis=2), columns=list(EVENINGS_AHEAD))
    print(f"\nPossible average shortage (MW) for each evening from {planning_day:%Y-%m-%d}")
    print(evenings.quantile([0.1, 0.5, 0.9]).round().astype(int).to_string())
