"""The greedy method: one simple rule makes a timetable, and the GA has to beat it."""

import numpy as np

BAD_WEEK = 0.95  # it prepares for a shortage that only 1 week in 20 exceeds


def greedy_method(areas, demand, shortage):
    """Always give the next area to the hour that needs it most. Areas cut least so far go first."""
    needed = shortage / demand  # as a share of demand, like the area sizes
    _, evenings, hours = needed.shape
    dividers = range(len(areas) + 1, len(areas) + hours)
    hours_cut = dict.fromkeys(areas.index, 0)
    plan = []
    for evening in range(evenings):
        bad_week = np.quantile(needed[:, evening], BAD_WEEK, axis=0)
        covered = np.zeros(hours)
        groups = [[] for _ in range(hours)]
        for area in sorted(areas.index, key=lambda a: (areas["essential"][a], hours_cut[a])):
            hour = np.argmax(bad_week - covered)
            groups[hour].append(area)
            hours_cut[area] += (needed[:, evening, hour] > covered[hour]).mean()
            covered[hour] += areas["share"][area]

        evening_list = groups[0]
        for divider, group in zip(dividers, groups[1:]):
            evening_list += [divider, *group]
        plan.append(evening_list)
    return np.array(plan)
