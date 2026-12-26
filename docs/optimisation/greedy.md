# Greedy method

The decisions from step 10. The code is in `app/optimisation/greedy.py`.

The GA is only useful if it beats a plan that an operator could make without it. The greedy method is that plan. It has three jobs:

- **Benchmark:** a GA run is a success if its cost is at least 10% lower.
- **Baseline:** the fitness function divides every objective by its result.
- **Starting point:** every GA starts with this plan and fills the rest of the population with random plans.

## How it works

For each evening, it takes the areas one by one and gives each area to the hour that needs it most. It never goes back to change a choice.

- Areas cut least so far go first, and essential areas go last.
- It prepares for a shortage that only 1 week in 20 exceeds.
- It uses the same 300 possible weeks as the GA, so the comparison is fair.

## Weaknesses

- It only looks at the best choice right now, so it can miss a better plan overall.
- It is our own design. A real operator might do better, so the claim is only "better than our greedy method".
- Preparing for the very worst week worked better on mild days, but slightly worse on the hardest days. The hard days matter most, so 1 in 20 was kept. That trial is not in the repository.
