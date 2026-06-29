import uuid
import asyncio
from fastapi import APIRouter
from db.database import db
from models.scan_model import ScanRequest
from schemas.scan_schema import create_scan_doc
from scanners.scanner_manager import run_all

router = APIRouter()

@router.post("/")
async def start_scan(request: ScanRequest):
    scan_id = str(uuid.uuid4())
    doc = create_scan_doc(scan_id, request.target)
    
    await db.scans.insert_one(doc)
    
    # Start scan asynchronously in background
    asyncio.create_task(run_all(request.target, scan_id))
    
    return {"scan_id": scan_id}
