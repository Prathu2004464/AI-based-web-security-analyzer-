from fastapi import APIRouter, HTTPException
from db.database import db

router = APIRouter()

@router.get("/{scan_id}")
async def get_report(scan_id: str):
    report = await db.reports.find_one({"scan_id": scan_id}, {"_id": 0})
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
