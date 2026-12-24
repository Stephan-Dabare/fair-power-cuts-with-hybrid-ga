# Chromosome and constraints

The decisions from step 8. The code is in `scripts/optimisation/plans.py`.

## The chromosome

A plan has 5 lists, one per evening. Each list holds the 60 areas and 5 dividers in some order. The dividers split it into 6 groups, one for each hour from 17:00 to 22:00.

A small example with 6 areas and 3 hours: `4 2 | 6 1 5 | 3`

- 17:00: cut area 4 first, then area 2 if needed.
- 18:00: cut 6, then 1, then 5.
- 19:00: cut only area 3.

There are about 10^444 possible plans, so checking them all is impossible.

## Constraints

| Rule | How it is guaranteed |
|---|---|
| Each area is cut at most once per evening | Each area appears exactly once in the list |
| A cut lasts one hour | Every group is one hour long |
| An area is only cut in its own hour | The operator only uses that hour's group |
| Cuts stop when the shortage is covered | The operator works down the list in order |

Every chromosome is a legal plan, so no repair or penalty is needed. Protecting essential areas and sharing cuts fairly belong to the fitness function.

## Why ordered lists and not a fixed timetable

A fixed timetable cuts the same areas in every week. Ordered lists adapt to the real shortage. In a trial on 1,000 possible weeks from 2 May 2024, with an average shortage of 21,156 MWh:

| | Shortage not covered | Power cut that was not needed |
|---|---|---|
| Fixed timetable, sized for the average week | 6,057 MWh | 8,878 MWh |
| Ordered lists, 10 areas in each hour | 713 MWh | 2,162 MWh |

That trial is not in the repository. Fully random lists leave about 5,900 MWh uncovered, so the number of areas in each hour matters a lot.

## Why one hour

When Bangladesh started area-wise cuts in July 2022, the plan was one hour per area per day (The Daily Star, https://www.thedailystar.net/node/3074516).

## Weaknesses

- On about 1% of simulated evenings, the shortage is too big even if all 60 areas are cut for an hour.
- Only whole areas can be cut, so some extra power is always lost.
- People know their possible hour in advance, but not whether they will be cut.
