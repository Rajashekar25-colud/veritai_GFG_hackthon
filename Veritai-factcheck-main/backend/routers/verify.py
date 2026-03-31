import asyncio, json
from fastapi import APIRouter, Request, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from backend.services.llm import extract_claims, verify_claim, generate_search_query, generate_chat_followup
from backend.services.search import search_web
from backend.services.url_handler import is_url, check_site_safety, scrape_article
from typing import AsyncGenerator, Any, cast
import re

router = APIRouter(prefix="/verify", tags=["Verify"])
VERIFY_SEMAPHORE = asyncio.Semaphore(5)

class VerifyRequest(BaseModel):
    text: str

def _sse(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for", "of", "and", "or", "with",
    "this", "that", "it", "be", "as", "by", "from", "does", "do", "did"
}

def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z0-9]+", (text or "").lower())
    return {w for w in words if len(w) > 2 and w not in _STOPWORDS}

def _is_relevant_source(claim_text: str, source: dict) -> bool:
    claim_toks = _tokens(claim_text)
    if not claim_toks:
        return True
    blob = f"{source.get('title', '')} {source.get('snippet', '')}".lower()
    overlap = sum(1 for t in claim_toks if t in blob)
    # Require at least two claim terms for short claims, else one for very short token sets.
    needed = 1 if len(claim_toks) <= 2 else 2
    return overlap >= needed

def _split_input_claims(text: str) -> list[dict]:
    """Split user input into atomic factual statements."""
    parts = re.split(r"(?:\n+|[.;?!]+)", text or "")
    claims = []
    for p in parts:
        cleaned = re.sub(r"\s+", " ", p).strip(" -\t\r\n")
        if len(cleaned) < 4:
            continue
        claims.append({"text": cleaned, "source_context": "input"})
    return claims

