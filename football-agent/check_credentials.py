"""
check_credentials.py
--------------------
Run this before main.py to validate your .env credentials.

    python check_credentials.py
"""

import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

api_key    = os.getenv("WATSONX_API_KEY", "")
project_id = os.getenv("WATSONX_PROJECT_ID", "")
model_id   = os.getenv("GRANITE_MODEL_ID", "ibm/granite-13b-instruct-v2")
wx_url     = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

PASS = "  [OK]"
FAIL = "  [FAIL]"

print("\n-- Credential Check ------------------------------------------")

# 1. Key format
print("\n[1] WATSONX_API_KEY")
if not api_key or api_key == "your_ibm_api_key_here":
    print(FAIL + " Still set to placeholder. Edit .env and paste your real key.")
    raise SystemExit(1)
if " " in api_key or "\t" in api_key:
    print(FAIL + " Key contains whitespace - remove spaces/tabs around it in .env")
    raise SystemExit(1)
if len(api_key) < 30:
    print(FAIL + f" Key looks too short ({len(api_key)} chars). Did it get truncated?")
    raise SystemExit(1)
print(PASS + f" Format OK  (length={len(api_key)}, starts={api_key[:6]}...)")

# 2. Project ID format
print("\n[2] WATSONX_PROJECT_ID")
if not project_id or project_id == "your_project_id_here":
    print(FAIL + " Still set to placeholder. Edit .env and paste your real Project ID.")
    raise SystemExit(1)
if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", project_id, re.I):
    print(FAIL + f" '{project_id}' is not a valid UUID.")
    raise SystemExit(1)
print(PASS + f" Format OK  ({project_id})")

# 3. IAM token
print("\n[3] IBM IAM token exchange (live)")
try:
    resp = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20,
    )
except requests.exceptions.ConnectionError:
    print(FAIL + " Could not reach iam.cloud.ibm.com - check internet connection.")
    raise SystemExit(1)

if resp.status_code != 200:
    data = resp.json()
    code = data.get("errorCode", resp.status_code)
    msg  = data.get("errorMessage", resp.text)
    print(FAIL + f" IAM error [{code}]: {msg}")
    raise SystemExit(1)

token = resp.json()["access_token"]
print(PASS + f" IAM token received  (starts={token[:20]}...)")

# 4. watsonx.ai project access
print("\n[4] watsonx.ai project access (live)")
wx_resp = requests.get(
    f"{wx_url}/ml/v1/foundation_model_specs?version=2023-05-29&project_id={project_id}",
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    timeout=20,
)
print(f"     Status: {wx_resp.status_code}")
if wx_resp.status_code == 200:
    print(PASS + " Project accessible on watsonx.ai")
else:
    print(FAIL + f" Response: {wx_resp.text[:500]}")
    if wx_resp.status_code == 403:
        print()
        print("  Most likely causes:")
        print("  a) Watson Machine Learning service is not associated with this project")
        print("     Fix: dataplatform.cloud.ibm.com -> your project -> Manage -> Services")
        print("          Add 'Watson Machine Learning' service instance")
        print()
        print("  b) Your API key belongs to a different IBM Cloud account")
        print("     Fix: Make sure you are logged into the same account that owns the project")
        print()
        print("  c) Wrong region - your project may be in a different region")
        print("     Try changing WATSONX_URL in .env to one of:")
        print("       https://eu-de.ml.cloud.ibm.com   (Frankfurt)")
        print("       https://jp-tok.ml.cloud.ibm.com  (Tokyo)")
        print("       https://au-syd.ml.cloud.ibm.com  (Sydney)")
    raise SystemExit(1)

# 5. Test the actual text generation endpoint with a tiny prompt
print("\n[5] Granite model text generation (live)")
gen_resp = requests.post(
    f"{wx_url}/ml/v1/text/generation?version=2023-05-29",
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    json={
        "model_id": model_id,
        "input": "Say hello in one word.",
        "parameters": {"max_new_tokens": 5},
        "project_id": project_id,
    },
    timeout=30,
)
print(f"     Status: {gen_resp.status_code}")
if gen_resp.status_code == 200:
    reply = gen_resp.json()["results"][0]["generated_text"].strip()
    print(PASS + f" Model responded: '{reply}'")
else:
    print(FAIL + f" Response: {gen_resp.text[:500]}")
    if gen_resp.status_code == 404:
        print(f"\n  Model '{model_id}' not found.")
        print("  Check the exact model ID in your watsonx.ai Prompt Lab.")
        print("  Common IDs:")
        print("    ibm/granite-13b-instruct-v2")
        print("    ibm/granite-3-8b-instruct")
        print("    ibm/granite-3-2b-instruct")
    raise SystemExit(1)

print("\n-- All checks passed -----------------------------------------")
print(f"   Run: python main.py")
print(f"   Model:   {model_id}")
print(f"   Region:  {wx_url}\n")
