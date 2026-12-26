"""Give every power-cut plan one score. Higher is better, and the greedy method is the baseline."""

import numpy as np
import pandas as pd

from app.optimisation.greedy import greedy_method
from app.optimisation.plans import apply_plan, random_plan
from app.simulation.areas import make_areas
from app.simulation.scenarios import load_weeks, make_scenarios

OBJECTIVES = ["Not covered (MWh)", "Essential hours", "Unfairness"]
WEIGHTS = np.array([0.5, 0.3, 0.2])


def measure(plan, areas, demand, shortage):
    """Return the three objectives, averaged over all possible weeks. Lower is better."""
    uncovered, cut = apply_plan(plan, areas["share"].to_numpy(), demand, shortage)
    hours = cut.sum(axis=1)  # weeks x areas
    essential = areas["essential"].to_numpy()
    essential_hours = hours[:, essential].sum(axis=1)
    unfairness = hours[:, ~essential].std(axis=1)
    return np.array([uncovered.mean(), essential_hours.mean(), unfairness.mean()])


def make_fitness(greedy, areas, demand, shortage, weights=WEIGHTS):
    """Return a function that scores any plan against the greedy plan on these possible weeks."""
    baseline = measure(greedy, areas, demand, shortage)
    baseline[baseline == 0] = 1  # on a very mild day it covers everything, and 0 cannot divide

    def fitness(plan):
        cost = (weights * measure(plan, areas, demand, shortage) / baseline).sum()
        return 1 / (1 + cost)

    return fitness


def cost_cut(fitness, greedy):
    """How much lower the cost is than the cost of the greedy method, in percent."""
    return 100 * (1 - (1 / fitness - 1) / (1 / greedy - 1))


def compare(plans, areas, demand, shortage):
    """A table with one column for each plan: the three objectives and the fitness."""
    fitness = make_fitness(plans["Greedy method"], areas, demand, shortage)
    table = pd.DataFrame(
        {name: measure(plan, areas, demand, shortage) for name, plan in plans.items()},
        index=OBJECTIVES,
    )
    table.loc["Fitness"] = [fitness(plan) for plan in plans.values()]
    return table


if __name__ == "__main__":
    areas = make_areas()
    demand, shortage = make_scenarios(load_weeks(), pd.Timestamp("2024-05-02"), count=1000)
    plans = {
        "Random plan": random_plan(np.random.default_rng(0)),
        "Greedy method": greedy_method(areas, demand, shortage),
    }
    print(compare(plans, areas, demand, shortage).round(2).to_string())
