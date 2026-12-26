"""Compare the hybrid GA with the plain GA, the greedy method and a local search on its own."""

import numpy as np
import pandas as pd

from app.optimisation.fitness import WEIGHTS, compare, make_fitness
from app.optimisation.ga import PLANS, Settings, improve, run_ga
from app.optimisation.greedy import greedy_method
from app.simulation.areas import make_areas
from app.simulation.scenarios import load_weeks, make_scenarios

# The best settings found by tune.py.
PLAIN = Settings(population=10, tournament=5, crossover=0.45, mutation=0.91, swaps=0.23)
HYBRID = Settings(
    population=20, tournament=5, crossover=0.62, mutation=0.45, swaps=0.49, tries=200
)
SEARCH_SWAPS = 0.81


def run_local_search(fitness, plan, swaps=SEARCH_SWAPS, seed=0):
    """The rival: the same local search without a GA."""
    random = np.random.default_rng(seed)
    return improve(plan, fitness(plan), fitness, PLANS, swaps, random)[0]


def make_plans(areas, demand, shortage, weights=WEIGHTS, seed=0):
    """Make one plan with every method, and return the hybrid GA's history too."""
    greedy = greedy_method(areas, demand, shortage)
    fitness = make_fitness(greedy, areas, demand, shortage, weights)
    hybrid, history = run_ga(fitness, [greedy], HYBRID, seed)
    plans = {
        "Greedy method": greedy,
        "Plain GA": run_ga(fitness, [greedy], PLAIN, seed)[0],
        "Hybrid GA": hybrid,
        "Local search": run_local_search(fitness, greedy, seed=seed),
    }
    return plans, history


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    plans, _ = make_plans(areas, *make_scenarios(weeks, day, count=300))

    # Compare on new possible weeks that no plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    print(compare(plans, areas, demand, shortage).round(3).to_string())
