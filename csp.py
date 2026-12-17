from teams import (
    TEAMS,
    PROTECTED_RIVALRIES,
    POSSIBLE_MATCHUPS,
    NUM_TEAMS,
    GAMES_PER_TEAM,
    NUM_WEEKS,
    TOTAL_GAMES
)

### CSP Initialization ###
def create_variables():
    # Create the CSP variables 
    # Each variable represents a possible matchup between two Big Ten teams.
    # just return a copy of the possible matchups list from teams
    return POSSIBLE_MATCHUPS.copy()

### Domain Generation ###
def create_domains():
    # Create the domain for every possible matchup.
    # Each matchup can either:
        # Be unscheduled (None)
        # Be assigned a week with a home and away team
    
    # Use dictionary to store domains
    domains = {}
    # Make sure protected rivalries get scheduled right away so they will never be assigned None
    protected_matchups = {
        frozenset(rivalry) for rivalry in PROTECTED_RIVALRIES
    }

    for team1, team2 in POSSIBLE_MATCHUPS:
        # Protected rivalries must be scheduled
        if frozenset((team1, team2)) in protected_matchups:
            # None is not an option. Will ensure this matchup is scheduled
            domain = []
        else:
            domain = [None]

        for week in range(1, NUM_WEEKS + 1):
            # team1 hosts team2
            domain.append((week, team1, team2))

            # team2 hosts team1
            domain.append((week, team2, team1))

        # Generates all possible domains for every possible matchup
        domains[(team1, team2)] = domain

    return domains

### Constraint Checking ###
def is_consistent(assignment):
    # Check whether a partial assignment violates any hard scheduling constraints

    # Track the number of games for each team
    games_played = {team: 0 for team in TEAMS} # Creates a dictionary where every team (key) is given the value of 0

    # Track home and away games (Same syntax as above)
    home_games = {team: 0 for team in TEAMS}
    away_games = {team: 0 for team in TEAMS}

    # Track which teams are already playing each week
    weekly_teams = set() # Create an empty set

    for matchup, value in assignment.items():
        # None means this matchup is not scheduled
        if value is None:
            continue

        # Value assignment follows the structure: (week, home, away)
        # Ex: (10, "OSU", "MICH") means Ohio State is hosting Michigan in week 10 of the conference schedule
        week, home, away = value 

        # Verify the assigned teams match the variable
        if {home, away} != set(matchup):
            return False

        # Verify if the week is valid 
        # Valid weeks are (1-10)
        if week <= 0 or week > NUM_WEEKS:
            return False

        # Check whether either team already has a game scheduled during this week
        if (home, week) in weekly_teams:
            return False

        # Check other direction
        if (away, week) in weekly_teams:
            return False

        # Add these teams to set for the week
        weekly_teams.add((home, week))
        weekly_teams.add((away, week))

        # Update game counts
        games_played[home] += 1
        games_played[away] += 1

        home_games[home] += 1
        away_games[away] += 1

        # No team can exceed 9 total games
        if games_played[home] > GAMES_PER_TEAM:
            return False

        if games_played[away] > GAMES_PER_TEAM:
            return False

        # With 9 games, each team must play 4 or 5 home games
        # and 4 or 5 away games (should never exceed 5 for either)
        if home_games[home] > 5 or away_games[home] > 5:
            return False
        if home_games[away] > 5 or away_games[away] > 5:
            return False

    # If this point is reached without triggering False, the partial assignment
    # does not violate any hard constraints, return True
    return True


