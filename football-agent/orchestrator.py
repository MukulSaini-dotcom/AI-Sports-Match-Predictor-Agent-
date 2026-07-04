"""
orchestrator.py
───────────────
Multi-Agent Orchestrator
Coordinates all four agents in sequence and returns a complete result dict.

Usage
─────
    from orchestrator import run_prediction
    result = run_prediction("Brazil", "Argentina")
    print(result["prediction"]["predicted_winner"])
    print(result["insight"])
"""

from __future__ import annotations
import json
from agents.data_collection    import get_team_stats, get_head_to_head
from agents.performance_analysis import analyse_team, compare_teams
from agents.prediction          import predict_match
from agents.insight_generation  import generate_insight


def run_prediction(team_a: str, team_b: str) -> dict:
    """
    Run the full pipeline and return a single result dict:

    {
        "team_a":      str,
        "team_b":      str,
        "stats_a":     dict,   # raw stats from Data Collection agent
        "stats_b":     dict,
        "analysis_a":  dict,   # enriched analysis from Performance Analysis agent
        "analysis_b":  dict,
        "comparison":  dict,   # head-to-head numeric comparison
        "h2h":         dict,   # historical head-to-head record
        "prediction":  dict,   # Granite model prediction (JSON)
        "insight":     str,    # plain-English explanation from Granite
    }
    """
    print("\n" + "="*55)
    print(f"  World Cup Prediction: {team_a} vs {team_b}")
    print("="*55)

    # ── Step 1: Data Collection ───────────────────────────────────────────────
    print("[1/4] Collecting team data...")
    stats_a = get_team_stats(team_a)
    stats_b = get_team_stats(team_b)
    h2h     = get_head_to_head(team_a, team_b)
    print(f"      [done] {team_a}: form {''.join(stats_a['recent_form'])}")
    print(f"      [done] {team_b}: form {''.join(stats_b['recent_form'])}")

    # Step 2: Performance Analysis
    print("[2/4] Analysing team performance...")
    analysis_a  = analyse_team(stats_a)
    analysis_b  = analyse_team(stats_b)
    comparison  = compare_teams(analysis_a, analysis_b)
    print(f"      [done] Composite scores - {team_a}: {analysis_a['composite_score']}  "
          f"{team_b}: {analysis_b['composite_score']}")

    # Step 3: Granite Prediction
    print("[3/4] Requesting Granite prediction from watsonx.ai...")
    prediction = predict_match(team_a, team_b, analysis_a, analysis_b, h2h)
    winner     = prediction.get("predicted_winner", "?")
    score      = prediction.get("predicted_scoreline", "?")
    confidence = prediction.get("confidence", "?")
    print(f"      [done] Winner: {winner}  |  Score: {score}  |  Confidence: {confidence}")

    # Step 4: Insight Generation
    print("[4/4] Generating match insight report...")
    insight = generate_insight(team_a, team_b, analysis_a, analysis_b, h2h, prediction)
    print("      [done] Insight generated.")

    print("\n" + "="*55 + "\n")

    return {
        "team_a":     team_a,
        "team_b":     team_b,
        "stats_a":    stats_a,
        "stats_b":    stats_b,
        "analysis_a": analysis_a,
        "analysis_b": analysis_b,
        "comparison": comparison,
        "h2h":        h2h,
        "prediction": prediction,
        "insight":    insight,
    }
