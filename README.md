# Big Ten Football Scheduling Optimization

## Overview
This project uses a Constraint Satisfaction Problem (CSP) and local search to generate and optimize a Big Ten Conference football schedule. The scheduler generates a valid schedule while satisfying hard constraints, then applies local search to improve the schedule based on soft constraints such as bye-week distribution, consecutive away games, and total travel distance.

## Requirements
- Python 3.x
- Required Python libraries (see imports in source files; install any missing dependencies using `pip`).

## Running the Program
1. Navigate to the project directory.
2. Run the following command:

```bash
python3 main.py
```

The program will:
1. Generate an initial valid Big Ten football schedule using constraint satisfaction.
2. Display the schedule generation execution time.
3. Run local search to explore valid neighboring schedules.
4. Evaluate potential improvements using the objective function.
5. Display optimization progress, bye-week distribution, and the resulting objective scores.

## Project Structure

- `main.py` – Entry point for running the scheduling program.
- `csp.py` – Implements the constraint satisfaction problem used to generate a valid schedule.
- `teams.py` – Contains team information and scheduling data.
- `local_search.py` – Implements local search and schedule optimization.

## Notes
- Schedule generation and optimization may take some time to complete. (~107 seconds)
- Results may vary between executions depending on the initial schedule and local search process.
- The local search algorithm attempts to improve the initial schedule while maintaining hard scheduling constraints.
