# Cleaning rules

The rules agreed in step 4.3, based on `docs/data_findings.md`. The raw file is never changed.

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

1. **Limits:** remove a row if demand or generation is outside 2,500 to 18,000 MW, or load shedding is outside 0 to 5,000 MW.
2. **Balance:** remove a row if demand differs from generation plus load shedding by more than 5%.
3. **Repeated hours:** keep the copy whose demand is closest to the average of the hours before and after. If there are no neighbours to compare, use the average of the copies.
4. **Neighbours:** remove a row if demand differs by more than 25% from the average of the hours before and after.

Wrong values are removed, not repaired, because repairing means guessing which number was wrong. The checks remove under 0.2% of the rows.

## 3. Missing hours

1. Fill gaps of up to 3 hours with a straight line between the neighbouring hours.
2. Leave longer gaps empty. There are 11, all in 2018 and 2019.
3. Fill demand, generation and load shedding the same way, and mark every filled hour.
4. Score the forecast on real hours only, because filling a gap uses the hour after it.

Average demand error when known hours were hidden and then filled:

| Gap length | Straight line | Same hour last week |
|---|---|---|
| 1 hour | 1.8% | 9.7% |
| 3 hours | 3.4% | 9.5% |
| 6 hours | 5.6% | 9.5% |
| 12 hours | 8.8% | 9.4% |

## Limitations

- Load shedding is harder to fill than demand. Across all hours of the day, the average error during a shortage is about 64 MW, against an average shortage of 486 MW.
- The limits suit this dataset and period only.
- A real sudden drop in demand, such as during a storm, could be removed by mistake.
- Average shortages are larger around midnight than in the evening. The planning window is a deliberate choice.
- The shortage history covers less than three years, and shortages were falling by 2025.
- Whole-grid blackouts are out of scope.
