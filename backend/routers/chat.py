from fastapi import APIRouter
from pydantic import BaseModel
from db.database import db
from ai.chat_handler import handle_chat
from schemas.scan_schema import create_chat_log_doc

router = APIRouter()

class ChatRequest(BaseModel):
    question: str

@router.post("/{scan_id}")
async def chat_with_report(scan_id: str, req: ChatRequest):
    answer = await handle_chat(scan_id, req.question)
    doc = create_chat_log_doc(scan_id, req.question, answer)
    await db.chat_logs.insert_one(doc)
    return {"answer": answer}
