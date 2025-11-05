# utils.py
import os
import json
import time
from typing import Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Set OPENAI_API_KEY in environment or .env file.")

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

BASE_INSTRUCTION = """
You are a professional marketing copywriter experienced with MSMEs.
Given Business Type, Offer, and Tone, produce the following output in strict JSON format:

{
  "linkedin": {
    "post": "<LinkedIn post text (max 250 words)>",
    "notes": "<brief notes: target audience / hooks used>"
  },
  "instagram": {
    "caption": "<Instagram caption (<=2200 characters), include 5-12 hashtags separated by spaces>",
    "hashtags": ["#example", "#sale"]
  },
  "email": {
    "subject": "<subject line>",
    "body": "<email body (concise, ~2-4 short paragraphs), include a clear CTA>"
  }
}

Return only the JSON (no additional commentary).
Make text platform-appropriate: LinkedIn → professional/storytelling; Instagram → punchy & short; Email → friendly and conversion-oriented.
Use the Tone parameter. If Offer is a promotion, emphasize urgency/benefit.
"""

def build_prompt(business_type: str, offer: str, tone: str, extra_instructions: str = "") -> str:
    prompt = BASE_INSTRUCTION + "\n\n"
    prompt += f"Business Type: \"{business_type}\"\n"
    prompt += f"Offer: \"{offer}\"\n"
    prompt += f"Tone: \"{tone}\"\n\n"
    if extra_instructions:
        prompt += "Additional: " + extra_instructions + "\n\n"
    prompt += "Return JSON now."
    return prompt


def call_llm(prompt: str, model: str = "gpt-3.5-turbo", max_tokens: int = 800, temperature: float = 0.6):
    """
    Calls OpenAI API safely for demo usage.
    Auto-limits max_tokens to 400 for cost control.
    Retries 3 times with backoff if API fails.
    """
    safe_max_tokens = min(max_tokens, 400)  # limit to 400 tokens for demo safety
    last_error = None

    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=safe_max_tokens,
                temperature=temperature,
            )
            text = resp.choices[0].message.content.strip()
            return {"raw": text, "response_obj": resp}

        except Exception as e:
            last_error = str(e)
            print(f"Attempt {attempt+1} failed: {last_error}")
            time.sleep((attempt + 1) * 2)
            continue

    return {"error": f"Failed after 3 retries — last error: {last_error}"}


def parse_json_safe(raw_text: str) -> Dict[str, Any]:
    try:
        return json.loads(raw_text)
    except Exception:
        try:
            start = raw_text.index("{")
            end = raw_text.rindex("}") + 1
            candidate = raw_text[start:end]
            return json.loads(candidate)
        except Exception as e:
            return {"_raw": raw_text, "_error": str(e)}
