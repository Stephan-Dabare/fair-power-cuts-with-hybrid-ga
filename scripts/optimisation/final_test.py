"""The final test: SR and MBF from repeated runs in the final year, which no tuning has used."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd
from scipy.stats import ttest_rel

from scripts.forecasting.forecast import TEST
from scripts.optimisation.hybrid import HYBRID, PLAIN, SEARCH_SWAPS
from scripts.optimisation.tune import choose_days, run_once
from scripts.simulation.scenarios import load_weeks

METHODS = {"Plain GA": PLAIN, "Hybrid GA": HYBRID, "Local search": SEARCH_SWAPS}
DAYS = 10
RUNS = 20
RESULTS = "data/processed/final_test.csv"


def is_success(fitness, smart):
    """A run is a success if its cost is at least 10% below the cost of the smart rota."""
    return 1 / fitness - 1 <= 0.9 * (1 / smart - 1)


def summarise(results):
    """MBF and SR of every method, overall and by day."""
    by_day = results.groupby(["day", "method"])["fitness"].mean().unstack()
    runs = results[results["method"] != "Smart rota"]
    success = is_success(runs["fitness"], runs["day"].map(by_day["Smart rota"]))
    success_by_day = success.groupby([runs["day"], runs["method"]]).mean().unstack() * 100
    spread = results.groupby(["method", "day"])["fitness"].std().groupby("method").mean()
    overall = pd.DataFrame({"MBF": by_day.mean(), "Spread": spread, "SR %": success_by_day.mean()})
    return overall, by_day, success_by_day


if __name__ == "__main__":
    days = choose_days(load_weeks(), TEST, DAYS)
    jobs = [("Smart rota", None, day, 0) for day in days] + [
        (method, settings, day, seed)
        for method, settings in METHODS.items()
        for day in days
        for seed in range(RUNS)
    ]
    with ProcessPoolExecutor() as pool:
        scores = list(pool.map(run_once, *zip(*jobs)))
    results = pd.DataFrame(jobs, columns=["method", "settings", "day", "run"])
    results = results.drop(columns="settings").assign(fitness=scores)
    results.to_csv(RESULTS, index=False)

    overall, by_day, success_by_day = summarise(results)
    print(overall.round(4).to_string())
    print("\nMBF by day")
    print(by_day.round(3).to_string())
    print("\nSR % by day")
    print(success_by_day.round(0).to_string())
    print("\nPaired t-test on the daily averages, hybrid GA against:")
    hybrid = by_day["Hybrid GA"]
    for other in ["Smart rota", "Plain GA", "Local search"]:
        p_value = ttest_rel(hybrid, by_day[other]).pvalue
        print(f"  {other:12}  gap {(hybrid - by_day[other]).mean():+.4f}  p = {p_value:.3f}")
