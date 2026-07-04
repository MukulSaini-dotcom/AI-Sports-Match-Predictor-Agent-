"""
agents/data_collection.py
─────────────────────────
Data Collection Agent
Returns static World Cup team stats and head-to-head records.
No external API calls — all data is bundled here.
"""

TEAM_DATA = {
    "Brazil": {
        "team": "Brazil",
        "fifa_ranking": 5,
        "recent_form": ["W", "W", "D", "W", "W"],
        "goals_scored_last5": 10,
        "goals_conceded_last5": 3,
        "key_players": ["Vinicius Jr", "Rodrygo", "Alisson"],
    },
    "Argentina": {
        "team": "Argentina",
        "fifa_ranking": 1,
        "recent_form": ["W", "W", "W", "D", "W"],
        "goals_scored_last5": 12,
        "goals_conceded_last5": 2,
        "key_players": ["Lionel Messi", "Julian Alvarez", "Emi Martinez"],
    },
    "France": {
        "team": "France",
        "fifa_ranking": 2,
        "recent_form": ["W", "D", "W", "W", "L"],
        "goals_scored_last5": 9,
        "goals_conceded_last5": 5,
        "key_players": ["Kylian Mbappe", "Antoine Griezmann", "Mike Maignan"],
    },
    "England": {
        "team": "England",
        "fifa_ranking": 4,
        "recent_form": ["W", "W", "D", "W", "D"],
        "goals_scored_last5": 8,
        "goals_conceded_last5": 4,
        "key_players": ["Jude Bellingham", "Harry Kane", "Bukayo Saka"],
    },
    "Spain": {
        "team": "Spain",
        "fifa_ranking": 7,
        "recent_form": ["W", "W", "W", "D", "W"],
        "goals_scored_last5": 14,
        "goals_conceded_last5": 3,
        "key_players": ["Pedri", "Alvaro Morata", "Unai Simon"],
    },
    "Germany": {
        "team": "Germany",
        "fifa_ranking": 16,
        "recent_form": ["D", "W", "L", "W", "D"],
        "goals_scored_last5": 7,
        "goals_conceded_last5": 6,
        "key_players": ["Florian Wirtz", "Kai Havertz", "Manuel Neuer"],
    },
    "Portugal": {
        "team": "Portugal",
        "fifa_ranking": 6,
        "recent_form": ["W", "W", "W", "W", "D"],
        "goals_scored_last5": 13,
        "goals_conceded_last5": 3,
        "key_players": ["Cristiano Ronaldo", "Bruno Fernandes", "Ruben Dias"],
    },
    "Netherlands": {
        "team": "Netherlands",
        "fifa_ranking": 8,
        "recent_form": ["W", "D", "W", "W", "L"],
        "goals_scored_last5": 9,
        "goals_conceded_last5": 5,
        "key_players": ["Virgil van Dijk", "Cody Gakpo", "Xavi Simons"],
    },
    "Morocco": {
        "team": "Morocco",
        "fifa_ranking": 14,
        "recent_form": ["W", "W", "D", "W", "L"],
        "goals_scored_last5": 7,
        "goals_conceded_last5": 4,
        "key_players": ["Achraf Hakimi", "Hakim Ziyech", "Yassine Bounou"],
    },
    "Croatia": {
        "team": "Croatia",
        "fifa_ranking": 10,
        "recent_form": ["D", "W", "W", "D", "W"],
        "goals_scored_last5": 8,
        "goals_conceded_last5": 4,
        "key_players": ["Luka Modric", "Ivan Perisic", "Dominik Livakovic"],
    },
    "Belgium": {
        "team": "Belgium",
        "fifa_ranking": 3,
        "recent_form": ["W", "D", "W", "L", "W"],
        "goals_scored_last5": 9,
        "goals_conceded_last5": 5,
        "key_players": ["Kevin De Bruyne", "Romelu Lukaku", "Thibaut Courtois"],
    },
    "Uruguay": {
        "team": "Uruguay",
        "fifa_ranking": 12,
        "recent_form": ["W", "W", "D", "W", "L"],
        "goals_scored_last5": 8,
        "goals_conceded_last5": 5,
        "key_players": ["Federico Valverde", "Darwin Nunez", "Jose Maria Gimenez"],
    },
}

HEAD_TO_HEAD = {
    ("Brazil",    "Argentina"):  {"matches": 110, "Brazil_wins": 45,    "Argentina_wins": 40,   "draws": 25},
    ("France",    "England"):    {"matches": 32,  "France_wins": 17,    "England_wins": 9,      "draws": 6},
    ("Spain",     "Germany"):    {"matches": 24,  "Spain_wins": 10,     "Germany_wins": 9,      "draws": 5},
    ("Portugal",  "France"):     {"matches": 26,  "Portugal_wins": 8,   "France_wins": 12,      "draws": 6},
    ("Brazil",    "France"):     {"matches": 11,  "Brazil_wins": 3,     "France_wins": 3,       "draws": 5},
    ("Brazil",    "Germany"):    {"matches": 23,  "Brazil_wins": 12,    "Germany_wins": 5,      "draws": 6},
    ("Argentina", "France"):     {"matches": 12,  "Argentina_wins": 6,  "France_wins": 3,       "draws": 3},
    ("England",   "Germany"):    {"matches": 35,  "England_wins": 13,   "Germany_wins": 15,     "draws": 7},
    ("Spain",     "Portugal"):   {"matches": 38,  "Spain_wins": 16,     "Portugal_wins": 10,    "draws": 12},
    ("Netherlands","Argentina"): {"matches": 10,  "Netherlands_wins": 3,"Argentina_wins": 4,    "draws": 3},
    ("Morocco",   "Portugal"):   {"matches": 4,   "Morocco_wins": 1,    "Portugal_wins": 2,     "draws": 1},
    ("Croatia",   "Brazil"):     {"matches": 6,   "Croatia_wins": 1,    "Brazil_wins": 4,       "draws": 1},
    ("Belgium",   "France"):     {"matches": 30,  "Belgium_wins": 11,   "France_wins": 12,      "draws": 7},
    ("Uruguay",   "Argentina"):  {"matches": 48,  "Uruguay_wins": 17,   "Argentina_wins": 17,   "draws": 14},
}


def get_team_stats(team_name: str) -> dict:
    """Return stats for a World Cup national team."""
    data = TEAM_DATA.get(team_name)
    if data is None:
        # Generic placeholder for any team not listed above
        data = {
            "team": team_name,
            "fifa_ranking": 20,
            "recent_form": ["W", "D", "L", "W", "D"],
            "goals_scored_last5": 5,
            "goals_conceded_last5": 5,
            "key_players": ["Player A", "Player B", "Player C"],
        }
    return data


def get_head_to_head(team_a: str, team_b: str) -> dict:
    """Return the head-to-head record between two teams."""
    key = (team_a, team_b)
    rev = (team_b, team_a)

    record = HEAD_TO_HEAD.get(key) or HEAD_TO_HEAD.get(rev)
    if record:
        return record

    # Generic fallback for pairs not in the table
    return {
        "matches": 5,
        f"{team_a}_wins": 2,
        f"{team_b}_wins": 2,
        "draws": 1,
    }
