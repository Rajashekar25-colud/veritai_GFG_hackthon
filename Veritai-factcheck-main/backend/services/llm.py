import os
import json
import base64
import typing
import re
import io
from groq import Groq
from dotenv import load_dotenv
from PIL import Image, ImageFilter, ImageStat

load_dotenv()

# Initialize Groq client
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
TEXT_MODELS = [
    os.getenv("GROQ_TEXT_MODEL", "").strip(),
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
]
VISION_MODELS = [
    os.getenv("GROQ_VISION_MODEL", "").strip(),
    "llama-3.2-90b-vision-preview",
    "llama-3.2-11b-vision-preview",
]

def _discover_vision_models() -> list[str]:
    """Discover likely image-capable models available to this API key."""
    try:
        models = get_client().models.list()
        ids = [getattr(m, "id", "") for m in getattr(models, "data", [])]
        ids = [m for m in ids if m]

        # Prefer models that are likely image-capable.
        preferred = []
        fallback = []
        for model_id in ids:
            low = model_id.lower()
            if "vision" in low or "vl" in low or "llava" in low:
                preferred.append(model_id)
            elif "llama-4" in low:
                # Some Llama-4 variants are multimodal depending on deployment.
                fallback.append(model_id)

        # Preserve order and uniqueness.
        out = []
        for m in preferred + fallback:
            if m not in out:
                out.append(m)
        return out
    except Exception as e:
        print(f"Could not discover vision models: {e}")
        return []

def _discover_text_models() -> list[str]:
    """Discover likely text models available to this API key."""
    try:
        models = get_client().models.list()
        ids = [getattr(m, "id", "") for m in getattr(models, "data", [])]
        ids = [m for m in ids if m]

        out = []
        for model_id in ids:
            low = model_id.lower()
            # Keep likely chat/text models and skip obvious image-first labels.
            if "vision" in low or "llava" in low or "vl" in low:
                continue
            if model_id not in out:
                out.append(model_id)
        return out
    except Exception as e:
        print(f"Could not discover text models: {e}")
        return []

def _text_chat_completion(messages: list[dict], temperature: float, max_tokens: int):
    """Call Groq chat completion with text model fallback."""
    client = get_client()
    last_error = None

    candidate_models = []
    for model_name in [m for m in TEXT_MODELS if m] + _discover_text_models():
        if model_name not in candidate_models:
            candidate_models.append(model_name)

    for model_name in candidate_models:
        try:
            return client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as e:
            last_error = e
            print(f"Text model '{model_name}' failed: {e}")
            continue

    raise RuntimeError(
        f"No available text model could process the request. Tried: {', '.join(candidate_models[:8]) or 'none'}. Last error: {last_error}"
    )

def _parse_json_payload(content: str):
    """Parse JSON from raw model output, including fenced blocks."""
    if not content:
        raise ValueError("Empty model response")

    # 1) Try direct parse first.
    try:
        return json.loads(content)
    except Exception:
        pass

    # 2) Try fenced code block body.
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content, re.IGNORECASE)
    if fenced:
        try:
            return json.loads(fenced.group(1).strip())
        except Exception:
            pass

    # 3) Try first JSON object or array span.
    obj_match = re.search(r"\{[\s\S]*\}", content)
    arr_match = re.search(r"\[[\s\S]*\]", content)
    candidates = []
    if obj_match:
        candidates.append(obj_match.group(0))
    if arr_match:
        candidates.append(arr_match.group(0))

    for candidate in candidates:
        try:
            return json.loads(candidate)
        except Exception:
            continue

    raise ValueError("Could not parse JSON from model output")

