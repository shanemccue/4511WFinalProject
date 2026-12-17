import time

from csp import backtracking_search
from teams import TEAMS, NUM_WEEKS, GAMES_PER_TEAM, TOTAL_GAMES
from local_search import evaluate_schedule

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

    # Evaluate the schedule's soft constraints
    penalties = evaluate_schedule(schedule)

    print("\n--- Schedule Quality ---")
    print(f"Bye-week penalty: {penalties['bye_penalty']}")
    print(f"Consecutive away penalty: {penalties['away_penalty']}")
    print(f"Travel distance: {penalties['travel_penalty']:.2f} miles")

    # Print the schedule one week at a time
    for week in range(1, NUM_WEEKS + 1):
        print(f"\n--- Week {week} ---")

        for matchup, value in schedule.items():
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