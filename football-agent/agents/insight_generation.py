"""
agents/insight_generation.py
─────────────────────────────
Insight Generation Agent
Calls Granite a second time to produce a plain-English match report from the
structured prediction data.  Returns a human-readable string.
"""

from __future__ import annotations
import requests
import json
from config import WATSONX_URL, WATSONX_PROJECT_ID, GRANITE_MODEL_ID
from agents.prediction import _get_iam_token


def generate_insight(team_a: str, team_b: str,
                     analysis_a: dict, analysis_b: dict,
                     h2h: dict, prediction: dict) -> str:
    """
    Ask Granite to write a short match preview / prediction explanation
    that is suitable for displaying on the dashboard.
    """
    wp   = prediction.get("win_probability", {})
    prob_a = wp.get(team_a, "?")
    prob_b = wp.get(team_b, "?")
    prob_d = wp.get("draw", "?")

    factors = "\n".join(f"  - {f}" for f in prediction.get("key_factors", []))

    prompt = f"""<|system|>
You are a charismatic football pundit writing for a general audience.
Write concisely in 3-4 short paragraphs. No bullet points.
<|user|>
Write a match preview and prediction explanation for {team_a} vs {team_b}.

Use these facts:
- Predicted winner: {prediction.get('predicted_winner')}
- Win probabilities: {team_a} {prob_a:.0%}, Draw {prob_d:.0%}, {team_b} {prob_b:.0%}
- Predicted scoreline: {prediction.get('predicted_scoreline')}
- Confidence: {prediction.get('confidence')}
- Key factors identified by the model:
{factors}

- {team_a} recent form: {' '.join(analysis_a.get('recent_form', []))}
- {team_b} recent form: {' '.join(analysis_b.get('recent_form', []))}
- {team_a} key players: {', '.join(analysis_a.get('key_players', []))}
- {team_b} key players: {', '.join(analysis_b.get('key_players', []))}
- Head-to-head: {json.dumps(h2h)}

Keep it engaging and under 250 words.
<|assistant|>
"""

    token = _get_iam_token()

    payload = {
        "model_id": GRANITE_MODEL_ID,
        "input":    prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens":  450,
            "temperature":     0.7,
        },
        "project_id": WATSONX_PROJECT_ID,
    }

    url  = f"{WATSONX_URL}/ml/v1/text/generation?version=2023-05-29"
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type":  "application/json",
            "Accept":        "application/json",
        },
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()

    return resp.json()["results"][0]["generated_text"].strip()