def _coerce_deepfake_payload(content: str) -> dict:
    """Best-effort normalization for vision model output, mapping to required fields."""
    print(f"[DEEPFAKE] Raw response: {content[:200]}...")  # Debug logging
    try:
        parsed = _parse_json_payload(content)
        if isinstance(parsed, dict):
            # Normalize field names from whatever model returns
            result = {
                "verdict": parsed.get("verdict", "inconclusive").lower(),
                "verdict_label": parsed.get("verdict_label", parsed.get("verdict", "Inconclusive")),
                "gan_artifact_score": int(parsed.get("gan_artifact_score", parsed.get("deepfake_probability", 50))),
                "face_manipulation_probability": int(parsed.get("face_manipulation_probability", 0)),
                "ai_generation_probability": int(parsed.get("ai_generation_probability", parsed.get("deepfake_probability", 50))),
                "image_type": parsed.get("image_type", "unknown"),
                "key_evidence": parsed.get("key_evidence", parsed.get("indicators", [])),
                "reasoning": parsed.get("reasoning", "Analysis completed."),
            }
            print(f"[DEEPFAKE] Normalized: {result}")
            return result
    except Exception as e:
        print(f"[DEEPFAKE] Parse error: {e}")

    text = (content or "").strip()
    low = text.lower()
    verdict = "inconclusive"
    ai_prob = 50
    gan_score = 50
    face_prob = 0
    verdict_label = "Inconclusive"
    
    if "authentic" in low and "deepfake" not in low:
        verdict = "authentic"
        verdict_label = "Likely Authentic"
        ai_prob = 15
        gan_score = 10
        face_prob = 5
    elif "deepfake" in low or "manipulat" in low:
        verdict = "ai_generated"
        verdict_label = "Likely Deepfake"
        ai_prob = 85
        gan_score = 75
        face_prob = 70
    elif "ai-generated" in low or "ai generated" in low or "ai generation" in low:
        verdict = "ai_generated"
        verdict_label = "Likely AI-Generated"
        ai_prob = 80
        gan_score = 70
        face_prob = 0

    return {
        "verdict": verdict,
        "verdict_label": verdict_label,
        "gan_artifact_score": gan_score,
        "face_manipulation_probability": face_prob,
        "ai_generation_probability": ai_prob,
        "image_type": "unknown",
        "key_evidence": [],
        "reasoning": text[:700] or "Vision model returned non-JSON output.",
    }

def _local_image_forensics(image_bytes: bytes) -> dict:
    """Local fallback analysis so deepfake endpoint remains functional."""
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        gray = img.convert("L")
        stat = ImageStat.Stat(gray)
        mean_luma = stat.mean[0]
        luma_std = stat.stddev[0]

        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_stat = ImageStat.Stat(edges)
        edge_mean = edge_stat.mean[0]

        # Heuristic only: higher confidence when texture/edge patterns are unusual.
        ai_prob = int(min(100, max(0, (edge_mean * 1.2) + (abs(128 - mean_luma) * 0.15) + (luma_std * 0.25))))
        gan_score = int(min(100, max(0, edge_mean * 1.5)))
        face_prob = int(min(100, max(0, (abs(128 - mean_luma) * 0.2))))
        
        if ai_prob < 35:
            verdict = "authentic"
            verdict_label = "Likely Authentic"
        elif ai_prob < 65:
            verdict = "suspicious"
            verdict_label = "Suspicious"
        else:
            verdict = "ai_generated"
            verdict_label = "Likely AI-Generated"

        evidence = []
        if edge_mean > 55:
            evidence.append("High edge density may indicate synthetic sharpening or compositing")
        if luma_std < 25:
            evidence.append("Low luminance variation can appear in generated or heavily edited images")
        if mean_luma < 80 or mean_luma > 200:
            evidence.append("Unusual brightness distribution detected")
        if not evidence:
            evidence.append("No strong local forensic anomaly detected")

        return {
            "verdict": verdict,
            "verdict_label": verdict_label,
            "gan_artifact_score": gan_score,
            "face_manipulation_probability": face_prob,
            "ai_generation_probability": ai_prob,
            "image_type": "analyzed_image",
            "key_evidence": evidence,
            "reasoning": "Local forensic fallback used because no accessible Groq vision model was available. Analysis based on edge density, luminance patterns, and texture analysis.",
        }
    except Exception as e:
        return {
            "verdict": "inconclusive",
            "verdict_label": "Analysis Unavailable",
            "gan_artifact_score": 0,
            "face_manipulation_probability": 0,
            "ai_generation_probability": 50,
            "image_type": "unknown",
            "key_evidence": [],
            "reasoning": f"Local forensic analysis failed: {str(e)}",
        }

