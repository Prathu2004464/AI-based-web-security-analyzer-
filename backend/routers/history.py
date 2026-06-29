from fastapi import APIRouter
from db.database import db

router = APIRouter()

@router.get("/")
async def get_history():
    cursor = db.scans.find({}, {"_id": 0}).sort("timestamp", -1).limit(20)
    scans = await cursor.to_list(length=20)
    return scans
