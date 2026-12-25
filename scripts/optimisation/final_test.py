"""The final test: SR and MBF from repeated runs in the final year, which no tuning has used."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd
from scipy.stats import ttest_rel

from scripts.forecasting.forecast import TEST
from scripts.optimisation.fitness import cost_cut, make_fitness
from scripts.optimisation.hybrid import make_plans
from scripts.optimisation.tune import choose_days
from scripts.simulation.areas import make_areas
from scripts.simulation.scenarios import load_weeks, make_scenarios

METHODS = ["Smart rota", "Plain GA", "Hybrid GA", "Local search"]
DAYS = 10
RUNS = 20
RESULTS = "data/processed/final_test.csv"


def run_day(day, seed):
    """Make the plans from 300 possible weeks, then score them on 1,000 new weeks."""
    areas = make_areas()
    weeks = load_weeks()
    plans = make_plans(areas, *make_scenarios(weeks, day, count=300), seed=seed)
    fitness = make_fitness(areas, *make_scenarios(weeks, day, count=1000, seed=1))
    return {"day": day, "run": seed} | {method: fitness(plans[method]) for method in METHODS}


def summarise(results):
    """MBF and SR (%) by day. A success cuts the cost of the smart rota by at least 10%."""
    fitness = results[METHODS]
    success = fitness.apply(cost_cut, smart=fitness["Smart rota"]) >= 10
    return fitness.groupby(results["day"]).mean(), 100 * success.groupby(results["day"]).mean()


if __name__ == "__main__":
    days = choose_days(load_weeks(), TEST, DAYS)
    jobs = [(day, seed) for day in days for seed in range(RUNS)]
    with ProcessPoolExecutor() as pool:
        results = pd.DataFrame(pool.map(run_day, *zip(*jobs)))
    results.to_csv(RESULTS, index=False)

    mbf, sr = summarise(results)
    print(pd.DataFrame({"MBF": mbf.mean(), "SR %": sr.mean()}).round(4).to_string())
    print("\nMBF by day")
    print(mbf.round(3).to_string())
    print("\nSR % by day")
    print(sr.round(0).to_string())
    print("\nPaired t-test on the daily averages, hybrid GA against:")
    for other in ["Smart rota", "Plain GA", "Local search"]:
        gap = mbf["Hybrid GA"] - mbf[other]
        p_value = ttest_rel(mbf["Hybrid GA"], mbf[other]).pvalue
        print(f"  {other:12}  gap {gap.mean():+.4f}  p = {p_value:.3f}")
