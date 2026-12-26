# Simple rules

The decisions from step 10. The code is in `app/optimisation/rules.py`.

The GA is only useful if it beats plans that an operator could make without it. These three rules are the comparison.

| Rule | How it works |
|---|---|
| Simple timetable | 10 areas an hour in number order. Each evening starts 12 areas later |
| Protected timetable | The simple timetable, but essential areas move to the end of their hour |
| Smart timetable | Each area goes to the hour that is furthest from being covered. Areas cut least so far go first, essential areas last |

The smart timetable uses the same possible weeks as the GA, so the comparison is fair.

## Example: 1,000 possible weeks from 2 May 2024

| | Simple timetable | Protected timetable | Smart timetable |
|---|---|---|---|
| Not covered | 847 MWh | 847 MWh | 576 MWh |
| Essential hours | 20.9 | 7.2 | 6.1 |
| Unfairness | 0.77 | 0.81 | 0.66 |
| **Fitness** | **0.50** | **0.55** | **0.62** |

The smart timetable also scored 0.62 to 0.63 on three new sets of 1,000 weeks that it was not built from.

## More planning days

On 38 planning days from June 2023 to June 2024, the protected timetable scored 0.57 on average and the smart timetable 0.69. The smart timetable was better on every day. These trials are not in the repository.

## How bad a week the smart timetable prepares for

It prepares for a shortage that only 1 week in 20 exceeds. Preparing for the very worst week scored higher on average (0.72 against 0.69), mostly on mild days. On the hardest third of the days, 1 in 20 was slightly better (0.66 against 0.65). It was kept because hard days matter most.

## Weaknesses

- The smart timetable is our own design. A real operator might do better, so the claim is only "better than our simple rules".
- On mild days a stronger version of the smart timetable exists, so a GA win there means less.
