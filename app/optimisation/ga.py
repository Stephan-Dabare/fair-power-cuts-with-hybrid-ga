"""A genetic algorithm (GA) that improves power-cut plans."""

from typing import NamedTuple

import numpy as np
import pandas as pd

from app.optimisation.fitness import compare, make_fitness
from app.optimisation.greedy import greedy_method
from app.optimisation.plans import random_plan
from app.simulation.areas import make_areas
from app.simulation.scenarios import load_weeks, make_scenarios

PLANS = 5000  # every method tries about this many plans
ELITES = 2
NEIGHBOURS = 50  # plans that hill climbing and tabu search check in every step


class Settings(NamedTuple):
    """The starting values of the plain GA."""

    population: int = 50
    tournament: int = 3
    crossover: float = 0.8  # share of children made by crossover
    mutation: float = 0.5  # share of children that get one small change
    swaps: float = 0.5  # share of small changes that swap two items, the others move one
    steps: int = 0  # hybrid GAs only: search steps on the best plan in every generation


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
    """In one evening, swap two items or move one item. Return the new plan and what moved."""
    plan = plan.copy()
    number = random.integers(len(plan))
    evening = plan[number]
    first, second = random.choice(len(evening), 2, replace=False)
    if random.random() < swaps:
        moved = {(number, evening[first]), (number, evening[second])}
        evening[[first, second]] = evening[[second, first]]
    else:
        moved = {(number, evening[first])}
        evening[:] = np.insert(np.delete(evening, first), second, evening[first])
    return plan, moved


def make_child(population, scores, settings, random):
    mother = select(population, scores, settings.tournament, random)
    father = select(population, scores, settings.tournament, random)
    child = mother
    if random.random() < settings.crossover:
        child = np.array([order_crossover(m, f, random) for m, f in zip(mother, father)])
    if random.random() < settings.mutation:
        child, _ = mutate(child, settings.swaps, random)
    return child


def evolve(fitness, good_plans, settings=Settings(), search=None, seed=0, plans=PLANS):
    """After every generation, yield plans tried, best plan, best fitness and average fitness.

    With a search (hill climbing or tabu search) it becomes a hybrid GA.
    """
    random = np.random.default_rng(seed)
    size = settings.population
    population = good_plans + [random_plan(random) for _ in range(size - len(good_plans))]
    scores = [fitness(plan) for plan in population]
    tried = size
    yield tried, population[np.argmax(scores)], max(scores), np.mean(scores)

    while tried < plans:
        best_first = np.argsort(scores)[::-1]
        if search:
            best = best_first[0]
            steps = min(settings.steps, (plans - tried) // NEIGHBOURS)
            population[best], scores[best], used = search(
                population[best], scores[best], fitness, steps, settings.swaps, random
            )
            tried += used * NEIGHBOURS
        elites = [population[i] for i in best_first[:ELITES]]
        children = [make_child(population, scores, settings, random) for _ in range(size - ELITES)]
        scores = [scores[i] for i in best_first[:ELITES]] + [fitness(child) for child in children]
        population = elites + children
        tried += len(children)
        yield tried, population[np.argmax(scores)], max(scores), np.mean(scores)


def run_ga(*args, **options):
    """Run evolve to the end. Return the best plan and the history of the fitness."""
    generations = list(evolve(*args, **options))
    history = [(best, average) for _, _, best, average in generations]
    return generations[-1][1], pd.DataFrame(history, columns=["best", "average"])


if __name__ == "__main__":
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp("2024-05-02")
    demand, shortage = make_scenarios(weeks, day, count=300)
    greedy = greedy_method(areas, demand, shortage)
    best, history = run_ga(make_fitness(greedy, areas, demand, shortage), [greedy])
    print("Fitness by generation:")
    print(history.iloc[::20].round(3).to_string())

    # Compare on new possible weeks that neither plan was built from.
    demand, shortage = make_scenarios(weeks, day, count=1000, seed=1)
    plans = {"Greedy method": greedy, "Plain GA": best}
    print("\nOn 1,000 new possible weeks:")
    print(compare(plans, areas, demand, shortage).round(3).to_string())