def get_client():
    """Get Groq client instance."""
    return Groq(api_key=GROQ_API_KEY)

async def extract_claims(text: str) -> list[dict]:
    """Extract verifiable claims from text using LLM."""
    if not GROQ_API_KEY:
        return []
    
    prompt = f"""Extract all verifiable factual claims from the following text. 
Return a JSON array where each claim has "text" and "source_context" fields.
Only include claims that can be verified (not opinions or subjective statements).

Text:
{text[:3000]}

Output ONLY valid JSON array, example:
[
  {{"text": "Paris is the capital of France", "source_context": "first sentence"}},
  {{"text": "The Earth orbits the Sun", "source_context": "mentioned in paragraph 2"}}
]"""

    try:
        response = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=1000,
        )
        content = response.choices[0].message.content
        claims = _parse_json_payload(content)
        return claims if isinstance(claims, list) else []
    except Exception as e:
        print(f"Error extracting claims: {e}")
        return []

async def verify_claim(claim_text: str, evidence: list[dict]) -> dict:
    """Verify a claim against evidence using LLM."""
    if not GROQ_API_KEY:
        return {
            "verdict": "unverifiable",
            "confidence": 0,
            "reasoning": "No API key configured",
            "correct_answer": "",
            "has_conflict": False,
            "conflict_note": "",
            "categories": []
        }
    
    evidence_str = "\n".join([f"- {e.get('title', '')}: {e.get('snippet', '')[:200]}" for e in evidence[:3]])
    
    prompt = f"""Verify this claim based on the provided evidence:

Claim: {claim_text}

Evidence:
{evidence_str if evidence_str else "No evidence found"}

Rules:
- Use only the provided evidence snippets and their source quality.
- If evidence clearly supports the claim, verdict must be "True".
- If evidence clearly contradicts the claim, verdict must be "False".
- Use "Partially True" only when the claim has mixed correctness.
- Use "Unverifiable" only if evidence is missing or insufficient.
- If verdict is False or Unverifiable, provide a short factual correction in "correct_answer".

Output ONLY valid JSON:
{{
  "verdict": "True | False | Partially True | Unverifiable",
  "confidence": 0-100,
    "reasoning": "Brief explanation tied to evidence",
    "correct_answer": "Short real factual statement or correction",
  "has_conflict": true/false,
  "conflict_note": "Any conflicting information found",
  "categories": ["category1", "category2"]
}}"""

    try:
        response = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500,
        )
        content = response.choices[0].message.content
        result = _parse_json_payload(content)
        parsed = result if isinstance(result, dict) else {
            "verdict": "unverifiable",
            "confidence": 0,
            "reasoning": "Model returned non-object response",
            "correct_answer": "",
            "has_conflict": False,
            "conflict_note": "",
            "categories": []
        }

        verdict = str(parsed.get("verdict", "unverifiable")).lower()
        if verdict in ["false", "unverifiable"] and not str(parsed.get("correct_answer", "")).strip():
            parsed["correct_answer"] = "Insufficient reliable evidence from retrieved sources to confirm this claim."
        if verdict == "true" and not str(parsed.get("correct_answer", "")).strip():
            parsed["correct_answer"] = claim_text
        return parsed
    except Exception as e:
        print(f"Error verifying claim: {e}")
        return {
            "verdict": "unverifiable",
            "confidence": 0,
            "reasoning": f"Verification failed: {str(e)}",
            "correct_answer": "",
            "has_conflict": False,
            "conflict_note": "",
            "categories": []
        }

async def generate_search_query(claim: str) -> str:
    """Generate an optimized search query from a claim."""
    if not GROQ_API_KEY:
        return claim
    
    prompt = f"""Convert this claim into a concise, effective search query (max 8 words):
Claim: {claim}

Output ONLY the search query, nothing else."""

    try:
        response = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=50,
        )
        query = response.choices[0].message.content.strip()
        return query if query else claim
    except Exception as e:
        print(f"Error generating search query: {e}")
        return claim

