"""Create the 60 simulated areas that can have a power cut."""

import numpy as np
import pandas as pd

AREAS = 60
ESSENTIAL_AREAS = 9
TOTAL_SHARE = 0.70  # the other 30% of national demand is never cut
SIZE_SPREAD = 0.4   # gives sizes from about 0.4% to 2.5% of national demand


def make_areas(essential_areas=ESSENTIAL_AREAS, seed=0):
    """Give each area a share of national demand and an essential or ordinary label."""
    random = np.random.default_rng(seed)
    size = random.lognormal(sigma=SIZE_SPREAD, size=AREAS)
    essential = random.choice(AREAS, size=essential_areas, replace=False)

    areas = pd.DataFrame({"share": TOTAL_SHARE * size / size.sum(), "essential": False},
                         index=pd.RangeIndex(1, AREAS + 1, name="area"))
    areas.loc[essential + 1, "essential"] = True
    return areas


if __name__ == "__main__":
    areas = make_areas()
    percent = 100 * areas["share"]
    print(areas.assign(share=percent.round(2)).head(8))
    print(f"\n{len(areas)} areas hold {percent.sum():.0f}% of national demand")
    print(f"Smallest {percent.min():.2f}%, average {percent.mean():.2f}%, largest {percent.max():.2f}%")
    print(f"Essential: {areas['essential'].sum()} areas, "
          f"{percent[areas['essential']].sum():.1f}% of national demand")
