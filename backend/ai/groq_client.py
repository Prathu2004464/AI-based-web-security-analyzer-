import os
import logging
from groq import Groq
from dotenv import load_dotenv
from ai.model_config import GROQ_MODEL, MAX_TOKENS, TEMPERATURE

load_dotenv()
logger = logging.getLogger(__name__)

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key or groq_api_key == "your_groq_api_key_here":
    logger.warning("GROQ_API_KEY is not set or invalid. AI operations may fail.")
client = Groq(api_key=groq_api_key) if groq_api_key and groq_api_key != "your_groq_api_key_here" else None

def call_llm(prompt: str, system: str = "") -> str:
    if not client:
        return "Error: GROQ_API_KEY not configured properly."
    try:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error calling Groq API: {e}", exc_info=True)
        return f"Error: Failed to process request with AI. Details: {e}"

