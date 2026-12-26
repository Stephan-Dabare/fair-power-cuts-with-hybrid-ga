"""Two hybrid GAs: in every generation, a search improves the best plan of the GA."""

from collections import deque

import pandas as pd

from app.optimisation.fitness import WEIGHTS, compare, make_fitness
from app.optimisation.ga import NEIGHBOURS, Settings, evolve, mutate
from app.optimisation.greedy import greedy_method
from app.simulation.areas import make_areas
from app.simulation.scenarios import load_weeks, make_scenarios

BLOCKED_STEPS = 10  # tabu search does not touch an item again for this many steps


def check_neighbours(plan, fitness, swaps, random):
    """Make 50 neighbours (plans with one small change) and score them."""
    neighbours = [mutate(plan, swaps, random) for _ in range(NEIGHBOURS)]
    return [(fitness(changed), changed, moved) for changed, moved in neighbours]


def hill_climbing(plan, score, fitness, steps, swaps, random):
    """Move to the best neighbour, and stop when no neighbour is better."""
    for step in range(steps):
        neighbours = check_neighbours(plan, fitness, swaps, random)
        new_score, changed, _ = max(neighbours, key=lambda neighbour: neighbour[0])
        if new_score <= score:
            return plan, score, step + 1
        plan, score = changed, new_score
    return plan, score, steps


def tabu_search(plan, score, fitness, steps, swaps, random):
    """Always move to the best allowed neighbour, even a worse one. Return the best plan seen."""
    best, best_score = plan, score
    tabu = deque(maxlen=BLOCKED_STEPS)  # what moved in the last steps
    for _ in range(steps):
        blocked = set().union(*tabu)
        allowed = [
            neighbour
            for neighbour in check_neighbours(plan, fitness, swaps, random)
            if not neighbour[2] & blocked or neighbour[0] > best_score
        ]
        new_score, plan, moved = max(allowed, key=lambda neighbour: neighbour[0])
        tabu.append(moved)
        if new_score > best_score:
            best, best_score = plan, new_score
    return best, best_score, steps


# The search and the best settings of every GA, found by tune.py.
GAS = {
    "Plain GA": (
        None,
        Settings(population=10, tournament=5, crossover=0.45, mutation=0.91, swaps=0.23),
    ),
    "Hybrid GA with hill climbing": (
        hill_climbing,
        Settings(population=10, tournament=5, crossover=0.65, mutation=0.44, swaps=0.67, steps=16),
    ),
    "Hybrid GA with tabu search": (
        tabu_search,
        Settings(population=50, tournament=3, crossover=0.51, mutation=0.54, swaps=0.56, steps=4),
    ),
}


def run_gas(greedy, areas, demand, shortage, weights=WEIGHTS, seed=0):
    """Run the GAs one after another. Yield the GA name and the result of every generation."""
    fitness = make_fitness(greedy, areas, demand, shortage, weights)
    for name, (search, settings) in GAS.items():
        for generation in evolve(fitness, [greedy], settings, search, seed):
            yield name, *generation


def make_plans(areas, demand, shortage, seed=0):
    """Make one plan with every method."""
    greedy = greedy_method(areas, demand, shortage)
    plans = {}
    for name, _, plan, _, _ in run_gas(greedy, areas, demand, shortage, seed=seed):
        plans[name] = plan  # the last generation has the best plan
    plans["Greedy method"] = greedy
    return plans


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    plans = make_plans(areas, *make_scenarios(weeks, day, count=300))

    # Compare on new possible weeks that no plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    print(compare(plans, areas, demand, shortage).round(3).to_string())
