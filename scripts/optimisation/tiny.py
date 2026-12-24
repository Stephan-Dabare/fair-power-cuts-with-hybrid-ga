"""Tiny problems where every plan can be checked, to see how often each method finds the best."""

from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np
import pandas as pd

from scripts.forecasting.forecast import CHOOSE
from scripts.optimisation.fitness import WEIGHTS, measure
from scripts.optimisation.ga import improve, run_ga
from scripts.optimisation.hybrid import HYBRID, PLAIN, SEARCH_SWAPS
from scripts.optimisation.plans import random_plan
from scripts.optimisation.tune import choose_days
from scripts.simulation.scenarios import load_weeks, make_scenarios

AREAS = 7  # 7 areas and 2 dividers in one evening of 3 hours give 181,440 different plans
HOURS = 3
ITEMS = AREAS + HOURS - 1
PROBLEMS = 10
RUNS = 100
BUDGETS = [500, 2000]  # plans that each run may try


def new_plan(random):
    return random_plan(random, evenings=1, items=ITEMS)


def make_problem(number):
    """Return the fitness function of one tiny problem, with its own day and its own areas."""
    random = np.random.default_rng(number)
    size = random.lognormal(sigma=0.4, size=AREAS)
    areas = pd.DataFrame({"share": 0.2 * size / size.sum(), "essential": False})
    areas.loc[random.choice(AREAS, 2, replace=False), "essential"] = True

    weeks = load_weeks()
    day = choose_days(weeks, CHOOSE, PROBLEMS)[number]
    demand, shortage = make_scenarios(weeks, day, count=100)
    week = demand[:, :1, :HOURS], shortage[:, :1, :HOURS]
    rota = measure(np.array([[1, 2, 8, 3, 4, 9, 5, 6, 7]]), areas, *week)
    return lambda plan: 1 / (1 + (WEIGHTS * measure(plan, areas, *week) / rota).sum())


def best_fitness(fitness):
    """Check every plan. Swapping the dividers 8 and 9 changes nothing, so 8 always comes first."""
    orders = permutations(range(1, ITEMS + 1))
    return max(fitness(np.array([order])) for order in orders if order.index(8) < order.index(9))


def run_problem(number):
    """Return how often each method finds the best plan (%), starting from random plans."""
    fitness = make_problem(number)
    best = best_fitness(fitness)
    rows = []
    for budget in BUDGETS:
        for seed in range(RUNS):
            random = np.random.default_rng(seed)
            start = new_plan(random)
            plans = {
                "Plain GA": run_ga(fitness, [], PLAIN, seed, budget, new_plan)[0],
                "Hybrid GA": run_ga(fitness, [], HYBRID, seed, budget, new_plan)[0],
                "Local search": improve(
                    start, fitness(start), fitness, budget, SEARCH_SWAPS, random
                )[0],
            }
            found = {name: 100 * np.isclose(fitness(plan), best) for name, plan in plans.items()}
            rows.append({"Plans": budget, "Problem": number + 1} | found)
    return pd.DataFrame(rows).groupby(["Plans", "Problem"]).mean()


if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        table = pd.concat(pool.map(run_problem, range(PROBLEMS)))
    print(f"Runs that found the true best plan (%), {RUNS} runs for each problem:")
    print(table.unstack("Plans").round(0).astype(int).to_string())
    print("\nAverage:")
    print(table.groupby("Plans").mean().round(1).to_string())
