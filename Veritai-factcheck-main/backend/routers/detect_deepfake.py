import io
from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image
from backend.services.detect_ai import analyze_image_deepfake

router = APIRouter(prefix="/detect-deepfake")

MAX_SIZE = (800, 800)

@router.post("/analyze")
async def detect_deepfake(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")

    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Empty file uploaded")

    try:
        img = Image.open(io.BytesIO(raw))
        img.thumbnail(MAX_SIZE, Image.LANCZOS)

        if img.mode != "RGB":
            img = img.convert("RGB")

        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        image_bytes = buf.getvalue()

        result = await analyze_image_deepfake(image_bytes, "image/jpeg")
        return result

    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")