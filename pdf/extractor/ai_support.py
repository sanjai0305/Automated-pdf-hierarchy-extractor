import os
import json
from dotenv import load_dotenv
from google import generativeai as genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-1.5-pro")

def ai_classify_heading(text: str):
    prompt = f"""
    You are a document structure analyzer.

    For this text:
    "{text}"

    Respond ONLY as JSON:
    {{
        "is_heading": true/false,
        "level": 1/2/3/4 or null
    }}
    """
    try:
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception:
        return {"is_heading": False, "level": None}

def ai_summarize(text: str):
    prompt = f"Summarize this in 3 bullets:\n\n{text}"
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception:
        return ""
