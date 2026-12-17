from teams import TEAMS, NUM_WEEKS, get_distance
# File for the optimization part of the project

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