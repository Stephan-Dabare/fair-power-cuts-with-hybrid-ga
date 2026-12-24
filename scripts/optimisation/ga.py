"""A plain genetic algorithm (GA) that improves power-cut plans."""

import numpy as np
import pandas as pd

from scripts.optimisation.fitness import OBJECTIVES, make_fitness, measure, simple_rota
from scripts.optimisation.plans import EVENINGS, ITEMS, random_plan
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

# Starting values, to be tuned in step 13.
POPULATION = 50
GENERATIONS = 100
TOURNAMENT = 3
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.5
ELITES = 2


def select(population, scores, random):
    """Tournament: pick 3 plans at random and return the best one."""
    players = random.choice(len(population), TOURNAMENT, replace=False)
    return population[max(players, key=lambda player: scores[player])]


def order_crossover(mother, father, random):
    """Copy a section of one evening from the mother, then fill the rest in the father's order."""
    start, end = sorted(random.choice(ITEMS + 1, 2, replace=False))
    section = mother[start:end]
    father = np.roll(father, -end)  # start reading after the section, as in the lecture
    rest = father[~np.isin(father, section)]
    return np.roll(np.concatenate([section, rest]), start)


def mutate(plan, random):
    """In one evening, swap two items or move one item to another place."""
    plan = plan.copy()
    evening = plan[random.integers(EVENINGS)]
    first, second = random.choice(ITEMS, 2, replace=False)
    if random.random() < 0.5:
        evening[[first, second]] = evening[[second, first]]
    else:
        evening[:] = np.insert(np.delete(evening, first), second, evening[first])
    return plan


def make_child(population, scores, random):
    mother = select(population, scores, random)
    father = select(population, scores, random)
    child = mother
    if random.random() < CROSSOVER_RATE:
        child = np.array([order_crossover(m, f, random) for m, f in zip(mother, father)])
    if random.random() < MUTATION_RATE:
        child = mutate(child, random)
    return child


def improve(plan, score, fitness, tries, random):
    """Local search: make one small change at a time and keep it if the score does not drop."""
    for _ in range(tries):
        changed = mutate(plan, random)
        new_score = fitness(changed)
        if new_score >= score:
            plan, score = changed, new_score
    return plan, score


def run_ga(fitness, good_plans, seed=0, size=POPULATION, generations=GENERATIONS, tries=0):
    """Return the best plan, and the best and average fitness of every generation.

    With tries above 0 this is the hybrid GA: the best plan is improved in every generation.
    """
    random = np.random.default_rng(seed)
    population = good_plans + [random_plan(random) for _ in range(size - len(good_plans))]
    scores = [fitness(plan) for plan in population]
    history = [(max(scores), np.mean(scores))]

    for _ in range(generations):
        best_first = np.argsort(scores)[::-1]
        best = best_first[0]
        population[best], scores[best] = improve(
            population[best], scores[best], fitness, tries, random
        )
        elites = [population[i] for i in best_first[:ELITES]]
        children = [make_child(population, scores, random) for _ in range(size - ELITES)]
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