async def generate_chat_followup(question: str, context: str) -> str:
    """Generate a follow-up response in the verification chat."""
    if not GROQ_API_KEY:
        return "Unable to generate response"
    
    prompt = f"""Based on the context, answer this question in 1-2 sentences:

Context: {context[:1000]}

Question: {question}

Answer concisely:"""

    try:
        response = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=200,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error generating followup: {e}")
        return f"Unable to generate response: {str(e)}"

async def compare_texts(text1: str, text2: str) -> dict:
    """Compare two texts for factual consistency."""
    if not GROQ_API_KEY:
        return {
            "verdict": "inconclusive",
            "verdict_label": "Unable to Compare",
            "similarity_score": 0,
            "text1_summary": text1[:100],
            "text2_summary": text2[:100],
            "agreements": [],
            "contradictions": [],
            "overall_analysis": "API key not configured"
        }
    
    prompt = f"""Compare these two texts for factual consistency.

Text 1:
{text1[:2000]}

Text 2:
{text2[:2000]}

Return ONLY valid JSON with no markdown fences.
Use EXACTLY these field names: verdict, verdict_label, similarity_score, text1_summary, text2_summary, agreements, contradictions, overall_analysis.
Each contradiction must have fields: text1_claim, text2_claim, explanation.

Output:
{{
  "verdict": "consistent" or "inconsistent" or "partially_consistent",
  "verdict_label": "human readable string",
  "similarity_score": 0-100,
  "text1_summary": "brief summary of source A",
  "text2_summary": "brief summary of source B",
  "agreements": ["point 1", "point 2"],
  "contradictions": [
    {{
      "text1_claim": "what source A says",
      "text2_claim": "what source B says",
      "explanation": "why these contradict"
    }}
  ],
  "overall_analysis": "2-3 sentence assessment"
}}"""

    try:
        response = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=800,
        )
        content = response.choices[0].message.content
        result = _parse_json_payload(content)
        
        # FIX 2: Debug logging
        print(f"[DEBUG compare result]: {result}")
        
        # Ensure all required fields exist
        if isinstance(result, dict):
            result.setdefault("verdict", "inconclusive")
            result.setdefault("verdict_label", "Analysis Complete")
            result.setdefault("similarity_score", 50)
            result.setdefault("text1_summary", text1[:100])
            result.setdefault("text2_summary", text2[:100])
            result.setdefault("agreements", [])
            result.setdefault("contradictions", [])
            result.setdefault("overall_analysis", "Comparison completed")
            return result
        else:
            return {
                "verdict": "inconclusive",
                "verdict_label": "Parsing Error",
                "similarity_score": 0,
                "text1_summary": text1[:100],
                "text2_summary": text2[:100],
                "agreements": [],
                "contradictions": [],
                "overall_analysis": "Model returned non-object response"
            }
    except Exception as e:
        print(f"[ERROR compare]: {e}")
        return {
            "verdict": "error",
            "verdict_label": "Comparison Failed",
            "similarity_score": 0,
            "text1_summary": text1[:100],
            "text2_summary": text2[:100],
            "agreements": [],
            "contradictions": [],
            "overall_analysis": f"Error: {str(e)}"
        }

