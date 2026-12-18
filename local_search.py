from teams import (TEAMS, NUM_WEEKS, PROTECTED_RIVALRIES, get_distance)
from csp import is_valid_solution
import random
# File for the optimization part of the project


def print_bye_distribution(schedule):
    print("\n--- Bye Week Distribution ---")

    for week in range(1, NUM_WEEKS + 1):
        playing_teams = set()

        for value in schedule.values():
            if value is not None:
                game_week, home, away = value

                if game_week == week:
                    playing_teams.add(home)
                    playing_teams.add(away)

        bye_teams = set(TEAMS) - playing_teams

        print(
            f"Week {week}: {len(bye_teams)} byes - "
            f"{sorted(bye_teams)}"
        )

def generate_neighbor(schedule, max_attempts=1000):
    scheduled_games = [matchup for matchup, value in schedule.items() if value is not None]

    for _ in range(max_attempts):
        neighbor = schedule.copy()

        # Select two different games
        game1, game2 = random.sample(scheduled_games, 2)

        week1, home1, away1 = neighbor[game1]
        week2, home2, away2 = neighbor[game2]

        # Don't swap games from the same week
        if week1 == week2:
            continue

        # Swap their weeks
        neighbor[game1] = (week2, home1, away1)
        neighbor[game2] = (week1, home2, away2)

        if is_valid_solution(neighbor):
            return neighbor

    return None


def generate_bye_neighbor(schedule, max_attempts=1000):
    # Identify the weeks each team currently plays
    played_weeks = {team: set() for team in TEAMS}

    for value in schedule.values():
        if value is None:
            continue

        week, home, away = value

        played_weeks[home].add(week)
        played_weeks[away].add(week)

    # Find games that could be moved into a shared bye week
    possible_moves = []

    for matchup, value in schedule.items():
        if value is None:
            continue

        week, home, away = value

        for target_week in range(1, NUM_WEEKS + 1):

            # Skip the game's current week
            if target_week == week:
                continue

            # Both teams must have a bye in the target week
            # Ex: if two teams play and have week 10 off (nonoptimal bye), just move that game to week 10
            # Can improve the bye week penalty score by having more teams play in week 10
            if (target_week not in played_weeks[home] and target_week not in played_weeks[away]):
                possible_moves.append((matchup, week, target_week, home, away))

    # Try randomly selected moves
    random.shuffle(possible_moves)

    for matchup, week, target_week, home, away in possible_moves[:max_attempts]:

        neighbor = schedule.copy()

        # Move the game to the new week
        neighbor[matchup] = (target_week, home, away)

        if is_valid_solution(neighbor):
            return neighbor

    return None

# Generate neighbors where the actual matchup is different to improve total distance
# Home and away designations will be preserved through swap
# Ex: Team A (home) vs Team B (away) and Team C (home) Vs Team D (away)
# Will become Team A (home) Vs Team D (away) and Team C (home) Vs Team B (away)
def generate_matchup_neighbor(schedule, max_attempts=1000):
    # Get all currently scheduled games
    scheduled_games = [
        matchup for matchup, value in schedule.items()
        if value is not None
    ]

    # Create a set of protected rivalries for quick lookup
    protected = set(PROTECTED_RIVALRIES)

    for _ in range(max_attempts):
        # Select two different scheduled games
        game1, game2 = random.sample(scheduled_games, 2)

        week1, home1, away1 = schedule[game1]
        week2, home2, away2 = schedule[game2]

        # Do not remove protected rivalries
        if game1 in protected or game2 in protected:
            continue

        # All four teams must be different
        teams_involved = {home1, away1, home2, away2}

        if len(teams_involved) != 4:
            continue

        # Create the two new matchups
        new_game1 = (home1, away2)
        new_game2 = (home2, away1)

        # Matchup keys must follow the same ordering as TEAMS
        new_game1 = tuple(
            sorted(new_game1, key=TEAMS.index)
        )

        new_game2 = tuple(
            sorted(new_game2, key=TEAMS.index)
        )

        # Get currently scheduled matchups
        active_matchups = set(scheduled_games)

        # Do not create duplicate matchups
        if new_game1 in active_matchups:
            continue

        if new_game2 in active_matchups:
            continue

        # Create a copy of the schedule
        neighbor = schedule.copy()

        # Remove the original matchups
        neighbor[game1] = None
        neighbor[game2] = None

        # Add the new matchups
        neighbor[new_game1] = (week1, home1, away2)
        neighbor[new_game2] = (week2, home2, away1)

        # Validate all hard constraints
        if is_valid_solution(neighbor):
            return neighbor

    return None


def calculate_bye_penalty(schedule):
    # Calculate penalty for teams having bye weeks too early or late in the season
    # Aiming to have most byes close to the middle of the season

    total_penalty = 0

    # Examine each team
    for team in TEAMS:
        # Identify the weeks in which the team plays
        played_weeks = set()

        for matchup, value in schedule.items():
            if value is None:
                continue

            week, home, away = value

            if team == home or team == away:
                played_weeks.add(week)

        # Find the team's bye week
        bye_weeks = set(range(1, NUM_WEEKS + 1)) - played_weeks

        # A valid schedule should have exactly one bye week
        if len(bye_weeks) != 1:
            raise ValueError(f"{team} does not have exactly one bye week")

        bye_week = bye_weeks.pop()

        # Calculate penalty based on distance from the middle of the season
        # The closer the bye week is to week 5 or 6, the better
        penalty = max(0, int(abs(bye_week - 5.5) - 0.5))

        # Increment the penalty from each team to total penalty
        # Will allow the ability to give the entire schedule a score
        total_penalty += penalty

    return total_penalty

