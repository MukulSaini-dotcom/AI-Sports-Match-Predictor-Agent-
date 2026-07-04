"""
config.py – Centralised settings loaded from .env
"""
import os
from dotenv import load_dotenv

load_dotenv()

WATSONX_API_KEY    = os.environ["WATSONX_API_KEY"]
WATSONX_PROJECT_ID = os.environ["WATSONX_PROJECT_ID"]
WATSONX_URL        = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
GRANITE_MODEL_ID   = os.getenv("GRANITE_MODEL_ID", "ibm/granite-13b-instruct-v2")
