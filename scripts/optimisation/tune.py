"""Random search for good settings. Every method gets the same number of runs."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts.forecasting.forecast import CHOOSE
from scripts.optimisation.fitness import make_fitness, simple_rota
from scripts.optimisation.ga import Settings, run_ga
from scripts.optimisation.hybrid import run_local_search
from scripts.optimisation.rules import protected_rota, smart_rota
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

COUNT = 15  # settings for each method
DAYS = 4


def random_settings(random):
    return Settings(
        population=int(random.choice([10, 20, 50])),
        tournament=int(random.choice([2, 3, 5])),
        crossover=round(random.uniform(0.3, 0.9), 2),
        mutation=round(random.uniform(0.2, 1), 2),
        swaps=round(random.uniform(0, 1), 2),
    )


def choose_settings():
    """The starting values and 14 random settings for every method."""
    random = np.random.default_rng(0)
    plain, hybrid, search = [Settings()], [Settings(population=20, tries=200)], [0.5]
    for _ in range(COUNT - 1):
        plain.append(random_settings(random))
        tries = int(random.choice([25, 50, 100, 200, 400]))
        hybrid.append(random_settings(random)._replace(tries=tries))
        search.append(round(random.uniform(0, 1), 2))
    return {"Plain GA": plain, "Hybrid GA": hybrid, "Local search": search}


def choose_days(weeks, year, count):
    """Planning days spread evenly over one year."""
    days = weeks.loc[year].index
    return days[np.linspace(0, len(days) - 1, count + 2).astype(int)[1:-1]]


def run_once(method, settings, day, seed=0):
    """Search on 300 possible weeks, then return the fitness on 1,000 new weeks."""
    areas = make_areas()
    weeks = load_weeks()
    demand, shortage = make_scenarios(weeks, day, count=300)
    fitness = make_fitness(areas, demand, shortage)
    smart = smart_rota(areas, demand, shortage)
    if method == "Smart rota":
        plan = smart
    elif method == "Local search":
        plan = run_local_search(fitness, smart, settings, seed)
    else:
        plan = run_ga(fitness, [simple_rota(), protected_rota(areas), smart], settings, seed)[0]
    return make_fitness(areas, *make_scenarios(weeks, day, count=1000, seed=1))(plan)


if __name__ == "__main__":
    days = choose_days(load_weeks(), CHOOSE, DAYS)  # the final year is never used for tuning
    print("Planning days:", *days.strftime("%d %b %Y"), sep="  ")

    jobs = [
        (method, settings, day)
        for method, options in choose_settings().items()
        for settings in options
        for day in days
    ]
    with ProcessPoolExecutor() as pool:
        scores = list(pool.map(run_once, *zip(*jobs)))

    table = pd.DataFrame(jobs, columns=["method", "settings", "day"]).assign(fitness=scores)
    for method, rows in table.groupby("method"):
        average = rows.groupby("settings")["fitness"].mean().sort_values(ascending=False)
        print(f"\n{method}")
        for settings, fitness in average.items():
            print(f"  {fitness:.4f}  {settings}")
