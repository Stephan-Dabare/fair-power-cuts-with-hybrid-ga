# Data findings

What the raw data looks like before cleaning (step 4.2). The file is `data/raw/PGCB_date_power_demand.xlsx`. It was only read, not changed.

## 1. Overview

- 92,650 rows and 15 columns, from 19 April 2015 to 17 June 2025.
- The main columns are `demand_mw`, `generation_mw` and `load_shedding`. None of them has blanks.
- The rows are not in time order.
- The data has national totals only, so the 60 areas must be simulated.

## 2. Missing hours and duplicates

- 1,055 of 89,101 expected hours are missing (1.2%). Nearly half are in one gap of 517 hours that starts on 18 January 2017.
- Only 81 hours are missing since 2020.
- 381 timestamps appear more than once. In 237 of them the values disagree.
- 4,181 rows are half-hour readings at 17:30 or 18:30.

## 3. Impossible values

These counts use temporary limits, which are not the final cleaning rules.

| Problem | Rows |
|---|---|
| Demand above 18,000 MW | 9 |
| Demand below 2,500 MW | 55 |
| Generation above 18,000 MW | 1 |
| Load shedding above 5,000 MW | 17 |

- Most look like a missing or extra digit.
- Seven of the high load shedding rows are real. They come from the national blackout on 4 October 2022.
- Demand stays near 2,000 MW for seven hours on 1 April 2016. The cause is not confirmed.

## 4. Demand against generation plus load shedding

- 99.4% of rows balance within 1%. 71 rows are off by more than 15%.
- 21 of those 71 rows pass the limits in section 3, so both checks are needed.
- Load shedding is barely recorded before 19 July 2022, the day scheduled power cuts began:

| Period | Rows | Rows with load shedding |
|---|---|---|
| Before July 2022 | 65,592 | 113 (0.2%) |
| From July 2022 | 27,058 | 14,695 (54%) |

- A zero before that date may mean "not recorded" rather than "no power cuts".
- From July 2022, 55% of demand figures during power cuts are multiples of 50, against 2% at other times. Demand during a shortage is therefore probably an estimate.

## 5. Evening shortages (17:00 to 22:00)

Based on 1,063 evenings from 19 July 2022 to 17 June 2025, without the rows that fail the temporary checks and without the day of the blackout.

| Biggest shortage that evening | Share of evenings |
|---|---|
| Any shortage | 70% |
| Over 500 MW | 27% |
| Over 1,000 MW | 13% |

- During a shortage, the median is 225 MW, about 2% of demand. The largest is 2,884 MW, on 6 June 2023.
- Shortages come in runs. After an evening above 500 MW, the next one is also above 500 MW 74% of the time. Otherwise it is 9%.
- July is the worst month (59% of evenings above 500 MW). December has none.
- 2% of evenings in 2025 went above 500 MW, against 27% in 2023 and in 2024.
- Demand peaks in the evening, but the average shortage is largest around midnight: 409 MW at 00:00 against 210 MW at 21:00. Planning for the evening is a choice that needs a reason.

## Questions for the cleaning rules (step 4.3)

1. Which value to keep when two rows disagree
2. Whether to fill short gaps, and how
3. Whether to remove or repair wrong values
4. How far out of balance a row can be before it is rejected
5. Whether to keep the 2022 blackout
6. Which years to use for demand, and which for shortages
7. Whether to keep the half-hour rows
