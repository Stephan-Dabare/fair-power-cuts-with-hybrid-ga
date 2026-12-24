"""Compare the scenarios with what really happened, on every planning day of a year."""

import pandas as pd

from scripts.forecasting.forecast import CHOOSE, TEST
from scripts.simulation.scenarios import load_weeks, make_scenarios


def compare_with_reality(weeks, year):
    """Put the simulated shortage beside the real one, as the average MW over the 5 evenings."""
    rows = {}
    for planning_day, week in weeks.loc[year].iterrows():
        _, shortage = make_scenarios(weeks, planning_day, count=1000)
        simulated = pd.Series(shortage.mean(axis=(1, 2)))
        real = week["forecast_mw"] * week["demand_ratio"] * week["shortage_share"]
        rows[planning_day] = {
            "real": real.mean(),
            "expected": simulated.mean(),
            "low": simulated.quantile(0.1),
            "high": simulated.quantile(0.9),
        }
    return pd.DataFrame(rows).T


def summarise(result):
    milder = result["real"] < result["low"]
    worse = result["real"] > result["high"]
    return {
        "Planning days": len(result),
        "Expected shortage (MW)": result["expected"].mean(),
        "Real shortage (MW)": result["real"].mean(),
        "Inside the 80% range (%)": 100 * (~milder & ~worse).mean(),
        "Milder than the range (%)": 100 * milder.mean(),
        "Worse than the range (%)": 100 * worse.mean(),
    }


if __name__ == "__main__":
    weeks = load_weeks()
    years = {"Settings year": CHOOSE, "Final year": TEST}
    table = {name: summarise(compare_with_reality(weeks, year)) for name, year in years.items()}
    print(pd.DataFrame(table).round().astype(int).to_string())
