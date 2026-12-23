"""Rebuild the two comparison tables in docs/forecast.md, without using the final test year."""

from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from scripts.forecast import CHOOSE, INPUTS, LEARN, load_evenings, make_rows, new_model

RECENT = ["ahead", "hour", "last_evening", "last_week", "last_28_evenings"]
FESTIVALS = ["days_from_fitr", "days_from_adha", "ramadan"]
INPUT_GROUPS = {
    "Recent demand only": RECENT,
    "+ day of the week": RECENT + ["weekday"],
    "+ time of year": RECENT + ["weekday", "day_of_year"],
    "+ Eid and Ramadan": RECENT + ["weekday", "day_of_year"] + FESTIVALS,
}


def ridge():
    """A linear model needs categories as separate columns, and numbers on the same scale."""
    categories = ["ahead", "hour", "weekday"]
    numbers = [name for name in INPUTS if name not in categories]
    prepare = make_column_transformer((OneHotEncoder(), categories), (StandardScaler(), numbers))
    return make_pipeline(prepare, Ridge())


def average_error(model, inputs, learn, choose):
    """Train on the learning years and return the error (%) on the year for choosing settings."""
    model.fit(learn[inputs], learn["demand"] / learn["usual"])
    forecast = model.predict(choose[inputs]) * choose["usual"]
    return 100 * ((forecast - choose["demand"]).abs() / choose["demand"]).mean()


if __name__ == "__main__":
    demand, measured = load_evenings()
    learn = make_rows(demand, measured, LEARN)
    choose = make_rows(demand, measured, CHOOSE)

    for name, inputs in INPUT_GROUPS.items():
        print(f"{name:<20} {average_error(new_model(), inputs, learn, choose):.1f}%")

    forest = RandomForestRegressor(
        n_estimators=200, min_samples_leaf=20, max_features=0.5, random_state=0, n_jobs=-1
    )
    print()
    for name, model in {"Ridge": ridge(), "Random forest": forest, "Boosting": new_model()}.items():
        print(f"{name:<20} {average_error(model, INPUTS, learn, choose):.1f}%")
