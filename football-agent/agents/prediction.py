"""
agents/prediction.py
─────────────────────
Prediction Agent
Calls your watsonx.ai Granite model to predict a World Cup match result.
Builds a structured prompt from performance analysis data, sends it to the
IBM watsonx.ai Text Generation API, and returns the model's response.
"""

from __future__ import annotations
import json
import requests
from config import WATSONX_API_KEY, WATSONX_PROJECT_ID, WATSONX_URL, GRANITE_MODEL_ID


# ── IAM token helper ──────────────────────────────────────────────────────────

_cached_token: dict = {}   # {"token": str, "expires_at": float}


def _get_iam_token() -> str:
    """Exchange IBM API key for a short-lived IAM bearer token."""
    import time
    if _cached_token.get("token") and time.time() < _cached_token.get("expires_at", 0):
        return _cached_token["token"]

    resp = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": WATSONX_API_KEY,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20,
    )
    if resp.status_code == 400:
        raise SystemExit(
            "\n[ERROR] IBM IAM token request failed (400 Bad Request).\n"
            "Your WATSONX_API_KEY is missing or invalid.\n\n"
            "Fix:\n"
            "  1. Open football-agent/.env\n"
            "  2. Set WATSONX_API_KEY to your real IBM Cloud API key\n"
            "     (found at https://cloud.ibm.com/iam/apikeys)\n"
            f"\nIAM response: {resp.text}\n"
        )
    resp.raise_for_status()
    payload = resp.json()
    _cached_token["token"]      = payload["access_token"]
    _cached_token["expires_at"] = time.time() + payload.get("expires_in", 3600) - 60
    return _cached_token["token"]


# ── Prompt builder ────────────────────────────────────────────────────────────

def _build_prompt(team_a: str, team_b: str,
                  analysis_a: dict, analysis_b: dict,
                  h2h: dict) -> str:
    """
    Build a compact, fact-dense prompt for Granite.
    The model is asked to respond in strict JSON so results are easy to parse.
    """

    def form_str(form: list) -> str:
        return " ".join(form) if form else "N/A"

    h2h_summary = (
        f"{team_a} wins: {h2h.get(team_a + '_wins', h2h.get('brazil_wins', '?'))}, "
        f"{team_b} wins: {h2h.get(team_b + '_wins', h2h.get('argentina_wins', '?'))}, "
        f"Draws: {h2h.get('draws', '?')}, "
        f"Total: {h2h.get('matches', '?')}"
    )

    prompt = f"""<|system|>
You are an expert football analyst specialising in international tournaments.
Analyse the provided statistics and predict the match outcome in JSON format only.
Do not include any text outside the JSON block.
<|user|>
Predict the upcoming World Cup match between {team_a} and {team_b}.

## {team_a} Statistics
- FIFA Ranking: {analysis_a['fifa_ranking']}
- Recent Form (most recent first): {form_str(analysis_a['recent_form'])}
- Form Score (0-1): {analysis_a['form_score']}
- Attack Strength (0-1): {analysis_a['attack_strength']}
- Defence Strength (0-1): {analysis_a['defence_strength']}
- Goal Difference (last 5): {analysis_a['goal_diff']}
- Composite Performance Score: {analysis_a['composite_score']}
- Key Players: {', '.join(analysis_a['key_players'])}

## {team_b} Statistics
- FIFA Ranking: {analysis_b['fifa_ranking']}
- Recent Form (most recent first): {form_str(analysis_b['recent_form'])}
- Form Score (0-1): {analysis_b['form_score']}
- Attack Strength (0-1): {analysis_b['attack_strength']}
- Defence Strength (0-1): {analysis_b['defence_strength']}
- Goal Difference (last 5): {analysis_b['goal_diff']}
- Composite Performance Score: {analysis_b['composite_score']}
- Key Players: {', '.join(analysis_b['key_players'])}

## Head-to-Head Record
{h2h_summary}

Respond ONLY with this JSON structure (no extra text):
{{
  "predicted_winner": "<team name or 'Draw'>",
  "win_probability": {{
    "{team_a}": <0.0-1.0>,
    "{team_b}": <0.0-1.0>,
    "draw": <0.0-1.0>
  }},
  "predicted_scoreline": "<e.g. 2-1>",
  "confidence": "<Low|Medium|High>",
  "key_factors": ["<factor 1>", "<factor 2>", "<factor 3>"]
}}
<|assistant|>
"""
    return prompt


# ── Main prediction call ──────────────────────────────────────────────────────

def predict_match(team_a: str, team_b: str,
                  analysis_a: dict, analysis_b: dict,
                  h2h: dict) -> dict:
    """
    Send the match data to Granite on watsonx.ai and return a structured
    prediction dict.

    Returns a dict with keys:
        predicted_winner, win_probability, predicted_scoreline,
        confidence, key_factors, raw_response
    """
    prompt = _build_prompt(team_a, team_b, analysis_a, analysis_b, h2h)
    token  = _get_iam_token()

    payload = {
        "model_id": GRANITE_MODEL_ID,
        "input":    prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens":  400,
            "temperature":     0.2,
            "stop_sequences":  ["\n\n"],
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

    raw_text = resp.json()["results"][0]["generated_text"].strip()

    # Parse JSON from model response
    try:
        # Find the first { ... } block in the response
        start = raw_text.index("{")
        end   = raw_text.rindex("}") + 1
        result = json.loads(raw_text[start:end])
    except (ValueError, KeyError, json.JSONDecodeError):
        # Graceful fallback if model returns unexpected format
        result = {
            "predicted_winner":   "Unavailable",
            "win_probability":    {team_a: 0.5, team_b: 0.5, "draw": 0.0},
            "predicted_scoreline": "N/A",
            "confidence":         "Low",
            "key_factors":        ["Model returned unexpected format"],
        }

    result["raw_response"] = raw_text
    return result
