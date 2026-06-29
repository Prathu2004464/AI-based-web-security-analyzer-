import json
from db.database import db
from ai.groq_client import call_llm
from ai.prompts import CHAT_SYSTEM_PROMPT

async def handle_chat(scan_id: str, question: str) -> str:
    report = await db.reports.find_one({"scan_id": scan_id})
    if not report:
        return "No scan report found for this ID."
        
    context = (
        f"Scan target: {report.get('target', 'unknown')}\n"
        f"Vulnerabilities: {json.dumps(report.get('vulnerabilities', []))}"
    )
    prompt = f"Context:\n{context}\n\nQuestion: {question}"
    
    return call_llm(prompt, system=CHAT_SYSTEM_PROMPT)
