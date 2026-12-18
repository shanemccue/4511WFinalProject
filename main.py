import time

from csp import (backtracking_search, is_valid_solution)
from teams import TEAMS, NUM_WEEKS, GAMES_PER_TEAM, TOTAL_GAMES
from local_search import (evaluate_schedule, calculate_objective_score, hill_climbing, print_bye_distribution)

# File that runs CSP solver

def main():
    print("Starting Big Ten scheduler...")

    # Measure the time it takes to run the solver (for efficiency purposes)
    start_time = time.time()

    # Run the backtracking CSP solver
    schedule = backtracking_search()

    end_time = time.time()

    # Check whether a valid schedule was found
    if schedule is None:
        print("\nNo valid schedule was found.")
        return

    # If this point reached, valid schedule was found
    print("\nValid schedule found!!")
    print(f"Execution time: {end_time - start_time:.2f} seconds")

    # Evaluate the initial CSP schedule
    penalties = evaluate_schedule(schedule)

    # Save the original penalties as the baseline
    baseline_penalties = penalties.copy()

    # Run hill climbing for local search optimization
    print("\nStarting local search...")

    optimized_schedule = hill_climbing(schedule, baseline_penalties)

    print_bye_distribution(optimized_schedule)

    #Evaluate the optimized schedule
    optimized_penalties = evaluate_schedule(optimized_schedule)

    optimized_score = calculate_objective_score(optimized_penalties, baseline_penalties)


    print("\n--- Schedule Quality ---")
    print(f"Bye-week penalty: {optimized_penalties['bye_penalty']}")
    print(f"Consecutive away penalty: {optimized_penalties['away_penalty']}")
    print(f"Travel distance: {optimized_penalties['travel_penalty']:.2f} miles")
    print(f"Objective score: {optimized_score:.4f}")

    # Print the schedule one week at a time
    for week in range(1, NUM_WEEKS + 1):
        print(f"\n--- Week {week} ---")

        for matchup, value in optimized_schedule.items():
            if value is None:
                continue

            game_week, home, away = value

            if game_week == week:
                # Print out games that are actually scheduled for the current week
                print(f"{away} @ {home}")

    # Print out a summary of the schedule
    print("\n--- Schedule Summary ---")
    print(f"Teams: {len(TEAMS)}")
    print(f"Games per team: {GAMES_PER_TEAM}")
    print(f"Total conference games: {TOTAL_GAMES}")


if __name__ == "__main__":
    main()