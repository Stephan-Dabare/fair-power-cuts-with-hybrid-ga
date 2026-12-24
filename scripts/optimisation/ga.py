"""A genetic algorithm (GA) that improves power-cut plans."""

from typing import NamedTuple

import numpy as np
import pandas as pd

from scripts.optimisation.fitness import OBJECTIVES, make_fitness, measure, simple_rota
from scripts.optimisation.plans import random_plan
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

PLANS = 5000  # every method tries about this many plans
ELITES = 2


class Settings(NamedTuple):
    """The starting values of the plain GA. With tries above 0 it becomes the hybrid GA."""

    population: int = 50
    tournament: int = 3
    crossover: float = 0.8  # share of children made by crossover
    mutation: float = 0.5  # share of children that get one small change
    swaps: float = 0.5  # share of small changes that swap two items, the others move one
    tries: int = 0  # local search tries on the best plan in every generation


def select(population, scores, tournament, random):
    """Tournament: pick a few plans at random and return the best one."""
    players = random.choice(len(population), tournament, replace=False)
    return population[max(players, key=lambda player: scores[player])]


def order_crossover(mother, father, random):
    """Copy a section of one evening from the mother, then fill the rest in the father's order."""
    start, end = sorted(random.choice(len(mother) + 1, 2, replace=False))
    section = mother[start:end]
    father = np.roll(father, -end)  # start reading after the section, as in the lecture
    rest = father[~np.isin(father, section)]
    return np.roll(np.concatenate([section, rest]), start)


def mutate(plan, swaps, random):
    """In one evening, swap two items or move one item to another place."""
    plan = plan.copy()
    evening = plan[random.integers(len(plan))]
    first, second = random.choice(len(evening), 2, replace=False)
    if random.random() < swaps:
        evening[[first, second]] = evening[[second, first]]
    else:
        evening[:] = np.insert(np.delete(evening, first), second, evening[first])
    return plan


def make_child(population, scores, settings, random):
    mother = select(population, scores, settings.tournament, random)
    father = select(population, scores, settings.tournament, random)
    child = mother
    if random.random() < settings.crossover:
        child = np.array([order_crossover(m, f, random) for m, f in zip(mother, father)])
    if random.random() < settings.mutation:
        child = mutate(child, settings.swaps, random)
    return child


def improve(plan, score, fitness, tries, swaps, random):
    """Local search: make one small change at a time and keep it if the score does not drop."""
    for _ in range(tries):
        changed = mutate(plan, swaps, random)
        new_score = fitness(changed)
        if new_score >= score:
            plan, score = changed, new_score
    return plan, score


def run_ga(
    fitness, good_plans, settings=Settings(), seed=0, plans=PLANS, new_plan=random_plan
):
    """Return the best plan, and the best and average fitness of every generation."""
    random = np.random.default_rng(seed)
    size, tries = settings.population, settings.tries
    generations = round((plans - size) / (size - ELITES + tries))
    population = good_plans + [new_plan(random) for _ in range(size - len(good_plans))]
    scores = [fitness(plan) for plan in population]
    history = [(max(scores), np.mean(scores))]

    for _ in range(generations):
        best_first = np.argsort(scores)[::-1]
        best = best_first[0]
        population[best], scores[best] = improve(
            population[best], scores[best], fitness, tries, settings.swaps, random
        )
        elites = [population[i] for i in best_first[:ELITES]]
        children = [make_child(population, scores, settings, random) for _ in range(size - ELITES)]
        scores = [scores[i] for i in best_first[:ELITES]] + [fitness(child) for child in children]
        population = elites + children
        history.append((max(scores), np.mean(scores)))

    return population[np.argmax(scores)], pd.DataFrame(history, columns=["best", "average"])


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    demand, shortage = make_scenarios(weeks, day, count=300)
    rules = [simple_rota(), protected_rota(areas), smart_rota(areas, demand, shortage)]
    best, history = run_ga(make_fitness(areas, demand, shortage), rules)
    print("Fitness by generation:")
    print(history.iloc[::20].round(3).to_string())

    # Compare on new possible weeks that neither plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    fitness = make_fitness(areas, demand, shortage)
    plans = {"Smart rota": rules[2], "Plain GA": best}
    table = pd.DataFrame(
        {name: measure(plan, areas, demand, shortage) for name, plan in plans.items()},
        index=OBJECTIVES,
    )
    table.loc["Fitness"] = [fitness(plan) for plan in plans.values()]
    print("\nOn 1,000 new possible weeks:")
    print(table.round(3).to_string())
