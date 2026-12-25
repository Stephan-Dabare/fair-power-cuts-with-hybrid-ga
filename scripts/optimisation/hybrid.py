"""Compare the hybrid GA with the plain GA, the smart rota and a local search on its own."""

import numpy as np
import pandas as pd

from scripts.optimisation.fitness import OBJECTIVES, WEIGHTS, make_fitness, measure
from scripts.optimisation.ga import PLANS, Settings, improve, run_ga
from scripts.optimisation.rules import make_rules
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

# The best settings found by tune.py.
PLAIN = Settings(population=10, tournament=5, crossover=0.45, mutation=0.91, swaps=0.23)
HYBRID = Settings(
    population=20, tournament=5, crossover=0.62, mutation=0.45, swaps=0.49, tries=200
)
SEARCH_SWAPS = 0.98


def run_local_search(fitness, plan, swaps=SEARCH_SWAPS, seed=0):
    """The rival: the same local search without a GA."""
    random = np.random.default_rng(seed)
    return improve(plan, fitness(plan), fitness, PLANS, swaps, random)[0]


def make_plans(areas, demand, shortage, weights=WEIGHTS, seed=0):
    """Make one plan with every method, all from the same possible weeks."""
    fitness = make_fitness(areas, demand, shortage, weights)
    rules = make_rules(areas, demand, shortage)
    start = list(rules.values())
    return rules | {
        "Plain GA": run_ga(fitness, start, PLAIN, seed)[0],
        "Hybrid GA": run_ga(fitness, start, HYBRID, seed)[0],
        "Local search": run_local_search(fitness, rules["Smart rota"], seed=seed),
    }


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    plans = make_plans(areas, *make_scenarios(weeks, day, count=300))

    # Compare on new possible weeks that no plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    fitness = make_fitness(areas, demand, shortage)
    table = pd.DataFrame(
        {name: measure(plan, areas, demand, shortage) for name, plan in plans.items()},
        index=OBJECTIVES,
    )
    table.loc["Fitness"] = [fitness(plan) for plan in plans.values()]
    print(table.round(3).to_string())