async def analyze_image_deepfake(image_bytes: bytes, mime_type: str) -> dict:
    """Analyze image for deepfake/manipulation indicators using vision model."""
    if not GROQ_API_KEY:
        return {
            "verdict": "inconclusive",
            "verdict_label": "Analysis Unavailable",
            "gan_artifact_score": 0,
            "face_manipulation_probability": 0,
            "ai_generation_probability": 50,
            "image_type": "unknown",
            "key_evidence": [],
            "reasoning": "No API key configured",
        }
    
    # Encode image to base64
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")
    
    prompt = """Analyze this image for signs of deepfakes, AI generation, or facial manipulation.
Check for: facial inconsistencies, blending artifacts, unnatural lighting, texture anomalies, and GAN artifacts.

IMPORTANT: You MUST return all fields below, even if you cannot analyze the image. Use default values like 50 for scores and "inconclusive" for verdict when uncertain.

Output ONLY valid JSON (no markdown, no code block):
{
  "verdict": "authentic" or "suspicious" or "ai_generated" or "inconclusive",
  "verdict_label": "Likely Authentic" or "Suspicious" or "Likely AI-Generated" or "Analysis Inconclusive",
  "gan_artifact_score": 0-100,
  "face_manipulation_probability": 0-100,
  "ai_generation_probability": 0-100,
  "image_type": "string describing image type",
  "key_evidence": ["list", "of", "findings"],
  "reasoning": "Detailed explanation of findings"
}"""

    client = get_client()
    last_error = None

    # 1) Try explicit/default candidates, 2) discover account-available candidates.
    candidate_models = []
    for m in [m for m in VISION_MODELS if m] + _discover_vision_models():
        if m not in candidate_models:
            candidate_models.append(m)

    for model_name in candidate_models:
        try:
            print(f"[DEEPFAKE] Trying vision model: {model_name}")
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1,
                max_tokens=600,
            )
            content = response.choices[0].message.content
            result = _coerce_deepfake_payload(content)
            print(f"[DEEPFAKE] Success with {model_name}: {result['verdict']}")
            return result
        except Exception as e:
            last_error = e
            print(f"[DEEPFAKE] Vision model '{model_name}' failed: {e}")
            continue

    # No vision model available, use local forensics
    print(f"[DEEPFAKE] No vision models available, using local forensics fallback")
    fallback = _local_image_forensics(image_bytes)
    fallback["reasoning"] = (
        f"{fallback.get('reasoning', '')} "
        f"No available vision model could process the image for this API key. "
        f"Tried: {', '.join(candidate_models[:6]) or 'none'}. Last error: {last_error}"
    ).strip()
    return fallback

