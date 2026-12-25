"""Repeat the final test with other weights and other areas, to see if our choices matter."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from scripts.forecasting.forecast import TEST
from scripts.optimisation.fitness import WEIGHTS, cost_cut, make_fitness
from scripts.optimisation.hybrid import make_plans
from scripts.optimisation.tune import choose_days
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

DAYS = 10
RUNS = 3
AGREED_AREAS = make_areas()
CASES = {  # name: (areas, weights)
    "Agreed choices": (AGREED_AREAS, WEIGHTS),
    "Equal weights": (AGREED_AREAS, (1 / 3, 1 / 3, 1 / 3)),
    "Grid safety first (70/20/10)": (AGREED_AREAS, (0.7, 0.2, 0.1)),
    "Essential first (30/50/20)": (AGREED_AREAS, (0.3, 0.5, 0.2)),
    "Fairness first (30/20/50)": (AGREED_AREAS, (0.3, 0.2, 0.5)),
    "6 essential areas": (make_areas(essential_areas=6), WEIGHTS),
    "12 essential areas": (make_areas(essential_areas=12), WEIGHTS),
    "Other area sizes": (make_areas(seed=1), WEIGHTS),
}


def run_case(case, day, seed):
    """Return the cost cut of the hybrid GA and of the local search, on 1,000 new weeks."""
    areas, weights = CASES[case]
    weeks = load_weeks()
    plans = make_plans(areas, *make_scenarios(weeks, day, count=300), weights, seed)

    fitness = make_fitness(areas, *make_scenarios(weeks, day, count=1000, seed=1), weights)
    score = {name: fitness(plan) for name, plan in plans.items()}
    smart = score["Smart rota"]
    return case, day, cost_cut(score["Hybrid GA"], smart), cost_cut(score["Local search"], smart)


if __name__ == "__main__":
    days = choose_days(load_weeks(), TEST, DAYS)
    jobs = [(case, day, seed) for case in CASES for day in days for seed in range(RUNS)]
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(run_case, *zip(*jobs)))
    results = pd.DataFrame(rows, columns=["case", "day", "Hybrid GA", "Local search"])
    by_day = results.groupby(["case", "day"], sort=False).mean()

    print("Average cost cut against the smart rota (%), and the hybrid GA's worst day:")
    table = by_day.groupby("case", sort=False).mean()
    table["Hybrid GA, worst day"] = by_day["Hybrid GA"].groupby("case", sort=False).min()
    print(table.round(1).to_string())