### Solution Validation ###
def is_valid_solution(assignment):
    # Check whether a complete assignment satisfies all hard scheduling constraints

    # Make sure every possible matchup has an assignment
    if set(assignment.keys()) != set(POSSIBLE_MATCHUPS):
        return False

    # Check all constraints that apply to partial schedules
    if not is_consistent(assignment):
        return False

    # Count games and home/away games for each team
    games_played = {team: 0 for team in TEAMS}
    home_games = {team: 0 for team in TEAMS}
    away_games = {team: 0 for team in TEAMS}

    scheduled_matchups = set()

    # Process every assigned matchup first
    for matchup, value in assignment.items():
        if value is None:
            continue

        week, home, away = value

        games_played[home] += 1
        games_played[away] += 1

        home_games[home] += 1
        away_games[away] += 1

        scheduled_matchups.add(frozenset(matchup))

    # Check each team's total games and home/away balance
    for team in TEAMS:
        if games_played[team] != GAMES_PER_TEAM:
            return False

        if home_games[team] not in (4, 5):
            return False

        if away_games[team] not in (4, 5):
            return False

    # Every protected rivalry must be scheduled
    for rivalry in PROTECTED_RIVALRIES:
        if frozenset(rivalry) not in scheduled_matchups:
            return False

    # Verify the total number of scheduled games
    if sum(games_played.values()) // 2 != TOTAL_GAMES:
        return False

    return True


### MRV to optimize Backtracking Search ###
def select_unassigned_variables(assignment, variables, domains):
    # Get all the variables that haven't been assigned yet
    unassigned = [variable for variable in variables if variable not in assignment]

    # Select the variable with the smallest remaining domain
    return min(unassigned, key=lambda variable: len(domains[variable]))


def order_domain_values(variable, domains):
    ### Order domain values so that actual game assignments are attempted before None ###
    # This will sort domains by putting all None values at the end of the list so that they are not selected first
    # Python sorts False before True, so game assignments will evaluate to False and be placed earlier in the list
    return sorted(domains[variable], key=lambda value: value is None)


# Helper function that initializes game counts for every team
# Doing this rather than recalculating # of games played by each team every time is_feasbile() is called 
# should improve efficiency of CSP solver
def initialize_stats():
    stats = {
        "games_played": {team: 0 for team in TEAMS},
        "home_games": {team: 0 for team in TEAMS},
        "away_games": {team: 0 for team in TEAMS}
    }

    return stats

# Helper function for games played bookkeeping
def add_game_to_stats(stats, value):
    # Don't update statistics if the game is unscheduled
    if value is None:
        return

    week, home, away = value

    # Update total games played
    stats["games_played"][home] += 1
    stats["games_played"][away] += 1

    # Update home and away games
    stats["home_games"][home] += 1
    stats["away_games"][away] += 1


# Helper function for games played bookkeeping
# Does the exact opposite of add_game_to_stats
def remove_game_from_stats(stats, value):
    # Do not update statistics if the game is unscheduled. 
    if value is None:
        return

    week, home, away = value

    # Reverse total games played
    stats["games_played"][home] -= 1
    stats["games_played"][away] -= 1

    # Reverse home and away games
    stats["home_games"][home] -= 1
    stats["away_games"][away] -= 1


### Feasibility Pruning ###
def is_feasible(assignment, variables, domains, stats):
    # Check whether every team can still reach its required number of total, home, and away games.
    # If a team has played 5 games and only 3 unassigned matchups involving that team remain, then
    # there's no way to finish that schedule. Need to detect these situations and backtrack
    # Should reduce the time backtrack search would waste continuing to search branches that aren't feasible

    games_played = stats["games_played"] # directly reference statistics
    home_games = stats["home_games"]
    away_games = stats["away_games"]

    # Track remaining possible games for each team
    remaining_games = {team: 0 for team in TEAMS}
    remaining_home = {team: 0 for team in TEAMS}
    remaining_away = {team: 0 for team in TEAMS}

    

    # Examine remaining unassigned matchups
    for matchup in variables:
        # Skip matchups that already have an assignment
        if matchup in assignment:
            continue

        team1, team2 = matchup

        # Get the possible scheduled values in this domain
        possible_values = [value for value in domains[matchup] if value is not None]

        # Check whether this matchup can still be scheduled
        if possible_values:
            remaining_games[team1] += 1
            remaining_games[team2] += 1

        # Check whether either team can still host this matchup
        if any(value[1] == team1 for value in possible_values):
            remaining_home[team1] += 1

        if any(value[1] == team2 for value in possible_values):
            remaining_home[team2] += 1

        # Check whether either team can still play away
        if any(value[2] == team1 for value in possible_values):
            remaining_away[team1] += 1

        if any(value[2] == team2 for value in possible_values):
            remaining_away[team2] += 1

    # Check whether each team can still reach its requirements
    for team in TEAMS:
        # Check total games
        if games_played[team] + remaining_games[team] < GAMES_PER_TEAM:
            # Team can't possibly reach its scheduling requirements, return False
            return False

        # Check home games
        if home_games[team] + remaining_home[team] < 4:
            # Team must have at least 4 home games for valid schedule
            return False

        # Check away games (same logic as home games)
        if away_games[team] + remaining_away[team] < 4:
            return False

    # If this point is reached, valid schedule is still feasible so return True
    return True

