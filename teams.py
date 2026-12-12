from itertools import combinations
import math

# File containing team list, abbreviations, protected rivalries, and team information
# List of all 18 Big Ten Conference teams (alphabetical order) using abbreviations
TEAMS = ["ILL", "IND", "IOWA", "MD", "MICH", "MSU", "MINN", "NEB",
         "NW", "OSU", "ORE", "PSU", "PUR", "RUTG", "UCLA", "USC", 
         "WASH", "WISC"]

# List of the 12 protected rivalry matchups in the Big Ten
# Hard constraint: The matchups in this list MUST occur during a single Big Ten football season
PROTECTED_RIVALRIES = [("MICH", "OSU"), # "The Game" 
                       ("MINN", "WISC"), # Paul Bunyan's Axe
                       ("ILL", "NW"), # Land of Lincoln Trophy
                       ("ILL", "PUR"), # Purdue Cannon
                       ("IND", "PUR"), # Old Oaken Bucket
                       ("IOWA", "MINN"), # Floyd of Rosedale
                       ("IOWA", "NEB"), # Heroes Trophy
                       ("IOWA", "WISC"), # Heartland Trophy
                       ("MD", "RUTG"),
                       ("MICH", "MSU"), # Paul Bunyan Trophy
                       ("ORE", "WASH"),
                       ("USC", "UCLA") # Victory Bell
                       ]

# There are 153 possible different matchups that can take place between the 18 teams (not taking into account home/away)
# Will allow the CSP solver to handle home/away representation
# Will generate all possible matchups in this file using .combinations
POSSIBLE_MATCHUPS = list(combinations(TEAMS, 2))

# I'm storing stadium information for each team in a dictionary using the team abbreviation as the key
# Each team name will be key for nested dictionary containing their stadium name, lat, and long coordinates
# Using lat, long since this will allow for travel distance calculations using Haversine formula
STADIUMS = {
    "ILL": {
        "name": "University of Illinois Memorial Stadium",
        "latitude": 40.0997,
        "longitude": -88.2359
    },
    "IND": {
        "name": "Memorial Stadium",
        "latitude": 39.1814,
        "longitude": -86.5256
    },
    "IOWA": {
        "name": "Kinnick Stadium",
        "latitude": 41.6591,
        "longitude": -91.5511
    },
    "MD": {
        "name": "SECU Stadium",
        "latitude": 38.9905,
        "longitude": -76.9473
    },
    "MICH": {
        "name": "Michigan Stadium",
        "latitude": 42.2660,
        "longitude": -83.7486
    },
    "MSU": {
        "name": "Spartan Stadium",
        "latitude": 42.7284,
        "longitude": -84.4849
    },
    "MINN": {
        "name": "Huntington Bank Stadium",
        "latitude": 44.9767,
        "longitude": -93.2246 
    },
    "NEB": {
        "name": "Memorial Stadium",
        "latitude": 40.8209,
        "longitude": -96.7056
    },
    "NW": {
        "name": "Ryan Field",
        "latitude": 42.0655,
        "longitude": -87.6925
    },
    "OSU": {
        "name": "Ohio Stadium",
        "latitude": 40.0024,
        "longitude": -83.0197
    },
    "ORE": {
        "name": "Autzen Stadium", 
        "latitude": 44.0584,
        "longitude": -123.0685
    },
    "PSU": {
        "name": "Beaver Stadium",
        "latitude": 40.8115,
        "longitude": -77.8551
    },
    "PUR": {
        "name": "Ross-Ade Stadium",
        "latitude": 40.4346,
        "longitude": -86.9185
    },
    "RUTG": {
        "name": "SHI Stadium", 
        "latitude": 40.5138,
        "longitude": -74.4652
    },
    "UCLA": {
        "name": "Rose Bowl Stadium",
        "latitude": 34.1615,
        "longitude": -118.1676
    },
    "USC": {
        "name": "LA Memorial Coliseum",
        "latitude": 34.0139,
        "longitude": -118.2878
    },
    "WASH": {
        "name": "Husky Stadium",
        "latitude": 47.6504,
        "longitude": -122.3016
    },
    "WISC": {
        "name": "Camp Randall Stadium",
        "latitude": 43.0700,
        "longitude": -89.4127
    }
}

# Helper function for calculating distance between two teams' stadiums
def get_distance(team1, team2):
    # Earth's mean radius in miles
    R = 3958.8

    # Retrieve stadium information
    stadium1 = STADIUMS[team1]
    stadium2 = STADIUMS[team2]

    # Get latitude and longitude coordinates
    lat1, long1 = stadium1["latitude"], stadium1["longitude"]
    lat2, long2 = stadium2["latitude"], stadium2["longitude"]

    # Convert decimal degrees to radians
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(long2 - long1)

    # Haversine formula
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2)
        * math.sin(dlambda / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


### Scheduling Parameters ###
NUM_TEAMS = len(TEAMS)
GAMES_PER_TEAM = 9
# Ignoring nonconference schedule completely. Treat conference season as 10 
# week season with 9 games and 1 bye for each team
NUM_WEEKS = 10
TOTAL_GAMES = NUM_TEAMS * GAMES_PER_TEAM // 2