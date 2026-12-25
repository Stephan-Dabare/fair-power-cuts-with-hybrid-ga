"""Three simple rules that an operator could follow. The GA has to beat them."""

import numpy as np
import pandas as pd

from scripts.optimisation.fitness import OBJECTIVES, make_fitness, measure, simple_rota
from scripts.optimisation.plans import EVENINGS, HOURS, split_into_hours
from scripts.simulation.areas import AREAS, make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

BAD_WEEK = 0.95  # the smart rota prepares for a shortage that only 1 week in 20 exceeds


def join_hours(groups):
    """Put a divider between the 6 groups of one evening. The opposite of split_into_hours."""
    evening_list = list(groups[0])
    for divider, group in enumerate(groups[1:], start=AREAS + 1):
        evening_list += [divider, *group]
    return evening_list


def protected_rota(areas):
    """The simple rota, but essential areas move to the end of their hour."""
    essential = areas["essential"]
    return np.array([
        join_hours([sorted(group, key=essential.get) for group in split_into_hours(evening_list)])
        for evening_list in simple_rota()
    ])


def smart_rota(areas, demand, shortage):
    """Give each area to the hour that needs it most. Areas cut least so far go first."""
    needed = shortage / demand  # as a share of demand, like the area sizes
    hours_cut = dict.fromkeys(areas.index, 0)
    plan = []
    for evening in range(EVENINGS):
        bad_week = np.quantile(needed[:, evening], BAD_WEEK, axis=0)
        covered = np.zeros(HOURS)
        groups = [[] for _ in range(HOURS)]
        for area in sorted(areas.index, key=lambda a: (areas["essential"][a], hours_cut[a])):
            hour = np.argmax(bad_week - covered)
            groups[hour].append(area)
            hours_cut[area] += (needed[:, evening, hour] > covered[hour]).mean()
            covered[hour] += areas["share"][area]
        plan.append(join_hours(groups))
    return np.array(plan)


def make_rules(areas, demand, shortage):
    """All three rules, by name. The GA also starts from these plans."""
    return {
        "Simple rota": simple_rota(),
        "Protected rota": protected_rota(areas),
        "Smart rota": smart_rota(areas, demand, shortage),
    }


if __name__ == "__main__":
    areas = make_areas()
    demand, shortage = make_scenarios(load_weeks(), pd.Timestamp("2024-05-02"), count=1000)
    fitness = make_fitness(areas, demand, shortage)

    plans = make_rules(areas, demand, shortage)
    table = pd.DataFrame(
        {name: measure(plan, areas, demand, shortage) for name, plan in plans.items()},
        index=OBJECTIVES,
    )
    table.loc["Fitness"] = [fitness(plan) for plan in plans.values()]
    print(table.round(2).to_string())
