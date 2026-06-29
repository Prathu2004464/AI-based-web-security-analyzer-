import json
import logging
from ai.prompts import ANALYZE_PROMPT
from ai.groq_client import call_llm

logger = logging.getLogger(__name__)

def analyze(raw_results: dict) -> list:
    """Analyze raw scanner results using LLM to normalize and summarize vulnerabilities"""
    if not raw_results:
        return []
        
    prompt = ANALYZE_PROMPT.format(raw_results=json.dumps(raw_results))
    response = call_llm(prompt)
    
    if response.startswith("Error"):
        return [{
            "title": "LLM Analysis Failed",
            "severity": "Info",
            "description": f"Raw results obtained but could not be analyzed by LLM. The raw tool results have keys: {list(raw_results.keys())}",
            "recommendation": "Check backend GROQ_API_KEY integration.",
            "source": "System"
        }]

    # Clean the response string from markdown
    clean = response.strip()
    if clean.startswith("```json"):
        clean = clean[7:]
    elif clean.startswith("```"):
        clean = clean[3:]
    if clean.endswith("```"):
        clean = clean[:-3]
    clean = clean.strip()
    
    try:
        return json.loads(clean)
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse LLM analysis: {clean[:200]}\nError: {e}")
        return [{
            "title": "Failed to Parse LLM Analysis",
            "severity": "Info",
            "description": f"The LLM returned malformed JSON: {clean[:100]}...",
            "recommendation": "Review the LLM prompt.",
            "source": "System"
        }]

