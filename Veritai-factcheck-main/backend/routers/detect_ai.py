from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.llm import detect_ai_text

router = APIRouter(prefix="/detect-ai", tags=["analysis"])

class DetectRequest(BaseModel):
    text: str

@router.post("/text")
async def analyze_text(request: DetectRequest):
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")
    return await detect_ai_text(request.text)
