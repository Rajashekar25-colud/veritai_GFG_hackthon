from fastapi import APIRouter
from pydantic import BaseModel
from backend.services.llm import compare_texts

router = APIRouter()


class CompareRequest(BaseModel):
    text1: str
    text2: str


@router.post("/compare")
async def compare(req: CompareRequest):
    try:
        if not req.text1.strip() or not req.text2.strip():
            return {
                "error": "Both texts are required",
                "verdict": "error",
                "verdict_label": "Missing Input",
                "similarity_score": 0,
                "text1_summary": "",
                "text2_summary": "",
                "agreements": [],
                "contradictions": [],
                "overall_analysis": "Both text1 and text2 are required"
            }
        
        result = await compare_texts(req.text1, req.text2)
        # FIX 2: Debug logging
        print(f"[DEBUG compare result]: {result}")
        return result
    except Exception as e:
        print(f"[ERROR compare]: {e}")
        return {
            "error": str(e),
            "verdict": "error",
            "verdict_label": "Comparison Failed",
            "similarity_score": 0,
            "text1_summary": req.text1[:100] if req.text1 else "",
            "text2_summary": req.text2[:100] if req.text2 else "",
            "agreements": [],
            "contradictions": [],
            "overall_analysis": f"Error: {str(e)}"
        }
