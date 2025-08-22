from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from bson import ObjectId
from datetime import datetime
import pytz

from .server_db import db

router = APIRouter(prefix="/memos", tags=["Memos"])
KST = pytz.timezone('Asia/Seoul')

class MemoData(BaseModel): contents: str

@router.get("/{user_id}", response_model=MemoData)
def get_memo_by_user(user_id: str):
    try: user_obj_id = ObjectId(user_id)
    except Exception: raise HTTPException(status_code=400, detail="Invalid user ID format")
    memo = db.memo.find_one({"user_id": user_obj_id}, sort=[("created_at", -1)])
    if memo: return {"contents": memo["contents"]}
    return {"contents": ""}

@router.post("/{user_id}")
def update_memo(user_id: str, data: MemoData):
    try: user_obj_id = ObjectId(user_id)
    except Exception: raise HTTPException(status_code=400, detail="Invalid user ID format")
    db.memo.update_one( {"user_id": user_obj_id}, {"$set": {"contents": data.contents, "created_at": datetime.now(KST)}}, upsert=True )
    return {"status": "success", "message": "Memo updated"}