# Simulated areas

The decisions from step 6. The code is in `scripts/simulation/areas.py`.

The dataset only has national totals, so the 60 areas are simulated. National demand and shortages are real. The split between areas is an assumption.

## Decisions

| Choice | Value | Reason |
|---|---|---|
| Share of national demand | 70% in total | The other 30% is never cut, such as large industry and protected lines |
| Size of each area | 0.42% to 2.32%, average 1.17% | Many medium areas and a few large ones |
| Essential areas | 9 of 60, picked at random | Areas where a major hospital or water works has no protected power line of its own |
| Evening demand pattern | Same as the national pattern | There is no data to support a different pattern for each area |
| Random seed | 0 | Every run gives the same areas |

Essential areas can still be cut, but it costs more in the 30% objective.

## Are the sizes sensible?

An average area uses about 147 MW on an average evening in the last year of data (18 June 2024 to 17 June 2025). Shortages are from 19 July 2022 onwards, 17:00 to 22:00.

| Evening | Shortage in the worst hour | Average areas off at once |
|---|---|---|
| Typical evening with a shortage | 330 MW | 2 |
| Worst 1 in 10 evenings | 1,130 MW or more | 8 or more |
| Worst evening | 2,880 MW | 20 |

## Weaknesses

- The 70%, the sizes and the 9 essential areas are assumptions, not measurements.
- Real areas have different evening patterns, such as homes and shops.
- Step 14 will repeat the test with different areas, and with 6 and 12 essential areas.
