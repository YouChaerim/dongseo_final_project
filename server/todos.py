# server/todos.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from bson import ObjectId
from datetime import datetime, time
import pytz

from .server_db import db

router = APIRouter(prefix="/todos", tags=["Todos"])
KST = pytz.timezone('Asia/Seoul')

class TodoItem(BaseModel): id: str; contents: str; complete: bool
class TodoCreateItem(BaseModel): text: str
class TodoListUpdate(BaseModel): todo_items: List[TodoCreateItem]

def serialize_todo(todo):
    return { "id": str(todo["_id"]), "contents": todo["contents"], "complete": todo["complete"] }

@router.get("/{user_id}", response_model=List[TodoItem])
def get_todos_by_user(user_id: str):
    try: user_obj_id = ObjectId(user_id)
    except Exception: raise HTTPException(status_code=400, detail="Invalid user ID format")
    today_kst = datetime.now(KST).date()
    start_of_day = KST.localize(datetime.combine(today_kst, time.min))
    end_of_day = KST.localize(datetime.combine(today_kst, time.max))
    query = { "user_id": user_obj_id, "todo_date": { "$gte": start_of_day, "$lte": end_of_day } }
    todos_cursor = db.todo.find(query)
    return [serialize_todo(todo) for todo in todos_cursor]

@router.put("/toggle/{user_id}/{todo_id}")
def toggle_todo_status(user_id: str, todo_id: str):
    try:
        user_obj_id = ObjectId(user_id)
        todo_obj_id = ObjectId(todo_id)
    except Exception: raise HTTPException(status_code=400, detail="Invalid ID format")
    todo = db.todo.find_one({"_id": todo_obj_id, "user_id": user_obj_id})
    if not todo: raise HTTPException(status_code=404, detail="Todo not found")
    new_status = not todo.get("complete", False)
    result = db.todo.update_one({"_id": todo_obj_id}, {"$set": {"complete": new_status}})
    if result.modified_count > 0: return {"status": "success"}
    raise HTTPException(status_code=500, detail="Failed to update")

@router.post("/{user_id}")
def update_todo_list(user_id: str, data: TodoListUpdate):
    """[수정] 사용자의 할 일 목록을 업데이트할 때, 기존 완료 상태를 유지합니다."""
    try:
        user_obj_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    today_kst = datetime.now(KST).date()
    start_of_day = KST.localize(datetime.combine(today_kst, time.min))
    end_of_day = KST.localize(datetime.combine(today_kst, time.max))

    # 1. 기존 할 일들의 완료 상태를 미리 불러와 기억해둡니다. (텍스트 -> 완료여부)
    existing_todos_status = {}
    query = { "user_id": user_obj_id, "todo_date": { "$gte": start_of_day, "$lte": end_of_day } }
    for todo in db.todo.find(query):
        existing_todos_status[todo["contents"]] = todo["complete"]

    # 2. 오늘 날짜의 기존 할 일을 모두 삭제합니다.
    db.todo.delete_many(query)
    
    # 3. 새로운 할 일 목록을 만들 때, 기억해둔 완료 상태를 반영합니다.
    if data.todo_items:
        todo_docs = []
        for item in data.todo_items:
            # 기억해둔 상태가 있으면 그 값을 사용하고, 없으면 (새 항목이면) False를 사용
            is_complete = existing_todos_status.get(item.text, False)
            
            todo_docs.append({
                "user_id": user_obj_id,
                "contents": item.text,
                "complete": is_complete,
                "todo_date": datetime.now(KST)
            })
        
        if todo_docs:
            db.todo.insert_many(todo_docs)
        
    return {"status": "success", "message": "Todo list updated while preserving status"}