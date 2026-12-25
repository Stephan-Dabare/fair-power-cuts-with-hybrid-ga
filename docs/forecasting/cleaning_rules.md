# Cleaning rules

The rules agreed in step 4.3 and simplified in step 8.5, based on `docs/forecasting/data_findings.md`. The raw file is never changed.

## 1. Which data to use

| Decision | Rule | Reason |
|---|---|---|
| Demand forecast | 2018 onwards | Over seven years of patterns, without the large gap in 2017 |
| Shortages | From 19 July 2022 | Load shedding is barely recorded before this date |
| Blackout on 4 October 2022 | Leave the day out | Rotating power cuts cannot fix a grid collapse |
| Half-hour rows | Leave them out | They only exist at 17:30 and 18:30 |
| Planning window | 17:00 to 22:00 | Demand is highest in the evening |

## 2. Wrong and repeated values

Apply these in order:

1. **Limit:** remove a row if demand is below 2,500 MW.
2. **Balance:** remove a row if demand differs from generation plus load shedding by more than 5%.
3. **Repeated hours:** keep the first copy that is left.

Wrong values are removed, not repaired, because repairing means guessing which number was wrong. The checks remove under 0.2% of the rows.

The first version picked the closest copy of a repeated hour, and removed sudden jumps. That was dropped because it changed only 78 hours and did not improve the forecast. The cost: 12 hours from 2018 to 2021 now differ by more than 25%.

It also had an upper limit for demand, and limits for generation and load shedding. Those were dropped because they never removed a row that the two checks above miss.

## 3. Missing hours

1. Fill up to 3 missing hours in a row with a straight line between the neighbouring hours.
2. In a longer gap, fill only the first 3 hours and leave the rest empty. There are 11 such gaps in 2018 and 2019, plus the blackout day.
3. Fill demand, generation and load shedding the same way, and mark every filled hour.
4. Score the forecast on real hours only, because filling a gap uses the hour after it.

The clean data has 65,389 hours: 274 are filled and 90 are empty.

Average demand error when known hours were hidden and then filled:

| Gap length | Straight line | Same hour last week |
|---|---|---|
| 1 hour | 1.8% | 9.7% |
| 3 hours | 3.4% | 9.5% |
| 6 hours | 5.6% | 9.5% |
| 12 hours | 8.8% | 9.4% |

## Limitations

- Load shedding is harder to fill than demand. Across all hours of the day, the average error during a shortage is about 64 MW, against an average shortage of 494 MW.
- These checks suit this dataset and period only.
- A wrong value that passes both checks stays in the data.
- Average shortages are larger around midnight than in the evening. The planning window is a deliberate choice.
- The shortage history covers less than three years, and shortages were falling by 2025.
- Whole-grid blackouts are out of scope.
