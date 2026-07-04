"""
dashboard.py
─────────────
Generates a self-contained HTML dashboard from a prediction result dict.
Call build_dashboard(result) and write the returned string to a .html file,
or let main.py handle it via the --save flag.
"""

from __future__ import annotations
import json
import html as _html


def _bar(value: float, color: str = "#3b82d4") -> str:
    pct = round(value * 100, 1)
    return (
        f'<div class="bar-outer">'
        f'<div class="bar-inner" style="width:{pct}%;background:{color}"></div>'
        f'<span class="bar-label">{pct}%</span>'
        f'</div>'
    )


def _form_badges(form: list[str]) -> str:
    colors = {"W": "#22c55e", "D": "#f59e0b", "L": "#ef4444"}
    badges = []
    for r in form:
        c = colors.get(r, "#888")
        badges.append(f'<span class="badge" style="background:{c}">{r}</span>')
    return " ".join(badges)


def build_dashboard(result: dict) -> str:
    team_a    = result["team_a"]
    team_b    = result["team_b"]
    pred      = result["prediction"]
    an_a      = result["analysis_a"]
    an_b      = result["analysis_b"]
    h2h       = result["h2h"]
    insight   = _html.escape(result.get("insight", ""))
    winner    = pred.get("predicted_winner", "?")
    scoreline = pred.get("predicted_scoreline", "?")
    confidence= pred.get("confidence", "?")
    wp        = pred.get("win_probability", {})
    prob_a    = wp.get(team_a, 0.0)
    prob_b    = wp.get(team_b, 0.0)
    prob_d    = wp.get("draw", 0.0)

    factors_html = "".join(
        f'<li>{_html.escape(str(f))}</li>'
        for f in pred.get("key_factors", [])
    )

    def stat_row(label, val_a, val_b, higher_is_better=True):
        bold_a = "font-weight:600;" if (higher_is_better and val_a >= val_b) or \
                                       (not higher_is_better and val_a <= val_b) else ""
        bold_b = "font-weight:600;" if (higher_is_better and val_b >= val_a) or \
                                       (not higher_is_better and val_b <= val_a) else ""
        return (
            f'<tr>'
            f'<td style="{bold_a}">{val_a}</td>'
            f'<td class="label">{label}</td>'
            f'<td style="{bold_b}">{val_b}</td>'
            f'</tr>'
        )

    # H2H values — keys vary depending on data source
    h2h_a = h2h.get(f"{team_a}_wins",
             h2h.get(f"{team_a.lower()}_wins",
             h2h.get("brazil_wins", "?")))
    h2h_b = h2h.get(f"{team_b}_wins",
             h2h.get(f"{team_b.lower()}_wins",
             h2h.get("argentina_wins", "?")))
    h2h_d = h2h.get("draws", "?")
    h2h_t = h2h.get("matches", "?")

    conf_color = {"High": "#22c55e", "Medium": "#f59e0b", "Low": "#ef4444"}.get(confidence, "#888")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Cup Prediction: {team_a} vs {team_b}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system,"Segoe UI",system-ui,sans-serif;
    font-size: 14px; line-height: 1.6;
    background: #f7f8fa; color: #1f2328;
  }}
  .page {{ max-width: 780px; margin: 0 auto; padding: 28px 18px 48px; }}
  h1 {{ font-size: 1.5rem; font-weight: 700; margin-bottom: 4px; }}
  h2 {{ font-size: 1.05rem; font-weight: 600; margin-bottom: 12px; color: #1f2328; }}
  .subtitle {{ color: #57606a; margin-bottom: 28px; font-size: 0.9rem; }}
  .card {{
    background: #fff; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 20px 22px; margin-bottom: 18px;
  }}
  .hero {{
    display: grid; grid-template-columns: 1fr auto 1fr;
    align-items: center; gap: 12px; margin-bottom: 10px;
  }}
  .team-name {{ font-size: 1.25rem; font-weight: 700; }}
  .team-a {{ text-align: left; }}
  .team-b {{ text-align: right; }}
  .vs-block {{ text-align: center; }}
  .scoreline {{ font-size: 2rem; font-weight: 800; color: #3b82d4; }}
  .vs-label {{ font-size: 0.75rem; color: #57606a; }}
  .winner-badge {{
    display: inline-block; background: #3b82d4; color: #fff;
    border-radius: 20px; padding: 3px 14px; font-size: 0.8rem;
    font-weight: 600; margin-top: 6px;
  }}
  .conf-badge {{
    display: inline-block; border-radius: 20px; padding: 3px 12px;
    font-size: 0.78rem; font-weight: 600; color: #fff;
    background: {conf_color};
  }}
  .prob-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }}
  .prob-cell {{ text-align: center; }}
  .prob-value {{ font-size: 1.6rem; font-weight: 800; }}
  .prob-label {{ font-size: 0.78rem; color: #57606a; }}
  .bar-outer {{
    height: 10px; background: #e5e7eb; border-radius: 6px;
    margin: 8px 0 2px; position: relative; overflow: visible;
  }}
  .bar-inner {{ height: 100%; border-radius: 6px; }}
  .bar-label {{ font-size: 0.75rem; color: #57606a; }}
  table.stats {{ width: 100%; border-collapse: collapse; }}
  table.stats td {{ padding: 6px 8px; border-bottom: 1px solid #e5e7eb; font-size: 0.88rem; }}
  table.stats td.label {{ text-align: center; color: #57606a; font-size: 0.8rem; }}
  table.stats tr:last-child td {{ border-bottom: none; }}
  .badge {{
    display: inline-block; color: #fff; font-size: 0.75rem;
    font-weight: 700; border-radius: 4px; padding: 1px 7px;
  }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .insight-text {{ white-space: pre-line; color: #1f2328; line-height: 1.7; }}
  ul.factors {{ padding-left: 18px; }}
  ul.factors li {{ margin-bottom: 4px; }}
  .h2h-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 8px; text-align: center; }}
  .h2h-val {{ font-size: 1.4rem; font-weight: 700; }}
  .h2h-lbl {{ font-size: 0.75rem; color: #57606a; }}
  footer {{
    margin-top: 32px; padding-top: 14px;
    border-top: 1px solid #e5e7eb;
    text-align: center; color: #57606a; font-size: 0.75rem;
  }}
</style>
</head>
<body>
<div class="page">

  <h1>⚽ World Cup Match Prediction</h1>
  <p class="subtitle">Powered by IBM watsonx.ai · Granite Model</p>

  <!-- Hero card -->
  <div class="card">
    <div class="hero">
      <div class="team-a">
        <div class="team-name">{team_a}</div>
        <div>{_form_badges(an_a.get("recent_form", []))}</div>
        <div style="font-size:0.8rem;color:#57606a;margin-top:4px">
          Composite: <strong>{an_a['composite_score']}</strong>
        </div>
      </div>
      <div class="vs-block">
        <div class="scoreline">{scoreline}</div>
        <div class="vs-label">Predicted Score</div>
        <div><span class="winner-badge">🏆 {winner}</span></div>
        <div style="margin-top:8px"><span class="conf-badge">{confidence} Confidence</span></div>
      </div>
      <div class="team-b">
        <div class="team-name" style="text-align:right">{team_b}</div>
        <div style="text-align:right">{_form_badges(an_b.get("recent_form", []))}</div>
        <div style="font-size:0.8rem;color:#57606a;margin-top:4px;text-align:right">
          Composite: <strong>{an_b['composite_score']}</strong>
        </div>
      </div>
    </div>
  </div>

  <!-- Win probabilities -->
  <div class="card">
    <h2>Win Probabilities</h2>
    <div class="prob-grid">
      <div class="prob-cell">
        <div class="prob-value" style="color:#3b82d4">{prob_a:.0%}</div>
        <div class="prob-label">{team_a} Win</div>
        {_bar(prob_a, "#3b82d4")}
      </div>
      <div class="prob-cell">
        <div class="prob-value" style="color:#57606a">{prob_d:.0%}</div>
        <div class="prob-label">Draw</div>
        {_bar(prob_d, "#9ca3af")}
      </div>
      <div class="prob-cell">
        <div class="prob-value" style="color:#7c5cd8">{prob_b:.0%}</div>
        <div class="prob-label">{team_b} Win</div>
        {_bar(prob_b, "#7c5cd8")}
      </div>
    </div>
  </div>

  <!-- Head-to-head -->
  <div class="card">
    <h2>Head-to-Head Record</h2>
    <div class="h2h-grid">
      <div><div class="h2h-val">{h2h_t}</div><div class="h2h-lbl">Total Matches</div></div>
      <div><div class="h2h-val" style="color:#3b82d4">{h2h_a}</div><div class="h2h-lbl">{team_a} Wins</div></div>
      <div><div class="h2h-val" style="color:#57606a">{h2h_d}</div><div class="h2h-lbl">Draws</div></div>
      <div><div class="h2h-val" style="color:#7c5cd8">{h2h_b}</div><div class="h2h-lbl">{team_b} Wins</div></div>
    </div>
  </div>

  <!-- Stats comparison -->
  <div class="card">
    <h2>Team Stats Comparison</h2>
    <table class="stats">
      <thead>
        <tr>
          <td style="font-weight:600;font-size:0.85rem">{team_a}</td>
          <td class="label"></td>
          <td style="font-weight:600;font-size:0.85rem;text-align:right">{team_b}</td>
        </tr>
      </thead>
      <tbody>
        {stat_row("FIFA Ranking", an_a['fifa_ranking'], an_b['fifa_ranking'], higher_is_better=False)}
        {stat_row("Form Score", an_a['form_score'], an_b['form_score'])}
        {stat_row("Attack Strength", an_a['attack_strength'], an_b['attack_strength'])}
        {stat_row("Defence Strength", an_a['defence_strength'], an_b['defence_strength'])}
        {stat_row("Goal Diff (last 5)", an_a['goal_diff'], an_b['goal_diff'])}
        {stat_row("Ranking Score", an_a['ranking_score'], an_b['ranking_score'])}
      </tbody>
    </table>
  </div>

  <!-- Key players + factors -->
  <div class="two-col">
    <div class="card">
      <h2>Key Players — {team_a}</h2>
      <ul class="factors">
        {"".join(f"<li>{_html.escape(str(p))}</li>" for p in an_a.get("key_players", []))}
      </ul>
    </div>
    <div class="card">
      <h2>Key Players — {team_b}</h2>
      <ul class="factors">
        {"".join(f"<li>{_html.escape(str(p))}</li>" for p in an_b.get("key_players", []))}
      </ul>
    </div>
  </div>

  <!-- AI Key Factors -->
  <div class="card">
    <h2>AI Key Factors</h2>
    <ul class="factors">{factors_html}</ul>
  </div>

  <!-- Match insight -->
  <div class="card">
    <h2>Match Insight (Granite)</h2>
    <p class="insight-text">{insight}</p>
  </div>

  <footer>Made with IBM Bob &nbsp;·&nbsp; watsonx.ai World Cup Prediction Agent</footer>
</div>
</body>
</html>"""