async def detect_ai_text(text: str) -> dict:
    """Analyze text to determine if it's AI-generated using forensic linguistics."""
    sample = typing.cast(typing.Any, text)[:6000]
    
    prompt = f"""You are an expert forensic linguist specializing in detecting AI-generated text vs human writing.
Analyze the text below across three measurable dimensions, then produce a calibrated probability score.

---
DIMENSION 1 — PERPLEXITY (word/phrase predictability):
- AI text = LOW perplexity: word choices are safe, expected, statistically likely
- Human text = HIGH perplexity: surprising word choices, creative detours, unexpected phrasing
- Look for: overuse of transitional phrases ("Furthermore", "It is worth noting", "In conclusion"), 
  hedging language ("it is important to", "one must consider"), and formulaic sentence openers

DIMENSION 2 — BURSTINESS (sentence length variation):
- AI text = LOW burstiness: sentences are uniformly medium-length, rhythmically similar
- Human text = HIGH burstiness: dramatic mix of one-word sentences and long rambling ones,
  fragments, run-ons, sudden tonal shifts
- Look for: whether ALL sentences feel the same length and cadence

DIMENSION 3 — STYLE MARKERS (pattern signatures):
AI-generated text commonly shows:
  - Numbered or bulleted structure even when unprompted
  - Symmetric paragraph lengths
  - Overly balanced argument structure ("On one hand... on the other hand...")
  - Absence of personal anecdote, specific dates, named individuals, real emotion
  - No typos, no contractions, no colloquialisms unless the prompt requested them
  - Generic examples ("for example, a company might..." vs "my former employer did X in 2019")
  - Repetition of key terms across paragraphs (LLMs reinforce their own context)
  - Conclusions that restate the introduction almost verbatim

Human text commonly shows:
  - Idiosyncratic punctuation, em-dashes, ellipses used expressively
  - Mid-thought corrections or qualifiers ("wait, actually—")
  - Specific proper nouns, dates, personal references
  - Emotional register shifts
  - Occasional grammar that breaks style-guide rules for effect

---
SCORE CALIBRATION:
- 0–15:  Almost certainly human. Rich personal voice, idiosyncratic style, high burstiness.
- 16–35: Probably human. Minor AI-like patterns, possibly light editing or non-native speaker.
- 36–55: Ambiguous. Mixed signals — possibly human-drafted then AI-polished, or AI with heavy editing.
- 56–75: Probably AI-generated. Clear pattern signatures, low burstiness, formulaic structure.
- 76–100: Almost certainly AI-generated. Strong convergence across all three dimensions.

IMPORTANT:
- Do NOT mark text as AI just because it is well-written or grammatically correct.
- Do NOT mark text as human just because it is short or informal.
- Short texts (<100 words) are inherently ambiguous — reflect that in a score of 35–65.
- Code, legal text, or technical documentation have naturally low burstiness — adjust accordingly.

---
TEXT TO ANALYZE:
{sample}

---
Output ONLY valid JSON with no markdown fences, no preamble, no trailing text:
{{
  "ai_probability": <integer 0-100>,
  "perplexity_score": <integer 0-100, where 100 = maximally unpredictable/human-like>,
  "burstiness_score": <integer 0-100, where 100 = maximally varied/human-like>,
  "perplexity_label": "Low|Medium|High",
  "verdict": "likely_ai|possibly_ai|likely_human",
  "verdict_label": "Likely AI-Generated|Possibly AI-Generated|Likely Human-Written",
  "reasoning": "2-3 sentences citing the specific patterns that drove your score. Name exact phrases or structural patterns you observed.",
  "top_indicators": [
    "Specific pattern 1 (e.g., 'All 8 sentences begin with a capital subject + verb structure')",
    "Specific pattern 2 (e.g., 'No contractions used despite conversational register')",
    "Specific pattern 3 (e.g., 'Paragraph lengths are 3, 3, 3, 4 sentences — suspiciously uniform')"
  ]
}}"""

    try:
        r = _text_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=800,
        )
        content = r.choices[0].message.content
        print(f"[AI_DETECT] Raw response: {content[:200]}...")
        parsed = _parse_json_payload(content)
        
        if isinstance(parsed, dict):
            # Ensure all required fields exist with proper types
            result = {
                "ai_probability": int(parsed.get("ai_probability", 50)),
                "perplexity_score": int(parsed.get("perplexity_score", 50)),
                "burstiness_score": int(parsed.get("burstiness_score", 50)),
                "perplexity_label": parsed.get("perplexity_label", "Medium"),
                "verdict": parsed.get("verdict", "possibly_ai"),
                "verdict_label": parsed.get("verdict_label", "Possibly AI-Generated"),
                "reasoning": parsed.get("reasoning", "Analysis could not determine conclusively."),
                "top_indicators": parsed.get("top_indicators", []),
            }
            # Clamp scores to 0-100
            for score_field in ["ai_probability", "perplexity_score", "burstiness_score"]:
                result[score_field] = max(0, min(100, result[score_field]))
            print(f"[AI_DETECT] Parsed result: ai_prob={result['ai_probability']}, perp={result['perplexity_score']}, burst={result['burstiness_score']}")
            return result
        raise ValueError("Model returned non-object response")
    except Exception as e:
        print(f"[AI_DETECT] Error: {e}")
        # Return structured fallback with medium confidence
        text_length = len(sample)
        # For very short text, default to ambiguous
        if text_length < 100:
            return {
                "ai_probability": 50,
                "perplexity_score": 50,
                "burstiness_score": 50,
                "perplexity_label": "Medium",
                "verdict": "possibly_ai",
                "verdict_label": "Possibly AI-Generated",
                "reasoning": f"Text is very short ({text_length} chars). Analysis is inherently ambiguous for short samples.",
                "top_indicators": ["Text length < 100 words makes discrimination difficult"]
            }
        return {
            "ai_probability": 50,
            "perplexity_score": 50,
            "burstiness_score": 50,
            "perplexity_label": "Medium",
            "verdict": "possibly_ai",
            "verdict_label": "Possibly AI-Generated",
            "reasoning": f"Analysis encountered an error: {str(e)}",
            "top_indicators": []
        }
