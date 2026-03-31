# VeritAI - AI-Powered Fact-Checking System

VeritAI is a high-performance, real-time fact-checking and AI detection platform built for the GenAI era. It uses Groq-powered LLMs and live web search to verify claims, detect deepfakes, and analyze AI-generated content.

## Features
- **Fact-Checking Pipeline**: Extract claims from text/URLs, search the web with DuckDuckGo, and verify against evidence in real-time via SSE.
- **AI Text Detection**: High-accuracy analysis of text for AI generation signals (perplexity, burstiness).
- **Deepfake Image Detection**: Vision-based analysis of images to detect GAN artifacts and facial manipulation.
- **Article Comparison**: Side-by-side factual consistency comparison between two sources.

## Tech Stack
- **Backend**: Python, FastAPI, Groq SDK, BeautifulSoup4, DuckDuckGo Search.
- **Frontend**: React + Vite, SSE, modern UI.

## Setup Instructions

### 1. Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   ```
   ```bash
   # Windows CMD
   .venv\Scripts\activate.bat
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables in `.env`:
   - `GROQ_API_KEY` (required for LLM features)
   - `GROQ_TEXT_MODEL` (optional override)
   - `GROQ_VISION_MODEL` (optional override)
   - `TAVILY_API_KEY` (optional, improves web search quality)
5. Run the server:
   ```bash
   uvicorn main:app --reload --reload-exclude "*.venv/*" --port 8000
   ```

### 2. Frontend Setup (React)
1. Open a new terminal and navigate to `frontend-react`:
   ```bash
   cd frontend-react
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the dev server:
   ```bash
   npm run dev
   ```
4. Open:
   - `http://localhost:5173`

Note:
- Frontend API calls use `/api` through Vite proxy to backend `http://localhost:8000`.

## How to Test
1. **Register/Login**:
   - Register with email, password, full name.
   - Login with same credentials.
2. **Fact Check**:
   - Try: `sun rises in east` (expected: likely true)
   - Try: `sun rise in north` (expected: false/unverifiable with correction)
3. **AI Detect**:
   - Paste a paragraph and inspect AI probability + indicators.
4. **Deepfake**:
   - Upload an image and review GAN/manipulation analysis.
5. **Compare**:
   - Paste two statements and inspect factual consistency output.

## API Endpoints (Core)
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/verify/` (SSE stream)
- `POST /api/detect-ai/text`
- `POST /api/detect-deepfake/analyze`
- `POST /api/compare`
- `GET /health`
