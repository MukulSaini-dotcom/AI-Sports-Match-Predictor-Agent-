"""
app.py
------
Flask web server for the World Cup AI Prediction Agent.
Serves a team-selector UI and runs predictions via the existing agent pipeline.

Run:
    python app.py
Then open http://localhost:5000 in Chrome (it opens automatically).
"""

from __future__ import annotations
import threading
import webbrowser
import json
from flask import Flask, render_template_string, request, jsonify
from orchestrator import run_prediction
from agents.data_collection import TEAM_DATA

app = Flask(__name__)

TEAMS = sorted(TEAM_DATA.keys())

# ── HTML template (single-file, no external assets) ───────────────────────────
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Cup AI Prediction</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system,"Segoe UI",system-ui,sans-serif;
    background: #f0f4f8; color: #1f2328; min-height: 100vh;
  }

  /* ── Header ── */
  .header {
    background: #1a3a5c; color: #fff;
    padding: 18px 32px; display: flex; align-items: center; gap: 14px;
  }
  .header h1 { font-size: 1.3rem; font-weight: 700; }
  .header span { font-size: 0.85rem; opacity: .7; }

  /* ── Selector card ── */
  .selector {
    max-width: 860px; margin: 32px auto; padding: 0 20px;
  }
  .card {
    background: #fff; border: 1px solid #d1d9e0;
    border-radius: 10px; padding: 28px 32px; margin-bottom: 20px;
  }
  .card h2 { font-size: 1rem; font-weight: 600; margin-bottom: 18px; color: #1a3a5c; }

  .teams-row {
    display: grid; grid-template-columns: 1fr 48px 1fr; align-items: center; gap: 12px;
  }
  .vs-label {
    text-align: center; font-size: 1.1rem; font-weight: 800; color: #9ca3af;
  }
  select {
    width: 100%; padding: 10px 14px; font-size: 0.95rem;
    border: 1.5px solid #d1d9e0; border-radius: 7px;
    background: #f7f9fb; color: #1f2328; appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' stroke='%239ca3af' stroke-width='1.5' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-position: right 12px center;
    cursor: pointer;
  }
  select:focus { outline: none; border-color: #1a3a5c; }

  .predict-btn {
    width: 100%; margin-top: 22px; padding: 13px;
    background: #1a3a5c; color: #fff; border: none;
    border-radius: 8px; font-size: 1rem; font-weight: 700;
    cursor: pointer; transition: background .15s;
  }
  .predict-btn:hover { background: #163254; }
  .predict-btn:disabled { background: #9ca3af; cursor: not-allowed; }

  /* ── Spinner ── */
  .spinner-wrap { text-align: center; padding: 40px; display: none; }
  .spinner {
    display: inline-block; width: 38px; height: 38px;
    border: 4px solid #e5e7eb; border-top-color: #1a3a5c;
    border-radius: 50%; animation: spin .8s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  .spinner-wrap p { margin-top: 14px; color: #57606a; font-size: 0.9rem; }

  /* ── Error ── */
  .error-box {
    background: #fef2f2; border: 1px solid #fca5a5;
    border-radius: 8px; padding: 14px 18px; color: #b91c1c;
    font-size: 0.88rem; display: none; margin-top: 16px;
  }

  /* ── Result dashboard ── */
  #result { display: none; }

  .hero-card {
    background: #fff; border: 1px solid #d1d9e0;
    border-radius: 10px; padding: 28px 32px; margin-bottom: 16px;
    text-align: center;
  }
  .match-title { font-size: 0.8rem; color: #57606a; margin-bottom: 8px; text-transform: uppercase; letter-spacing: .06em; }
  .teams-hero { display: flex; align-items: center; justify-content: center; gap: 20px; flex-wrap: wrap; }
  .team-block { text-align: center; min-width: 140px; }
  .team-name-big { font-size: 1.5rem; font-weight: 800; }
  .form-row { margin-top: 6px; display: flex; gap: 4px; justify-content: center; flex-wrap: wrap; }
  .badge {
    display: inline-block; width: 24px; height: 24px; border-radius: 5px;
    color: #fff; font-size: 0.72rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
  }
  .score-block { text-align: center; }
  .scoreline { font-size: 2.2rem; font-weight: 900; color: #1a3a5c; }
  .score-sub { font-size: 0.78rem; color: #57606a; margin-top: 2px; }
  .winner-pill {
    display: inline-block; background: #1a3a5c; color: #fff;
    border-radius: 20px; padding: 4px 16px; font-size: 0.82rem;
    font-weight: 700; margin-top: 10px;
  }
  .conf-pill {
    display: inline-block; border-radius: 20px; padding: 3px 12px;
    font-size: 0.78rem; font-weight: 700; color: #fff; margin-top: 6px; margin-left: 6px;
  }

  /* prob bars */
  .prob-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; margin-top: 6px; }
  .prob-cell { text-align: center; }
  .prob-val { font-size: 1.7rem; font-weight: 800; }
  .prob-lbl { font-size: 0.75rem; color: #57606a; margin-bottom: 6px; }
  .bar-outer { height: 9px; background: #e5e7eb; border-radius: 5px; overflow: hidden; }
  .bar-inner { height: 100%; border-radius: 5px; transition: width .6s ease; }

  /* two col */
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
  .two-col .card { margin-bottom: 0; }

  /* stats table */
  table.stats { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
  table.stats td { padding: 7px 8px; border-bottom: 1px solid #f0f4f8; }
  table.stats td.lbl { text-align: center; color: #57606a; font-size: 0.78rem; }
  table.stats tr:last-child td { border-bottom: none; }

  /* h2h */
  .h2h-grid { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 10px; text-align: center; }
  .h2h-val { font-size: 1.5rem; font-weight: 800; }
  .h2h-lbl { font-size: 0.75rem; color: #57606a; }

  /* insight */
  .insight-text { white-space: pre-line; line-height: 1.75; font-size: 0.9rem; }

  /* players */
  .player-tag {
    display: inline-block; background: #f0f4f8; border: 1px solid #d1d9e0;
    border-radius: 20px; padding: 3px 12px; font-size: 0.8rem; margin: 3px 2px;
  }

  /* factors */
  ul.factors { padding-left: 18px; }
  ul.factors li { margin-bottom: 5px; font-size: 0.88rem; }

  footer {
    text-align: center; color: #9ca3af; font-size: 0.73rem;
    padding: 24px; border-top: 1px solid #e5e7eb; margin-top: 10px;
  }
</style>
</head>
<body>

<div class="header">
  <div>
    <h1>World Cup AI Prediction Agent</h1>
    <span>Powered by IBM watsonx.ai &middot; Granite Model</span>
  </div>
</div>

<div class="selector">

  <!-- Team selector -->
  <div class="card">
    <h2>Select Teams to Predict</h2>
    <div class="teams-row">
      <div>
        <label style="font-size:.8rem;color:#57606a;display:block;margin-bottom:6px">Home Team</label>
        <select id="teamA">
          {% for t in teams %}
          <option value="{{ t }}" {% if t == 'Brazil' %}selected{% endif %}>{{ t }}</option>
          {% endfor %}
        </select>
      </div>
      <div class="vs-label">VS</div>
      <div>
        <label style="font-size:.8rem;color:#57606a;display:block;margin-bottom:6px">Away Team</label>
        <select id="teamB">
          {% for t in teams %}
          <option value="{{ t }}" {% if t == 'Argentina' %}selected{% endif %}>{{ t }}</option>
          {% endfor %}
        </select>
      </div>
    </div>
    <button class="predict-btn" id="predictBtn" onclick="predict()">
      Predict Match
    </button>
    <div class="error-box" id="errorBox"></div>
  </div>

  <!-- Spinner -->
  <div class="spinner-wrap" id="spinner">
    <div class="spinner"></div>
    <p id="spinnerMsg">Running prediction agents...</p>
  </div>

  <!-- Result -->
  <div id="result"></div>

</div>

<footer>Made with IBM Bob &nbsp;&middot;&nbsp; watsonx.ai World Cup Prediction Agent</footer>

<script>
  const spinnerMessages = [
    "Collecting team data...",
    "Analysing performance...",
    "Asking Granite to predict...",
    "Generating match insight...",
    "Almost done..."
  ];
  let msgIdx = 0, msgTimer;

  function showSpinner() {
    document.getElementById('spinner').style.display = 'block';
    document.getElementById('result').style.display  = 'none';
    document.getElementById('errorBox').style.display = 'none';
    msgIdx = 0;
    document.getElementById('spinnerMsg').textContent = spinnerMessages[0];
    msgTimer = setInterval(() => {
      msgIdx = Math.min(msgIdx + 1, spinnerMessages.length - 1);
      document.getElementById('spinnerMsg').textContent = spinnerMessages[msgIdx];
    }, 4000);
  }

  function hideSpinner() {
    document.getElementById('spinner').style.display = 'none';
    clearInterval(msgTimer);
  }

  function badge(r) {
    const c = r === 'W' ? '#22c55e' : r === 'L' ? '#ef4444' : '#f59e0b';
    return `<div class="badge" style="background:${c}">${r}</div>`;
  }

  function bar(val, color) {
    const pct = Math.round(val * 100);
    return `<div class="bar-outer"><div class="bar-inner" style="width:${pct}%;background:${color}"></div></div>`;
  }

  function confColor(c) {
    return c === 'High' ? '#22c55e' : c === 'Medium' ? '#f59e0b' : '#ef4444';
  }

  function renderResult(d) {
    const pred = d.prediction;
    const wp   = pred.win_probability || {};
    const a    = d.analysis_a;
    const b    = d.analysis_b;
    const h2h  = d.h2h;

    const pA   = wp[d.team_a] || 0;
    const pB   = wp[d.team_b] || 0;
    const pD   = wp['draw']   || 0;

    // h2h keys
    const hA = h2h[d.team_a + '_wins'] ?? h2h[Object.keys(h2h).find(k => k.toLowerCase().includes(d.team_a.toLowerCase().split(' ')[0]) && k.includes('wins'))] ?? '?';
    const hB = h2h[d.team_b + '_wins'] ?? h2h[Object.keys(h2h).find(k => k.toLowerCase().includes(d.team_b.toLowerCase().split(' ')[0]) && k.includes('wins'))] ?? '?';

    const factors = (pred.key_factors || []).map(f => `<li>${f}</li>`).join('');
    const playersA = (a.key_players || []).map(p => `<span class="player-tag">${p}</span>`).join('');
    const playersB = (b.key_players || []).map(p => `<span class="player-tag">${p}</span>`).join('');

    function statRow(label, vA, vB, higherBetter = true) {
      const boldA = (higherBetter ? vA >= vB : vA <= vB) ? 'font-weight:700' : '';
      const boldB = (higherBetter ? vB >= vA : vB <= vA) ? 'font-weight:700' : '';
      return `<tr>
        <td style="${boldA}">${vA}</td>
        <td class="lbl">${label}</td>
        <td style="text-align:right;${boldB}">${vB}</td>
      </tr>`;
    }

    document.getElementById('result').innerHTML = `
      <!-- Hero -->
      <div class="hero-card">
        <div class="match-title">World Cup Match Prediction</div>
        <div class="teams-hero">
          <div class="team-block">
            <div class="team-name-big">${d.team_a}</div>
            <div class="form-row">${(a.recent_form||[]).map(badge).join('')}</div>
            <div style="font-size:.8rem;color:#57606a;margin-top:6px">Score: <strong>${a.composite_score}</strong></div>
          </div>
          <div class="score-block">
            <div class="scoreline">${pred.predicted_scoreline || '?'}</div>
            <div class="score-sub">Predicted Score</div>
            <div><span class="winner-pill">Winner: ${pred.predicted_winner}</span></div>
            <div><span class="conf-pill" style="background:${confColor(pred.confidence)}">${pred.confidence} Confidence</span></div>
          </div>
          <div class="team-block">
            <div class="team-name-big">${d.team_b}</div>
            <div class="form-row">${(b.recent_form||[]).map(badge).join('')}</div>
            <div style="font-size:.8rem;color:#57606a;margin-top:6px">Score: <strong>${b.composite_score}</strong></div>
          </div>
        </div>
      </div>

      <!-- Win Probabilities -->
      <div class="card">
        <h2>Win Probabilities</h2>
        <div class="prob-grid">
          <div class="prob-cell">
            <div class="prob-lbl">${d.team_a} Win</div>
            <div class="prob-val" style="color:#1a3a5c">${Math.round(pA*100)}%</div>
            ${bar(pA, '#1a3a5c')}
          </div>
          <div class="prob-cell">
            <div class="prob-lbl">Draw</div>
            <div class="prob-val" style="color:#9ca3af">${Math.round(pD*100)}%</div>
            ${bar(pD, '#9ca3af')}
          </div>
          <div class="prob-cell">
            <div class="prob-lbl">${d.team_b} Win</div>
            <div class="prob-val" style="color:#7c5cd8">${Math.round(pB*100)}%</div>
            ${bar(pB, '#7c5cd8')}
          </div>
        </div>
      </div>

      <!-- H2H -->
      <div class="card">
        <h2>Head-to-Head Record</h2>
        <div class="h2h-grid">
          <div><div class="h2h-val">${h2h.matches ?? '?'}</div><div class="h2h-lbl">Total</div></div>
          <div><div class="h2h-val" style="color:#1a3a5c">${hA}</div><div class="h2h-lbl">${d.team_a} Wins</div></div>
          <div><div class="h2h-val" style="color:#9ca3af">${h2h.draws ?? '?'}</div><div class="h2h-lbl">Draws</div></div>
          <div><div class="h2h-val" style="color:#7c5cd8">${hB}</div><div class="h2h-lbl">${d.team_b} Wins</div></div>
        </div>
      </div>

      <!-- Stats -->
      <div class="card">
        <h2>Team Stats Comparison</h2>
        <table class="stats">
          <thead><tr>
            <td style="font-weight:700">${d.team_a}</td>
            <td class="lbl"></td>
            <td style="font-weight:700;text-align:right">${d.team_b}</td>
          </tr></thead>
          <tbody>
            ${statRow('FIFA Ranking', a.fifa_ranking, b.fifa_ranking, false)}
            ${statRow('Form Score', a.form_score, b.form_score)}
            ${statRow('Attack', a.attack_strength, b.attack_strength)}
            ${statRow('Defence', a.defence_strength, b.defence_strength)}
            ${statRow('Goal Diff (last 5)', a.goal_diff, b.goal_diff)}
          </tbody>
        </table>
      </div>

      <!-- Players -->
      <div class="two-col">
        <div class="card">
          <h2>Key Players &mdash; ${d.team_a}</h2>
          <div>${playersA}</div>
        </div>
        <div class="card">
          <h2>Key Players &mdash; ${d.team_b}</h2>
          <div>${playersB}</div>
        </div>
      </div>

      <!-- Key Factors -->
      <div class="card">
        <h2>AI Key Factors</h2>
        <ul class="factors">${factors}</ul>
      </div>

      <!-- Insight -->
      <div class="card">
        <h2>Match Insight (Granite)</h2>
        <p class="insight-text">${d.insight.replace(/</g,'&lt;').replace(/>/g,'&gt;')}</p>
      </div>
    `;
    document.getElementById('result').style.display = 'block';
    document.getElementById('result').scrollIntoView({ behavior: 'smooth' });
  }

  async function predict() {
    const teamA = document.getElementById('teamA').value;
    const teamB = document.getElementById('teamB').value;

    if (teamA === teamB) {
      const eb = document.getElementById('errorBox');
      eb.textContent = 'Please select two different teams.';
      eb.style.display = 'block';
      return;
    }

    document.getElementById('predictBtn').disabled = true;
    document.getElementById('predictBtn').textContent = 'Running...';
    showSpinner();

    try {
      const resp = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ team_a: teamA, team_b: teamB })
      });

      const data = await resp.json();
      hideSpinner();

      if (!resp.ok) {
        const eb = document.getElementById('errorBox');
        eb.textContent = 'Error: ' + (data.error || 'Unknown error');
        eb.style.display = 'block';
      } else {
        renderResult(data);
      }
    } catch (err) {
      hideSpinner();
      const eb = document.getElementById('errorBox');
      eb.textContent = 'Network error: ' + err.message;
      eb.style.display = 'block';
    }

    document.getElementById('predictBtn').disabled = false;
    document.getElementById('predictBtn').textContent = 'Predict Match';
  }
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(PAGE, teams=TEAMS)


@app.route("/predict", methods=["POST"])
def predict():
    data   = request.get_json()
    team_a = data.get("team_a", "").strip()
    team_b = data.get("team_b", "").strip()

    if not team_a or not team_b:
        return jsonify({"error": "Both team_a and team_b are required."}), 400
    if team_a == team_b:
        return jsonify({"error": "Please select two different teams."}), 400

    try:
        result = run_prediction(team_a, team_b)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def open_browser():
    webbrowser.open("http://localhost:5000")


if __name__ == "__main__":
    # Open Chrome after a short delay to let Flask start
    threading.Timer(1.2, open_browser).start()
    print("\n  World Cup AI Prediction Agent")
    print("  Running at http://localhost:5000")
    print("  Press Ctrl+C to stop\n")
    app.run(debug=False, port=5000)
