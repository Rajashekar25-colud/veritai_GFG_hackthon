import sys
import os
# Add the project root to sys.path to ensure 'backend' is findable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.routers import auth, verify, detect_ai, detect_deepfake, history, compare
from backend import models
from backend.database import engine
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="VeritAI API", version="2.0.0", description="AI-Powered Fact Verification Engine")

# Custom CORS middleware that always adds headers
@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    # Handle preflight requests
    if request.method == "OPTIONS":
        return JSONResponse(
            content={},
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD",
                "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept",
                "Access-Control-Max-Age": "3600",
            },
        )
    
    response = await call_next(request)
    # Add CORS headers to all responses
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.on_event("startup")
def startup():
    models.Base.metadata.create_all(bind=engine)
    logger.info("Database initialized.")

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global Error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": f"Server Error: {str(exc)}"},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD",
            "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept",
        },
    )

# Standardized Routing: prefix="/api" for all
app.include_router(verify.router,          prefix="/api", tags=["Verify"])
app.include_router(detect_ai.router,       prefix="/api", tags=["AI Detection"])
app.include_router(detect_deepfake.router, prefix="/api", tags=["Deepfake"])
app.include_router(compare.router,         prefix="/api", tags=["Compare"])
app.include_router(auth.router,            prefix="/api", tags=["Auth"])
app.include_router(history.router,         prefix="/api", tags=["History"])

@app.get("/health")
def health():
    return {"status": "ok", "version": "2.0.0"}

@app.get("/favicon.ico")
def favicon():
    """Return a simple favicon"""
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    print("VeritAI Backend starting on http://127.0.0.1:8000")
    # Using workers=1 to prevent spawn issues on Windows during basic runs
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
