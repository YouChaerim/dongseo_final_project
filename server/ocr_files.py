# server/ocr_files.py
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List
from bson import ObjectId
from datetime import datetime
import pytz

from .server_db import db

router = APIRouter(prefix="/ocr-files", tags=["OCR Files"])
KST = pytz.timezone('Asia/Seoul')

@router.post("/{user_id}")
def save_ocr_file(
    user_id: str,
    summary: str = Form(...),
    file: UploadFile = File(...)
):
    """PDF 파일과 요약 내용을 DB에 저장합니다."""
    try:
        user_obj_id = ObjectId(user_id)
        file_data = file.file.read()
        
        document = {
            "user_id": user_obj_id,
            "file_name": file.filename,
            "summary": summary,
            "created_at": datetime.now(KST),
            "file_data": file_data
        }
        
        result = db.writin_ocr.insert_one(document)
        return {"status": "success", "inserted_id": str(result.inserted_id)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File could not be saved: {e}")

@router.get("/{user_id}")
def get_user_ocr_files(user_id: str):
    """사용자가 저장한 모든 파일 목록을 가져옵니다."""
    try:
        user_obj_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
        
    files_cursor = db.writin_ocr.find(
        {"user_id": user_obj_id},
        {"file_data": 0} 
    ).sort("created_at", -1)
    
    result = []
    for doc in files_cursor:
        doc["_id"] = str(doc["_id"])
        doc["user_id"] = str(doc["user_id"])
        result.append(doc)
    return result