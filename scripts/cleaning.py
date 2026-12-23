"""Clean the raw power data, following docs/cleaning_rules.md."""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/PGCB_date_power_demand.xlsx")
COLUMNS = ["datetime", "demand_mw", "generation_mw", "load_shedding"]

DEMAND_START = pd.Timestamp("2018-01-01")
BLACKOUT_DAY = pd.Timestamp("2022-10-04")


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
