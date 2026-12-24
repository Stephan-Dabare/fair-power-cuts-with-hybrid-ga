"""Use the plans on what really happened after every planning day of the final year."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from scripts.forecasting.forecast import TEST
from scripts.optimisation.fitness import OBJECTIVES, WEIGHTS, make_fitness, measure, simple_rota
from scripts.optimisation.ga import run_ga
from scripts.optimisation.hybrid import HYBRID, run_local_search
from scripts.optimisation.plans import EVENINGS, HOURS
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

RESULTS = "data/processed/real_weeks.csv"


def real_week(weeks, day):
    """The real demand and shortage, in the same shape as one possible week."""
    week = weeks.loc[day]
    demand = (week["forecast_mw"] * week["demand_ratio"]).to_numpy().reshape(1, EVENINGS, HOURS)
    share = week["shortage_share"].to_numpy().reshape(1, EVENINGS, HOURS)
    return demand, demand * share


def run_day(day):
    """Make the plans from possible weeks only, then measure them on the real week."""
    areas = make_areas()
    weeks = load_weeks()
    demand, shortage = make_scenarios(weeks, day, count=300)
    fitness = make_fitness(areas, demand, shortage)
    rules = [simple_rota(), protected_rota(areas), smart_rota(areas, demand, shortage)]
    plans = {
        "Simple rota": rules[0],
        "Smart rota": rules[2],
        "Local search": run_local_search(fitness, rules[2]),
        "Hybrid GA": run_ga(fitness, rules, HYBRID)[0],
    }
    real = real_week(weeks, day)
    return [(day, name, *measure(plan, areas, *real)) for name, plan in plans.items()]


def summarise(results):
    """Average of every objective, and the cost compared with the simple rota (1.00)."""
    average = results.groupby("method")[OBJECTIVES].mean()
    average["Cost"] = (average / average.loc["Simple rota"] * WEIGHTS).sum(axis=1)
    return average.sort_values("Cost", ascending=False)


if __name__ == "__main__":
    days = load_weeks().loc[TEST].index
    with ProcessPoolExecutor() as pool:
        rows = [row for day_rows in pool.map(run_day, days) for row in day_rows]
    results = pd.DataFrame(rows, columns=["day", "method", *OBJECTIVES])
    results.to_csv(RESULTS, index=False)

    print(f"Average over {len(days)} real weeks:")
    print(summarise(results).round(2).to_string())
