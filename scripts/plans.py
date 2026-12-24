"""Read a power-cut plan and apply it to many possible weeks.

A plan has one list per evening. Each list holds the 60 areas and 5 dividers in some order.
The dividers split the list into 6 groups, one for each hour from 17:00 to 22:00.
"""

import numpy as np
import pandas as pd

from scripts.areas import AREAS, make_areas
from scripts.evaluate_forecast import ERRORS_FILE
from scripts.forecast import EVENING_HOURS, EVENINGS_AHEAD
from scripts.scenarios import load_shortages, make_scenarios, make_weeks

EVENINGS = len(EVENINGS_AHEAD)
HOURS = len(EVENING_HOURS)
ITEMS = AREAS + HOURS - 1  # numbers 1 to 60 are areas, 61 to 65 are dividers


def random_plan(random):
    return np.array([random.permutation(ITEMS) + 1 for _ in range(EVENINGS)])


def split_into_hours(evening_list):
    """Return 6 groups of areas, in the order they would be cut."""
    groups = np.split(evening_list, np.flatnonzero(evening_list > AREAS))
    return [group[group <= AREAS] for group in groups]


def apply_plan(plan, share, demand, shortage):
    """Cut areas in list order, in every possible week, until the shortage is covered.

    Returns the uncovered shortage in MWh for each week, and which areas were cut
    (weeks x evenings x areas).
    """
    needed = shortage / demand  # as a share of demand, like the area sizes
    cut = np.zeros((len(demand), EVENINGS, AREAS), dtype=bool)
    uncovered = np.zeros(len(demand))

    for evening, evening_list in enumerate(plan):
        for hour, group in enumerate(split_into_hours(evening_list)):
            size = share[group - 1]
            already_cut = size.cumsum() - size
            now_needed = needed[:, evening, hour]
            cut[:, evening, group - 1] = already_cut < now_needed[:, None]
            uncovered += np.maximum(now_needed - size.sum(), 0) * demand[:, evening, hour]
    return uncovered, cut


if __name__ == "__main__":
    weeks = make_weeks(pd.read_csv(ERRORS_FILE, parse_dates=["evening"]), load_shortages())
    demand, shortage = make_scenarios(weeks, pd.Timestamp("2024-05-02"), count=1000)
    areas = make_areas()

    plan = random_plan(np.random.default_rng(0))
    print("First evening of a random plan:")
    for hour, group in zip(EVENING_HOURS, split_into_hours(plan[0])):
        print(f"  {hour}:00  {' '.join(map(str, group))}")

    uncovered, cut = apply_plan(plan, areas["share"].to_numpy(), demand, shortage)
    hours_cut = cut.sum(axis=1)
    print("\nAverage over 1,000 possible weeks:")
    print(f"  Shortage {shortage.sum(axis=(1, 2)).mean():,.0f} MWh, "
          f"not covered {uncovered.mean():,.0f} MWh")
    print(f"  Hours cut: ordinary areas {hours_cut[:, ~areas['essential']].mean():.1f}, "
          f"essential areas {hours_cut[:, areas['essential']].mean():.1f}")
