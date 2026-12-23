"""Clean the raw power data, following docs/cleaning_rules.md."""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/PGCB_date_power_demand.xlsx")
COLUMNS = ["datetime", "demand_mw", "generation_mw", "load_shedding"]

DEMAND_START = pd.Timestamp("2018-01-01")
BLACKOUT_DAY = pd.Timestamp("2022-10-04")

MIN_POWER, MAX_POWER = 2_500, 18_000  # MW, for demand and generation
MAX_SHEDDING = 5_000  # MW
MAX_IMBALANCE = 0.05  # demand against generation plus load shedding
MAX_JUMP = 0.25  # demand against the hours before and after
HOUR = pd.Timedelta(hours=1)


def load_raw(path=RAW_FILE):
    """Read the columns we need and put the rows in time order."""
    raw = pd.read_excel(path, usecols=COLUMNS)
    return raw.sort_values("datetime", ignore_index=True)


def select_rows(raw):
    """Keep on-the-hour rows from 2018, without the blackout day."""
    time = raw["datetime"]
    on_the_hour = time.dt.minute == 0
    recent = time >= DEMAND_START
    blackout = time.dt.normalize() == BLACKOUT_DAY
    return raw[on_the_hour & recent & ~blackout].reset_index(drop=True)


def remove_wrong_values(rows):
    """Remove rows outside the limits, or where the three numbers do not add up."""
    demand, generation, shedding = rows["demand_mw"], rows["generation_mw"], rows["load_shedding"]
    within_limits = (
        demand.between(MIN_POWER, MAX_POWER)
        & generation.between(MIN_POWER, MAX_POWER)
        & shedding.between(0, MAX_SHEDDING)
    )
    supplied_or_cut = generation + shedding
    balanced = (demand - supplied_or_cut).abs() <= MAX_IMBALANCE * supplied_or_cut
    return rows[within_limits & balanced].reset_index(drop=True)


def settle_repeated_hours(rows):
    """Keep one row per hour: the copy closest to the hours before and after."""
    single = rows.drop_duplicates("datetime", keep=False).set_index("datetime")["demand_mw"]
    before = (rows["datetime"] - HOUR).map(single)
    after = (rows["datetime"] + HOUR).map(single)
    expected = pd.concat([before, after], axis=1).mean(axis=1)
    distance = (rows["demand_mw"] - expected).abs()

    ranked = rows.assign(distance=distance).sort_values(["datetime", "distance"])
    closest = ranked.drop_duplicates("datetime")
    return closest.drop(columns="distance").reset_index(drop=True)


def remove_jumps(rows):
    """Remove hours where demand is far from the average of the hours before and after."""
    demand = rows.set_index("datetime")["demand_mw"].asfreq("h")
    expected = (demand.shift(1) + demand.shift(-1)) / 2
    jump = (demand - expected).abs() > MAX_JUMP * expected
    return rows[~rows["datetime"].map(jump)].reset_index(drop=True)
