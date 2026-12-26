# Progress

Last updated: 2026-12-26

## Steps

| Step | Task | Status | What I did |
|---|---|---|---|
| **1** | **Project folder** | **Done** | |
| 1.1 | Name and location | Done | Chose the project name and the folder on the computer. |
| **2** | **Git and GitHub** | **Done** | |
| 2.1 | Repository | Done | Created the GitHub repository and cloned it. |
| 2.2 | Git ignore file | Done | Added a Python `.gitignore` to keep caches, environments and secrets out of Git. |
| 2.3 | First push | Done | Pushed the first commits to `main`. |
| 2.4 | Project docs | Done | Added `docs/plan.md` and `docs/progress.md`. |
| **3** | **uv** | **Done** | |
| 3.1 | Python setup | Done | Set up `pyproject.toml` and `.python-version` with Python 3.13. |
| **4** | **Explore and clean the data** | **Done** | |
| 4.1 | Add the raw data | Done | Added the raw Bangladesh power data with a source note, and installed pandas and openpyxl to read it. |
| 4.2 | Look inside the raw data | Done | Checked the raw data in five small steps and wrote up the results in `docs/forecasting/data_findings.md`. |
| 4.2.1 | Overview | Done | Checked the columns, size and period: 92,650 rows from April 2015 to June 2025. |
| 4.2.2 | Missing hours and duplicates | Done | Found 1,055 missing hours (1.2%) and 381 repeated timestamps. |
| 4.2.3 | Impossible values | Done | Found about 64 impossible demand readings. Most look like typing mistakes. |
| 4.2.4 | Balance check | Done | Checked that demand equals generation plus load shedding. Found that load shedding is barely recorded before 19 July 2022. |
| 4.2.5 | Evening shortages | Done | Measured how often shortages happen between 17:00 and 22:00, and how large they are. |
| 4.3 | Agree the cleaning rules | Done | Agreed the rules in three parts and wrote them in `docs/forecasting/cleaning_rules.md`. |
| 4.3.1 | Which data to use | Done | Chose the years for demand and for shortages, and kept the 17:00 to 22:00 planning window. |
| 4.3.2 | Wrong and repeated values | Done | Set two checks for wrong values and a rule for repeated hours. |
| 4.3.3 | Missing hours | Done | Compared two ways of filling gaps and chose a straight line for gaps of up to 3 hours. |
| 4.4 | Write the cleaning code | Done | Turned the agreed rules into code in `app/forecasting/cleaning.py`. |
| 4.4.1 | Load the data and choose the rows | Done | Kept the hourly rows from 2018, without the blackout day: 65,287 rows. |
| 4.4.2 | Wrong and repeated values | Done | Removed 98 wrong rows and 164 extra copies of repeated hours. |
| 4.4.3 | Fill short gaps and save | Done | Filled 274 missing hours, marked them, and saved the clean data. |
| 4.4.4 | Test the cleaning rules | Done | Wrote 6 tests with pytest, covering every cleaning rule. |
| **5** | **ML demand forecast** | **Done** | |
| 5.1 | What to predict and how to test | Done | Chose hourly demand from 17:00 to 22:00 for the next 5 evenings, and split the data by time. |
| 5.2 | Simple baselines | Done | Measured three simple methods that the model has to beat. |
| 5.3 | Model inputs | Done | Tested groups of inputs and kept the ones that helped: recent demand, calendar and Eid. |
| 5.4 | Train the model | Done | Compared three types of model and chose gradient boosting. |
| 5.5 | Final test | Done | Tested on a year the model had not learned from: 5.9% error against 8.0% for the best simple method. Saved the errors for the simulation. |
| **6** | **60 areas** | **Done** | |
| 6.1 | Area choices | Done | Chose the total share, sizes, essential areas and evening pattern. |
| 6.2 | Create the areas | Done | Wrote a script that creates the same 60 areas every time. |
| 6.3 | Test the areas | Done | Added 4 tests that check the areas follow my rules. |
| 6.4 | Write down the reasons | Done | Recorded the choices, a size check and the weaknesses. |
| **7** | **Stochastic scenarios** | **Done** | |
| 7.1 | Scenario method | Done | Chose how to build possible weeks from the forecast and similar past weeks. |
| 7.2 | Create the scenarios | Done | Wrote a script that makes many possible weeks of demand and shortages. |
| 7.3 | Test and check the scenarios | Done | Added 7 tests and checked on the final year: 71% inside the 80% range, a narrow pass. |
| 7.4 | Write down the decisions | Done | Recorded the choices, the result and the weaknesses. |
| **8** | **Chromosome and constraints** | **Done** | |
| 8.1 | Design the chromosome | Done | Chose ordered lists with dividers, one-hour cuts and at most one cut per area each evening. |
| 8.2 | Read and apply a plan | Done | Wrote a script that applies one plan to many possible weeks. |
| 8.3 | Test the plans | Done | Added 6 tests, including a comparison with a step-by-step operator. |
| 8.4 | Write down the decisions | Done | Recorded the design, the constraints and the weaknesses. |
| 8.5 | Review and simplify the code | Done | Removed cleaning rules, an input and rare-case checks that did not improve the results. |
| 8.6 | Tidy the folders | Done | Grouped scripts and docs into forecasting, simulation and optimisation. |
| **9** | **Fitness function** | **Done** | |
| 9.1 | Choose the score | Done | Combined the three objectives with my 50/30/20 weights, compared with a baseline timetable. |
| 9.2 | Score a plan | Done | Wrote a script that gives any plan one fitness value. |
| 9.3 | Test the score | Done | Added 4 tests that check better plans score higher. |
| 9.4 | Write down the decisions | Done | Recorded the formula, an example and the weaknesses. |
| **10** | **Greedy method** | **Done** | |
| 10.1 | Choose the baseline | Done | Tried three simple rules. Later I kept only the best one, the greedy method. |
| 10.2 | Write the greedy method | Done | Wrote a script that makes the plan the GA has to beat. |
| 10.3 | Test the greedy method | Done | Added tests that check the plan is legal and follows its rule. |
| 10.4 | Write down the decisions | Done | Recorded how it works, why I use it and its weaknesses. |
| **11** | **Plain GA** | **Done** | |
| 11.1 | Choose the GA design | Done | Picked the operators from the lectures and starting settings. |
| 11.2 | Write the plain GA | Done | Wrote a GA that improves the greedy plan. |
| 11.3 | Test the plain GA | Done | Added 6 tests, including the crossover example from the lecture. |
| 11.4 | Write down the decisions | Done | Recorded the design, the results and the weaknesses. |
| **12** | **Hybrid GA** | **Done** | |
| 12.1 | Choose the hybrid design | Done | Compared a few versions and picked the one that improves the best plan. |
| 12.2 | Write the hybrid GA | Done | Added a search to the GA that improves the best plan. |
| 12.3 | Test the hybrid GA | Done | Added 3 tests, including one that checks the comparison is fair. |
| 12.4 | Write down the decisions | Done | Recorded the design, the results and the weaknesses. |
| **13** | **Parameter tuning** | **Done** | |
| 13.1 | Choose the tuning method | Done | Picked a random search with the same effort for every method. |
| 13.2 | Write the tuning script | Done | Wrote a script that tries 15 settings for each method on 4 days. |
| 13.3 | Run it and set the values | Done | Ran 180 searches and used the best settings. |
| 13.4 | Write down the decisions | Done | Recorded the method, the chosen values and the weaknesses. |
| **14** | **SR and MBF** | **Done** | |
| 14.1 | Define success | Done | Used the lecture's rule: at least 10% better than the greedy method. |
| 14.2 | Write the final test | Done | Wrote the test and pushed it before running it. |
| 14.3 | Run the final test | Done | Ran 600 searches on 10 days of the final year. |
| 14.4 | Write down the results | Done | Recorded the SR, the MBF and the weaknesses. |
| 14.5 | Simplify the code | Done | Removed repeated code and checks that did nothing. The results stayed the same. |
| 14.6 | Rename the code folder | Done | Renamed `scripts` to `app`, ready for the API. |
| **15** | **API and simple interface** | **Done** | |
| 15.1 | Rename rota to timetable | Done | Used the lectures' word "timetable" in the code, tests and docs. |
| 15.2 | Start the API | Done | Added FastAPI and a first address that returns the 60 areas and the planning days. |
| 15.3 | Add the forecast | Done | Added an address that returns the demand forecast and the good, typical and bad shortages. |
| 15.4 | Run the GA from the API | Done | Added an address that runs all the methods for a day and weights, and returns the timetables, scores and fitness history. |
| 15.5 | Add the Power Share page | Done | Put my page design in `frontend` and served it with FastAPI, still with saved data. |
| 15.6 | Connect the page to the API | Done | Replaced the saved data with live answers from the API. Run GA now runs my real code. |
| 15.7 | API tests and docs | Done | Added three API tests, a short API guide and a README. |
| 15.8 | Use one baseline | Done | Kept only the greedy method as the baseline, and ran the tuning and the final test again. |
| 15.9 | Keep only SR and MBF | Done | Removed the extra tests, because the lecture notes only ask for SR and MBF. |
| 15.10 | Change the methods | Done | Replaced the old hybrid GA with two new ones: one with hill climbing and one with tabu search. |
| 15.11 | Tune and test the new methods | Done | Ran 120 tuning searches and 600 final searches. Hill climbing had the best SR (78%) and MBF (0.625). |
| 15.12 | Update the page and docs | Done | Showed the four methods and the new results. |
| 15.13 | Show the GA live | Done | Made the API send every generation, so the page draws a graph for each GA during a run. |
| 15.14 | Improve the GA tab | Done | Made the labels clearer, and added the method and week pickers. |
| 15.15 | Save the runs | Done | Saved every run in a SQLite database, so a refresh shows the newest run without running the GA again. |
| 15.16 | Add the History button | Done | Listed the past runs on the page, so any of them can be opened again. |
| 16 | Modular diagram, report and viva preparation | To do | |

## Decisions

| Date | Decision |
|---|---|
| 2026-12-23 | Repository name: `fair-power-cuts-with-hybrid-ga` |
| 2026-12-23 | Python 3.13, managed with uv |
| 2026-12-23 | Short commit messages with a type prefix, such as `feat:` or `chore:` |
