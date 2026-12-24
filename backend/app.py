from __future__ import annotations

import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.analysis import analyze_sales, read_sales_dataset

app = FastAPI(title="AI Sales and Revenue Analytics API", version="1.0.1")

origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "https://muskan5298.github.io,http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # Explicitly allow the published GitHub Pages origin even if a Render
    # Blueprint environment value is stale or has not yet synced.
        allow_origin_regex=r"^https://muskan5298\.github\.io$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "sales-revenue-analytics"}


@app.post("/api/sales/analyze")
async def analyze(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="A CSV or Excel filename is required.")

    suffix = file.filename.lower().rsplit(".", 1)[-1] if "." in file.filename else ""
    if suffix not in {"csv", "xlsx", "xls"}:
        raise HTTPException(status_code=400, detail="Upload a CSV, XLSX, or XLS file.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="The upload exceeds the 20 MB limit.")

    try:
        df = read_sales_dataset(content, file.filename)
        result = analyze_sales(df)
    except ImportError as exc:
        raise HTTPException(status_code=500, detail="Excel support is not installed on the server.") from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return result


from pydantic import BaseModel, Field
import httpx


class CampaignBrief(BaseModel):
    brand: str = Field(default="GlowCare", min_length=1, max_length=80)
    product: str = Field(default="Hydrating moisturiser", min_length=1, max_length=120)
    goal: str = Field(default="Launch a new product and build awareness", min_length=5, max_length=300)
    audience: str = Field(default="Young adults with dry or sensitive skin", min_length=5, max_length=240)
    budget: str = Field(default="€1,000", max_length=80)
    duration: str = Field(default="7 days", max_length=60)


@app.get("/api/ai/status")
def ai_status():
    return {
        "configured": bool(os.getenv("GROQ_API_KEY")),
        "provider": "Groq",
        "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    }


@app.post("/api/campaign/generate")
async def generate_campaign(brief: CampaignBrief):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured yet. Add GROQ_API_KEY in your Render service environment variables, then redeploy.",
        )

    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    system_prompt = (
        "You are the senior team of a responsible digital marketing agency. "
        "Create practical, specific, ethical marketing deliverables. "
        "Do not invent market research, competitor facts, performance results, or statistics. "
        "Clearly label assumptions and recommendations. Avoid medical claims or guaranteed skincare results. "
        "Return a polished Markdown report with these exact sections: "
        "1. Executive campaign strategy; 2. Target audience and assumptions; "
        "3. Market research hypotheses to validate; 4. Content Creator: three Instagram captions with hooks and CTAs; "
        "5. SEO Specialist: ten keywords, one meta title and one meta description; "
        "6. Campaign Builder: seven-day channel schedule; 7. Performance Analyst: five KPIs with measurement method; "
        "8. Technical Auditor: risk, claims and accessibility checklist; 9. Chief of Staff: priorities and next actions. "
        "Make it presentation-ready and concise."
    )
    user_prompt = (
        f"Brand: {brief.brand}\nProduct: {brief.product}\nCampaign goal: {brief.goal}\n"
        f"Audience: {brief.audience}\nIndicative budget: {brief.budget}\nDuration: {brief.duration}\n"
        "Create the complete campaign pack. State that audience and market insights are hypotheses until validated."
    )

    try:
        async with httpx.AsyncClient(timeout=75.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "temperature": 0.6,
                    "max_tokens": 2800,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
        if response.status_code >= 400:
            detail = "The AI provider rejected the request. Check the API key and configured model."
            try:
                provider_error = response.json().get("error", {}).get("message")
                if provider_error:
                    detail = str(provider_error)[:500]
            except ValueError:
                pass
            raise HTTPException(status_code=502, detail=detail)
        payload = response.json()
        generated = payload["choices"][0]["message"]["content"]
        if not generated:
            raise ValueError("The AI provider returned an empty response.")
        return {
            "brand": brief.brand,
            "product": brief.product,
            "model": model,
            "provider": "Groq",
            "content": generated,
            "status": "generated",
        }
    except HTTPException:
        raise
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="The AI request timed out. Please try again.") from exc
    except (KeyError, IndexError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="The AI provider returned an unexpected response.") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Could not connect to the AI provider.") from exc
