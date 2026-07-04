# ⚽ World Cup AI Prediction Agent

Predicts World Cup match outcomes using **IBM watsonx.ai (Granite)** and
**API-Football** (free tier). Four specialised agents coordinate via a central
orchestrator to produce structured predictions and plain-English insights.

---

## Architecture

```
main.py
  └── orchestrator.py
        ├── agents/data_collection.py      ← fetches team stats & H2H
        ├── agents/performance_analysis.py ← computes form/attack/defence scores
        ├── agents/prediction.py           ← calls Granite → JSON prediction
        └── agents/insight_generation.py  ← calls Granite → human-readable report
dashboard.py                               ← builds HTML dashboard from result
```

---

## Free Football Data Source

**API-Football** (via RapidAPI) — free tier gives 100 requests/day.

1. Create a free account at <https://rapidapi.com>
2. Subscribe to **API-Football** (Sports Open Data provider)
3. Copy your `X-RapidAPI-Key` into `.env`

> **No API key?** The project ships with a static fallback dataset for 8 major
> World Cup nations so you can run the full pipeline immediately.

---

## Quick Start (Step by Step)

### Step 1 — Clone & install dependencies

```bash
cd football-agent
pip install -r requirements.txt
```

### Step 2 — Configure credentials

```bash
cp .env.example .env
# Edit .env and fill in:
#   WATSONX_API_KEY, WATSONX_PROJECT_ID, GRANITE_MODEL_ID
#   RAPIDAPI_KEY  (optional – fallback data used if blank)
```

### Step 3 — Run your first single prediction (smallest working version)

```bash
python main.py
# Predicts Brazil vs Argentina using fallback data + Granite
```

### Step 4 — Predict a specific match

```bash
python main.py "France" "England"
python main.py "Spain" "Germany"
python main.py "Portugal" "Netherlands"
```

### Step 5 — Save results and open the HTML dashboard

```bash
python main.py "Brazil" "Argentina" --save
# Creates:
#   output/brazil_vs_argentina.json
#   output/brazil_vs_argentina_dashboard.html
```

Open the `.html` file in any browser — no server needed.

---

## Granite Model IDs (watsonx.ai)

| Model | model_id |
|---|---|
| Granite 13B Instruct v2 | `ibm/granite-13b-instruct-v2` |
| Granite 20B Multilingual | `ibm/granite-20b-multilingual` |
| Granite 34B Code Instruct | `ibm/granite-34b-code-instruct` |

Set `GRANITE_MODEL_ID` in `.env` to your deployed model's ID.

---

## Project Structure

```
football-agent/
├── .env.example               # credential template
├── requirements.txt
├── config.py                  # loads .env, exposes constants
├── orchestrator.py            # multi-agent coordinator
├── main.py                    # CLI entry point
├── dashboard.py               # HTML dashboard generator
├── agents/
│   ├── __init__.py
│   ├── data_collection.py     # Agent 1: data retrieval
│   ├── performance_analysis.py # Agent 2: scoring & comparison
│   ├── prediction.py          # Agent 3: Granite prediction call
│   └── insight_generation.py # Agent 4: plain-English explanation
└── output/                    # created on first --save run
    ├── *.json
    └── *_dashboard.html
```

---

## Build Order (Incremental)

| Phase | What to run | What it tests |
|---|---|---|
| 1 | `python main.py` | Full pipeline with fallback data |
| 2 | Add `WATSONX_API_KEY` + `WATSONX_PROJECT_ID` to `.env`, re-run | Live Granite predictions |
| 3 | Add `RAPIDAPI_KEY` to `.env`, re-run | Live football data |
| 4 | `python main.py "Spain" "Germany" --save` | HTML dashboard output |
| 5 | Open `output/*_dashboard.html` in browser | Visual dashboard |

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `WATSONX_API_KEY` | ✅ | IBM Cloud API key |
| `WATSONX_PROJECT_ID` | ✅ | watsonx.ai Project ID |
| `WATSONX_URL` | optional | Default: `https://us-south.ml.cloud.ibm.com` |
| `GRANITE_MODEL_ID` | optional | Default: `ibm/granite-13b-instruct-v2` |
| `RAPIDAPI_KEY` | optional | API-Football key (fallback data used if blank) |
