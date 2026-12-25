"""Clean the raw power data, following docs/forecasting/cleaning_rules.md."""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/PGCB_date_power_demand.xlsx")
CLEAN_FILE = Path("data/processed/hourly_clean.csv")
COLUMNS = ["datetime", "demand_mw", "generation_mw", "load_shedding"]

DEMAND_START = pd.Timestamp("2018-01-01")
BLACKOUT_DAY = pd.Timestamp("2022-10-04")

MIN_DEMAND = 2_500  # MW
MAX_IMBALANCE = 0.05  # demand against generation plus load shedding
MAX_GAP = 3  # hours


def load_raw():
    """Read the columns we need and put the rows in time order."""
    return pd.read_excel(RAW_FILE, usecols=COLUMNS).sort_values("datetime", kind="stable")


def select_rows(raw):
    """Keep on-the-hour rows from 2018, without the blackout day."""
    time = raw["datetime"]
    on_the_hour = time.dt.minute == 0
    recent = time >= DEMAND_START
    blackout = time.dt.normalize() == BLACKOUT_DAY
    return raw[on_the_hour & recent & ~blackout]


def remove_wrong_values(rows):
    """Remove rows where demand is far too low, or where the three numbers do not add up."""
    demand = rows["demand_mw"]
    supplied_or_cut = rows["generation_mw"] + rows["load_shedding"]
    balanced = (demand - supplied_or_cut).abs() <= MAX_IMBALANCE * supplied_or_cut
    return rows[balanced & (demand >= MIN_DEMAND)]


def fill_short_gaps(rows):
    """Keep one row per hour, fill up to 3 missing hours in a row, and mark the filled hours."""
    hourly = rows.drop_duplicates("datetime").set_index("datetime").asfreq("h")
    missing = hourly["demand_mw"].isna()
    hourly = hourly.interpolate(limit=MAX_GAP)
    hourly["filled"] = missing & hourly["demand_mw"].notna()
    return hourly


def clean(raw):
    """Apply every rule in the agreed order."""
    return fill_short_gaps(remove_wrong_values(select_rows(raw)))


if __name__ == "__main__":
    hourly = clean(load_raw())
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    hourly.round(1).to_csv(CLEAN_FILE)
    empty = hourly["demand_mw"].isna().sum()
    print(f"{len(hourly):,} hours: {hourly['filled'].sum()} filled, {empty} left empty")
