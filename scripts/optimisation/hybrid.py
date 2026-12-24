"""Compare the hybrid GA with the plain GA, the smart rota and a local search on its own."""

import numpy as np
import pandas as pd

from scripts.optimisation.fitness import OBJECTIVES, make_fitness, measure, simple_rota
from scripts.optimisation.ga import improve, run_ga
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

# Starting values, to be tuned in step 13. Every method tries about 5,000 plans.
POPULATION = 20
GENERATIONS = 23
TRIES = 200
SEARCH_TRIES = 5000


def run_hybrid_ga(fitness, good_plans, seed=0):
    return run_ga(fitness, good_plans, seed, POPULATION, GENERATIONS, TRIES)


def run_local_search(fitness, plan, seed=0):
    """The rival: the same local search without a GA."""
    return improve(plan, fitness(plan), fitness, SEARCH_TRIES, np.random.default_rng(seed))[0]


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    demand, shortage = make_scenarios(weeks, day, count=300)
    fitness = make_fitness(areas, demand, shortage)
    rules = [simple_rota(), protected_rota(areas), smart_rota(areas, demand, shortage)]
    plans = {
        "Smart rota": rules[2],
        "Plain GA": run_ga(fitness, rules)[0],
        "Local search": run_local_search(fitness, rules[2]),
        "Hybrid GA": run_hybrid_ga(fitness, rules)[0],
    }

    # Compare on new possible weeks that no plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    fitness = make_fitness(areas, demand, shortage)
    table = pd.DataFrame(
        {name: measure(plan, areas, demand, shortage) for name, plan in plans.items()},
        index=OBJECTIVES,
    )
    table.loc["Fitness"] = [fitness(plan) for plan in plans.values()]
    print(table.round(3).to_string())
