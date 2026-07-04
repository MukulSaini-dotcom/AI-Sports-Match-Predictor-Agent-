"""
agents/performance_analysis.py
───────────────────────────────
Performance Analysis Agent
Turns raw team stats into structured metrics used by the Prediction agent.
No external calls – pure computation on the data dict returned by
data_collection.get_team_stats().
"""

from __future__ import annotations
from typing import Any


def form_score(form: list[str]) -> float:
    """
    Convert a list of recent results (e.g. ['W','W','D','L','W']) to a
    0-1 score weighted toward recent games (most recent = highest weight).
    """
    weights = [1.0, 0.9, 0.8, 0.7, 0.6]   # index 0 = most recent
    points  = {"W": 3, "D": 1, "L": 0}
    max_pts = sum(3 * w for w in weights[:len(form)])
    if max_pts == 0:
        return 0.5
    earned  = sum(points.get(r, 0) * weights[i] for i, r in enumerate(form))
    return round(earned / max_pts, 3)


def attack_defence_ratio(goals_for: int, goals_against: int) -> dict:
    """
    Returns a simple attack/defence balance.
    goals_against = 0 is treated as 0.5 to avoid division by zero.
    """
    ga = goals_against if goals_against > 0 else 0.5
    return {
        "attack_strength":  round(goals_for / 5, 3),     # normalised over 5 games
        "defence_strength": round(1 - min(ga / 10, 1), 3),
        "goal_diff": goals_for - goals_against,
    }


def ranking_score(fifa_ranking: int) -> float:
    """
    Convert a FIFA ranking (1 = best, ~200 = worst) to a 0-1 score.
    Clamps to the 1-50 range for national teams likely at a World Cup.
    """
    clamped = max(1, min(fifa_ranking, 50))
    return round(1 - (clamped - 1) / 49, 3)


def analyse_team(stats: dict[str, Any]) -> dict[str, Any]:
    """
    Main entry point.  Accepts a stats dict from data_collection.get_team_stats()
    and returns a richer analysis dict.
    """
    form  = stats.get("recent_form", [])
    g_for = stats.get("goals_scored_last5", 0)
    g_ag  = stats.get("goals_conceded_last5", 0)
    rank  = stats.get("fifa_ranking", 25)

    ad    = attack_defence_ratio(g_for, g_ag)
    f_sc  = form_score(form)
    r_sc  = ranking_score(rank)

    # Composite score: form 40%, ranking 30%, attack 20%, defence 10%
    composite = round(
        0.40 * f_sc
        + 0.30 * r_sc
        + 0.20 * ad["attack_strength"]
        + 0.10 * ad["defence_strength"],
        3,
    )

    return {
        "team":              stats["team"],
        "recent_form":       form,
        "form_score":        f_sc,
        "ranking_score":     r_sc,
        "attack_strength":   ad["attack_strength"],
        "defence_strength":  ad["defence_strength"],
        "goal_diff":         ad["goal_diff"],
        "composite_score":   composite,
        "key_players":       stats.get("key_players", []),
        "fifa_ranking":      rank,
    }


def compare_teams(analysis_a: dict, analysis_b: dict) -> dict:
    """
    Compare two analysed teams and produce a pre-prediction summary.
    """
    score_a = analysis_a["composite_score"]
    score_b = analysis_b["composite_score"]
    total   = score_a + score_b if (score_a + score_b) > 0 else 1

    return {
        "team_a":            analysis_a["team"],
        "team_b":            analysis_b["team"],
        "score_a":           score_a,
        "score_b":           score_b,
        "model_win_prob_a":  round(score_a / total, 3),
        "model_win_prob_b":  round(score_b / total, 3),
        "form_advantage":    analysis_a["team"] if score_a >= score_b else analysis_b["team"],
        "attack_edge":       (
            analysis_a["team"]
            if analysis_a["attack_strength"] >= analysis_b["attack_strength"]
            else analysis_b["team"]
        ),
        "defence_edge":      (
            analysis_a["team"]
            if analysis_a["defence_strength"] >= analysis_b["defence_strength"]
            else analysis_b["team"]
        ),
    }
