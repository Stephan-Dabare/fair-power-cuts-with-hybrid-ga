"""Repeat the final test with other weights and other areas, to see if our choices matter."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from scripts.forecasting.forecast import TEST
from scripts.optimisation.fitness import make_fitness, simple_rota
from scripts.optimisation.ga import run_ga
from scripts.optimisation.hybrid import HYBRID, run_local_search
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.optimisation.tune import choose_days
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

DAYS = 10
RUNS = 3
AGREED = {"weights": (0.5, 0.3, 0.2), "essential_areas": 9, "area_seed": 0}
CASES = {
    "Agreed choices": AGREED,
    "Equal weights": AGREED | {"weights": (1 / 3, 1 / 3, 1 / 3)},
    "Grid safety first (70/20/10)": AGREED | {"weights": (0.7, 0.2, 0.1)},
    "Essential first (30/50/20)": AGREED | {"weights": (0.3, 0.5, 0.2)},
    "Fairness first (30/20/50)": AGREED | {"weights": (0.3, 0.2, 0.5)},
    "6 essential areas": AGREED | {"essential_areas": 6},
    "12 essential areas": AGREED | {"essential_areas": 12},
    "Other area sizes": AGREED | {"area_seed": 1},
}


def cost_cut(fitness, smart):
    """How much lower the cost is than the cost of the smart rota, in percent."""
    return 100 * (1 - (1 / fitness - 1) / (1 / smart - 1))


def run_case(case, day, seed):
    """Return the cost cut of the hybrid GA and of the local search, on 1,000 new weeks."""
    weights, essential_areas, area_seed = CASES[case].values()
    areas = make_areas(essential_areas, area_seed)
    weeks = load_weeks()
    demand, shortage = make_scenarios(weeks, day, count=300)
    fitness = make_fitness(areas, demand, shortage, weights)
    rules = [simple_rota(), protected_rota(areas), smart_rota(areas, demand, shortage)]
    hybrid = run_ga(fitness, rules, HYBRID, seed)[0]
    search = run_local_search(fitness, rules[2], seed=seed)

    new_fitness = make_fitness(areas, *make_scenarios(weeks, day, count=1000, seed=1), weights)
    smart = new_fitness(rules[2])
    return case, day, cost_cut(new_fitness(hybrid), smart), cost_cut(new_fitness(search), smart)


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