### Forward Checking ###
def forward_check(assignment, variable, variables, domains):
    # Make a copy of the domains so changes don't affect other search branches
    updated_domains = domains.copy()

    # Get the value assigned to the most recently assigned variable
    value = assignment[variable]

    # If the matchup was assigned none, no other domain values are directly affected
    if value is None:
        return updated_domains

    # Identify the two teams involved in the newly assigned game
    week, home, away = value

    # Examine only unassigned matchups involving either team
    for other_variable in variables:
        # Skip variables that have already been assigned
        if other_variable in assignment:
            continue

        # Skip matchups that don't involve either affected team (Minnesota Vs Iowa cant impact USC vs Oregon and so on..)
        if home not in other_variable and away not in other_variable:
            continue

        # Keep track of values that remain consistent
        valid_values = []

        for other_value in domains[other_variable]:
            # None does not create a scheduling conflict
            if other_value is None:
                valid_values.append(None)
                continue

            other_week, other_home, other_away = other_value

            # Check whether either team is already playing that week 
            if other_week == week:
                if home in (other_home, other_away):
                    continue

                if away in (other_home, other_away):
                    continue

            # This assignment does not conflict with the newly scheduled game
            valid_values.append(other_value)

        # Update the domain to contain only valid values
        updated_domains[other_variable] = valid_values

        # If a domain becomes empty, this branch cannot produce a solution. Just return None
        if not valid_values:
            return None
    # Return the updated domains if forward checking succeeds
    return updated_domains


### Backtrack Seach Function ###
def backtrack(assignment, variables, domains, stats):
    # Recursively search for a complete, valid schedule using backtracking

    # Check whether every variable has been assigned
    if len(assignment) == len(variables):
        if is_valid_solution(assignment):
            # If every variable has been assigned and the solution is valid, return the assignment
            return assignment
        # Return None if solution isn't found
        return None

    # Select the next variable using MRV (Helper function above)
    variable = select_unassigned_variables(assignment, variables, domains)

    # Try each possible value for the selected variable
    for value in order_domain_values(variable, domains):
        # Temporarily assign the value
        assignment[variable] = value

        #Update statistics for the new assignment
        add_game_to_stats(stats, value)

        # Check whether the assignment is consistent and feasible
        if is_consistent(assignment) and is_feasible(assignment, variables, domains, stats):
            # Perform forward checking to update the remaining domains
            updated_domains = forward_check(assignment, variable, variables, domains)

            # Only continue if forward checking succeeds
            if updated_domains is not None:
                # Recursively attempt to complete the assignment
                # Pass in the domains that have already been pruned by forward checking
                result = backtrack(assignment, variables, updated_domains, stats)

                # Return the solution if one was found
                if result is not None:
                    return result

        # Reverse the statistics update when backtracking
        remove_game_from_stats(stats, value)

        # Temporary assignment isn't consistent, so remove it and try another possibility
        del assignment[variable]

    # If the for loop exits without returning a solution, no valid assignment was found for this branch
    return None

### Backtracking Search function that will be called from main.py ###
def backtracking_search():
    # Initialize and execute the backtracking CSP solver

    variables = create_variables()
    domains = create_domains()

    # Start with an empty assignment
    assignment = {}

    # Initialize team statistics
    stats = initialize_stats() # Avoid having to do this over and over

    # Begin the recursive search
    return backtrack(assignment, variables, domains, stats)