"""
main.py
-------
Entry point.  Run from the terminal:

    python main.py                          # default: Brazil vs Argentina
    python main.py "France" "England"       # custom match
    python main.py "Spain" "Germany" --save # save JSON only, no browser
    python main.py "Spain" "Germany"        # always opens dashboard in browser
"""

from __future__ import annotations
import sys
import json
import os
import webbrowser
import tempfile
from pathlib import Path
from orchestrator import run_prediction
from dashboard import build_dashboard


def main():
    # Parse CLI arguments
    args   = sys.argv[1:]
    team_a = args[0] if len(args) >= 1 and not args[0].startswith("--") else "Brazil"
    team_b = args[1] if len(args) >= 2 and not args[1].startswith("--") else "Argentina"
    save   = "--save" in args

    result = run_prediction(team_a, team_b)

    # ── Print summary to terminal ─────────────────────────────────────────────
    pred = result["prediction"]
    wp   = pred.get("win_probability", {})

    print("PREDICTION SUMMARY")
    print("──────────────────")
    print(f"  Match      : {team_a} vs {team_b}")
    print(f"  Winner     : {pred.get('predicted_winner')}")
    print(f"  Scoreline  : {pred.get('predicted_scoreline')}")
    print(f"  Confidence : {pred.get('confidence')}")
    print(f"  Win probs  : {team_a} {wp.get(team_a, '?'):.0%}  "
          f"Draw {wp.get('draw', '?'):.0%}  "
          f"{team_b} {wp.get(team_b, '?'):.0%}")
    print("\nKEY FACTORS")
    for factor in pred.get("key_factors", []):
        print(f"  • {factor}")
    print("\nMATCH INSIGHT")
    print(result["insight"])

    # ── Build HTML dashboard and open in browser ──────────────────────────────
    os.makedirs("output", exist_ok=True)
    slug      = f"{team_a.lower().replace(' ', '_')}_vs_{team_b.lower().replace(' ', '_')}"
    html_path = Path("output") / f"{slug}_dashboard.html"
    html      = build_dashboard(result)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n[dashboard] {html_path.resolve()}")

    # Open in the default browser (Chrome if it is the system default)
    webbrowser.open(html_path.resolve().as_uri())
    print("[browser]   Dashboard opened in your browser.")

    # ── Optionally also save JSON ─────────────────────────────────────────────
    if save:
        json_path = Path("output") / f"{slug}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"[saved]     {json_path.resolve()}")


if __name__ == "__main__":
    main()
