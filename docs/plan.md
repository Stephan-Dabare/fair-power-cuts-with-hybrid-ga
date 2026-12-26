# Plan

Fair power-cut scheduling under uncertainty, using machine learning demand forecasts and a hybrid genetic algorithm.

## Fixed constraints

- 60 simulated electricity distribution areas
- 5 evenings
- Stochastic environment
- Three objectives, weighted 50/30/20: grid safety, protection of essential services, fair distribution of power cuts
- Hybrid Genetic Algorithm
- Machine learning forecasting
- Evaluation with Success Rate (SR) and Mean Best Fitness (MBF)

## Steps

### Phase 1: Setup

1. Project folder
2. Git and GitHub
3. uv

### Phase 2: Data and forecasting

4. Explore and clean the data
5. ML demand forecast, compared with a simple baseline

### Phase 3: The simulated problem

6. 60 areas: sizes and which ones are essential
7. Stochastic scenarios: uncertain demand and supply
8. Chromosome and constraints
9. Fitness function

### Phase 4: Optimisation

10. Greedy method for the GA to beat
11. Plain GA
12. Hybrid GAs: add hill climbing and tabu search, and check whether they help
13. Parameter tuning

### Phase 5: Evaluation and demonstration

14. SR and MBF: define success first, then do repeated runs
15. API and simple interface
16. Modular diagram, report and viva preparation

## How we work

- One small step at a time, explained before it starts.
- Nothing is built until Stephan approves that step.
- Stephan reviews each result before the next step.
