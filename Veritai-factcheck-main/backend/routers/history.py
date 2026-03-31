from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import models
from pydantic import BaseModel
from typing import List
import json

router = APIRouter(prefix="/history", tags=["history"])

class HistoryItem(BaseModel):
    id: int
    mode: str
    query: str
    results: str
    timestamp: str

@router.get("/{user_id}", response_model=List[HistoryItem])
async def get_history(user_id: int, db: Session = Depends(get_db)):
    items = db.query(models.History).filter(models.History.user_id == user_id).order_by(models.History.timestamp.desc()).all()
    return [{
        "id": item.id,
        "mode": item.mode,
        "query": item.query,
        "results": item.results,
        "timestamp": item.timestamp.isoformat()
    } for item in items]

@router.post("/{user_id}")
async def save_history(user_id: int, data: dict, db: Session = Depends(get_db)):
    new_item = models.History(
        user_id=user_id,
        mode=data.get("mode"),
        query=data.get("query"),
        results=json.dumps(data.get("results"))
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return {"id": new_item.id}

@router.delete("/{id}")
async def delete_history(id: int, db: Session = Depends(get_db)):
    item = db.query(models.History).filter(models.History.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(item)
    db.commit()
    return {"status": "ok"}