def calculate_away_penalty(schedule):
    # Calculate penalty for consecutive away games

    total_penalty = 0

    # Track the weeks each team plays away
    away_weeks = {team: [] for team in TEAMS}

    # Examine every scheduled game
    for matchup, value in schedule.items():
        if value is None:
            continue

        week, home, away = value

        # Record the away game for the visiting team
        away_weeks[away].append(week)

    # Examine each team's away-game schedule
    for team in TEAMS:
        weeks = sorted(away_weeks[team])

        consecutive_away = 0

        for i in range(len(weeks)):
            if i > 0 and weeks[i] == weeks[i - 1] + 1:
                consecutive_away += 1
            else:
                # Evaluate the previous consecutive-away streak
                total_penalty += max(0, consecutive_away - 2)

                # Start a new streak
                # Bye weeks break a consecutive away game streak
                consecutive_away = 1

        # Account for the final streak
        total_penalty += max(0, consecutive_away - 2)
        # Will only start penalizing once it reaches 3 consecuitve away games
        # Penalty will increase a point for each added away game in a row past 2
        # 2 consecutive away games won't receive penalty as this is normal

    return total_penalty

def calculate_travel_penalty(schedule):
    # Calculate the total distance traveled by visiting teams

    total_distance = 0

    for matchup, value in schedule.items():
        if value is None:
            continue

        week, home, away = value

        # Calculate distance between the visiting team's stadium
        # and the home team's stadium
        # Just use existing get_distance function from teams.py
        distance = get_distance(away, home)

        total_distance += distance

    return total_distance

def evaluate_schedule(schedule):
    # Calculate individual soft constraint penalties

    bye_penalty = calculate_bye_penalty(schedule)
    away_penalty = calculate_away_penalty(schedule)
    travel_penalty = calculate_travel_penalty(schedule)

    # Return all penalties in dictionary
    return {
        "bye_penalty": bye_penalty,
        "away_penalty": away_penalty,
        "travel_penalty": travel_penalty
    }

def calculate_objective_score(penalties, baseline_penalties, weights=None):
    # Assign equal weights if none are provided
    if weights is None:
        # Default to equal importance between all 3
        # Weights parameter will allow for control in how important each category is
        weights = {
            "bye_penalty": 1 / 3,
            "away_penalty": 1 / 3,
            "travel_penalty": 1 / 3
        }

    # Normalize each penalty against the initial schedule
    # Otherwise, travel distance would completely dominate the other penalty scores
    normalized_bye = (
        penalties["bye_penalty"] /
        max(1, baseline_penalties["bye_penalty"])
    )

    normalized_away = (
        penalties["away_penalty"] /
        max(1, baseline_penalties["away_penalty"])
    )

    normalized_travel = (
        penalties["travel_penalty"] /
        max(1, baseline_penalties["travel_penalty"])
    )

    # Calculate the weighted objective score
    score = (
        weights["bye_penalty"] * normalized_bye +
        weights["away_penalty"] * normalized_away +
        weights["travel_penalty"] * normalized_travel
    )
    # Lower scores will equate to a more desirable schedule
    # Goal will be to minimize schedule penalty
    return score


def hill_climbing(initial_schedule, baseline_penalties, max_iterations=100, neighbors_per_iteration=50):
    # Start with the initial schedule
    current_schedule = initial_schedule.copy()

    current_penalties = evaluate_schedule(current_schedule)

    current_score = calculate_objective_score(current_penalties, baseline_penalties)

    # Track the best schedule found
    best_schedule = current_schedule.copy()
    best_score = current_score

    for iteration in range(max_iterations):
        best_neighbor = None
        best_neighbor_score = best_score

        valid_neighbors = 0
        improved_neighbors = 0

        for i in range(neighbors_per_iteration):

            # Generate week-swap neighbors
            if i < neighbors_per_iteration // 3:
                neighbor = generate_neighbor(current_schedule)

            # Generate bye-week neighbors
            elif i < 2 * (neighbors_per_iteration // 3):
                neighbor = generate_bye_neighbor(current_schedule)

            # Generate matchup neighbors
            else:
                neighbor = generate_matchup_neighbor(current_schedule)

            if neighbor is not None:
                valid_neighbors += 1

                neighbor_penalties = evaluate_schedule(neighbor)

                neighbor_score = calculate_objective_score(neighbor_penalties, baseline_penalties)

                if neighbor_score < best_neighbor_score:
                    best_neighbor = neighbor
                    best_neighbor_score = neighbor_score
                    improved_neighbors += 1

        print(f"Valid neighbors: {valid_neighbors}")
        print(f"Improved neighbors: {improved_neighbors}")

        # Stop if no improvement was found
        if best_neighbor is None:
            print(f"No improvement found after {iteration} iterations.")
            break

        # Move to the improved schedule
        current_schedule = best_neighbor
        best_score = best_neighbor_score

        best_schedule = current_schedule.copy()

        print(f"Iteration {iteration + 1}: " f"Objective score = {best_score:.4f}")

    return best_schedule