@router.post("/")
async def verify_text(request: VerifyRequest):
    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            input_text = request.text.strip()
            url_safety_result = None
            
            # CHECK FOR URL INPUT
            if is_url(input_text):
                # Step 1: Check site safety
                yield _sse({"type": "step", "step": 1, "status": "running", "msg": "🔍 Checking site safety and verifying URL..."})
                
                # Run safety check in thread pool to avoid blocking
                loop = asyncio.get_event_loop()
                safety_result = await loop.run_in_executor(None, check_site_safety, input_text)
                url_safety_result = safety_result
                
                # Stream safety result to frontend
                yield _sse({"type": "url_safety", "data": safety_result})
                
                # If dangerous, stop here
                if safety_result["risk_level"] in ("high", "dangerous"):
                    msg = f"⚠️ Dangerous site detected ({safety_result['risk_level'].upper()}):\n"
                    msg += "\n".join(f"• {r}" for r in safety_result["risk_reasons"])
                    msg += f"\n\nFact-checking aborted for your safety."
                    yield _sse({"type": "error", "message": msg})
                    return
                
                # If safe/low risk, scrape the article
                yield _sse({"type": "step", "step": 2, "status": "running", "msg": "📄 Extracting article text from URL..."})
                scrape_result = await loop.run_in_executor(None, scrape_article, input_text)
                
                if not scrape_result["success"]:
                    msg = f"Could not fetch URL: {scrape_result['error']}"
                    yield _sse({"type": "error", "message": msg})
                    return
                
                # Use scraped text as the verification input
                input_text = scrape_result["text"]
                yield _sse({"type": "step", "step": 2, "status": "done", "msg": f"Extracted {len(input_text)} characters from article"})
            
            # 1. Extraction
            yield _sse({"type": "step", "step": 3 if url_safety_result else 1, "status": "running", "msg": "Analyzing text & extracting claims..."})
            claims = await extract_claims(input_text)
            fallback_claims = _split_input_claims(input_text.strip())
            
            if not claims:
                text = input_text.strip()
                if not text:
                    result_data = {"summary": {"trust_score":0, "total_claims":0, "true_count":0, "false_count":0, "partial_count":0, "unverifiable_count":0}, "claims": []}
                    if url_safety_result:
                        result_data["url_safety"] = url_safety_result
                    yield _sse({"type": "result", "data": result_data})
                    return

                claims = fallback_claims or [{"text": text, "source_context": "input"}]
                yield _sse({"type": "step", "step": 3 if url_safety_result else 1, "status": "done", "msg": f"Claim extraction fallback applied; verifying {len(claims)} statement(s) from input"})
            elif len(fallback_claims) > 1 and len(claims) == 1:
                # If LLM collapses multi-statement input into one claim, prefer deterministic split.
                claims = fallback_claims
                yield _sse({"type": "step", "step": 3 if url_safety_result else 1, "status": "done", "msg": f"Detected multiple statements; verifying {len(claims)} statements separately"})

            step_num = 4 if url_safety_result else 2
            yield _sse({"type": "step", "step": step_num, "status": "running", "msg": f"Found {len(claims)} verifiable statements, searching for evidence..."})

            # Pre-allocate results for live updates
            verified = []
            stats = {"true": 0, "false": 0, "partial": 0, "unverifiable": 0}
            
            # 2 & 3. Sequential Search & Verify for Live Feedback
            for i, claim in enumerate(cast(Any, claims)):
                yield _sse({"type": "step", "step": step_num, "status": "running", "msg": f"Verifying claim {i+1}/{len(claims)}: {claim['text'][:40]}..."})
                
                # Step 2: Search (Try Optimized Query)
                q = await generate_search_query(claim["text"])
                evidence = await search_web(q, max_results=3)
                evidence = [s for s in evidence if _is_relevant_source(claim["text"], s)]
                
                # Fallbacks if empty
                if not evidence:
                    evidence = await search_web(claim["text"], max_results=3)
                    evidence = [s for s in evidence if _is_relevant_source(claim["text"], s)]
                if not evidence:
                    evidence = await search_web(f"{claim['text']} fact check", max_results=3)
                    evidence = [s for s in evidence if _is_relevant_source(claim["text"], s)]
                if not evidence:
                    evidence = await search_web(f'"{claim["text"]}" science reference', max_results=3)
                    evidence = [s for s in evidence if _is_relevant_source(claim["text"], s)]

                # Step 3: Verify
                async with VERIFY_SEMAPHORE:
                    v = await verify_claim(claim["text"], evidence)
                
                # Process verdict
                verdict_str = str(v.get("verdict", "unverifiable")).lower()
                if "partially" in verdict_str: verdict_str = "partial"
                if verdict_str not in stats: verdict_str = "unverifiable"

                # Binary verdict for clear user-facing true/false output.
                binary_verdict = "true" if verdict_str == "true" else "false"
                
                # FIX: Increment correct stat key based on binary verdict (not just model verdict)
                # This ensures that when UI displays FALSE, the false_count is incremented
                if verdict_str == "partial":
                    stats["partial"] += 1
                elif verdict_str == "unverifiable":
                    stats["unverifiable"] += 1
                else:
                    # For true/false, use binary verdict to ensure consistency
                    if binary_verdict == "true":
                        stats["true"] += 1
                    else:
                        stats["false"] += 1
                
                claim_res = {
                    "id": i + 1,
                    "text": claim["text"],
                    "verdict": binary_verdict,
                    "model_verdict": verdict_str,
                    "confidence": v.get("confidence", 0),
                    "reasoning": v.get("reasoning", "No details provided."),
                    "sources": evidence,
                    "correct_answer": v.get("correct_answer", ""),
                    "real_statement": v.get("correct_answer", claim["text"] if binary_verdict == "true" else ""),
                    "has_conflict": v.get("has_conflict", False),
                    "conflict_note": v.get("conflict_note", ""),
                    "categories": v.get("categories", [])
                }
                verified.append(claim_res)
                
                # Yield partial result to update UI live
                trust_score = int((stats["true"] + stats["partial"]*0.5) / (i + 1) * 100)
                partial_result = {
                    "summary": {
                        "trust_score": trust_score,
                        "total_claims": len(claims),
                        "processed_count": i + 1,
                        "true_count": stats["true"],
                        "false_count": stats["false"],
                        "partial_count": stats["partial"],
                        "unverifiable_count": stats["unverifiable"]
                    },
                    "claims": verified
                }
                if url_safety_result:
                    partial_result["url_safety"] = url_safety_result
                yield _sse({"type": "result", "data": partial_result})

            yield _sse({"type": "step", "step": 3, "status": "done", "msg": "Full verification successful!"})

        except Exception as e:
            import traceback
            traceback.print_exc()
            yield _sse({"type": "error", "message": f"Verification failed: {str(e)}"})

    return StreamingResponse(event_generator(), media_type="text/event-stream")

class FollowUpRequest(BaseModel):
    question: str
    context: str

@router.post("/followup")
async def follow_up(request: FollowUpRequest):
    async def stream_response():
        async for chunk in generate_chat_followup(request.question, request.context):
            yield f"data: {json.dumps({'content': chunk})}\n\n"
    
    return StreamingResponse(stream_response(), media_type="text/event-stream")
