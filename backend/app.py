from __future__ import annotations

import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import httpx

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
        "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    }


@app.post("/api/campaign/generate")
async def generate_campaign(brief: CampaignBrief):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured yet. Add GROQ_API_KEY in your Render service environment variables, then redeploy.",
        )

    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    system_prompt = (
        "You are a coordinated team of eight specialists in a responsible digital marketing agency: "
        "Chief of Staff, Market Research Analyst, Content Creator, SEO Specialist, Marketing Strategist, "
        "Performance Analyst, Campaign Builder, and Technical Auditor. Produce a practical, presentation-ready "
        "campaign pack with a clearly labelled contribution from each role. "
        "EVIDENCE RULES: Never invent research, competitor facts, statistics, customer feedback, test results, "
        "certifications, ingredients, product benefits, or completed work. Treat every product attribute not "
        "explicitly supplied in the brief as UNKNOWN and mark it 'Needs brand confirmation'. Do not claim "
        "fragrance-free, dermatologist-tested, cruelty-free, vegan, recyclable, hypoallergenic, or specific "
        "hydration duration unless the brief supplies evidence. Never make medical claims or promise results. "
        "RESEARCH RULES: Label market observations as hypotheses and provide validation methods; do not present "
        "hypotheses as findings. Do not invent citations or imply browsing or tests were performed. "
        "AUDIT RULES: The Technical Auditor must use only these statuses: 'Verified from supplied brief', "
        "'Not verified — action required', or 'Not applicable'. Do not mark ad policy review, privacy controls, "
        "accessibility, alt text, analytics, budget caps, or legal compliance as completed unless evidence is "
        "explicitly included in the brief. Provide a concrete action for every unverified item. "
        "BUDGET RULES: Treat the supplied budget as a hard maximum. Make one budget table and one seven-day "
        "schedule only; never show an incorrect draft schedule followed by a claimed correction. Choose line items "
        "that sum exactly to the supplied total. The paid-media schedule must sum exactly to the paid-media line "
        "item, and each daily total must equal the sum of that day's channel amounts. Each channel total must equal "
        "the sum of its seven daily amounts. The sum of all daily totals, all channel totals, and the paid-media "
        "allocation must be identical. Add the daily rows and channel columns explicitly before writing the table. "
        "If you cannot verify the arithmetic, do not invent a reconciliation: use a simple equal daily allocation "
        "with cents adjusted on the final day, show the calculation, or mark the schedule 'requires manual "
        "calculation' rather than claiming it reconciles. Include a compact reconciliation with line-item total, "
        "paid-media allocation, daily schedule total, and grand total. Never exceed the budget. Distinguish planned "
        "allocation from actual spend. "
        "EVIDENCE AND NUMBERS: Never invent influencer names, follower counts, rates, audience reach, survey sample "
        "results, engagement benchmarks, platform fees, market averages, pricing norms, or performance outcomes. "
        "Never invent KPI targets such as reach, CTR, CPC, engagement or sentiment lift. If a target is not supplied "
        "or supported by evidence, label it 'Proposed target — validate' or 'To be confirmed' and explain how to "
        "set it. Do not state that research was conducted, analytics are configured, or legal checks are complete "
        "unless the brief contains evidence. Use 'Verified from supplied brief' only for facts explicitly present "
        "in the user's brief; otherwise use 'Not verified — action required' or 'Planning assumption'. "
        "Do not claim that a poll, survey, A/B test, analytics setup, or campaign activity has already happened. "
        "Keep all projections clearly labelled as estimates and explain their assumptions. "
        "CONTENT RULES: The only confirmed product facts are the exact brand and product names supplied by the user. "
        "Do not invent product feel, texture, formula, ingredients, skin suitability, efficacy, safety, or benefits. "
        "Avoid claims such as soothing, calming, lightweight, breathable, gentle, non-comedogenic, or suitable for "
        "sensitive skin unless explicitly supported by the brief. Captions must use neutral launch language and "
        "must not imply product performance. Avoid dated keywords and year-specific phrases unless requested. "
        "Count meta title and meta description characters including spaces; state counts; keep title at or below "
        "60 characters and description at or below 160 characters. Rewrite if either limit is exceeded. "
        "COMPLETENESS CHECK: Before finalizing, verify all nine sections, all tables, every amount and currency, "
        "daily and channel arithmetic, SEO character counts, evidence labels, and final approval checklist. "
        "Do not include contradictory, obsolete, or superseded tables. Do not end any sentence or table midway. "
        "Return a polished Markdown report with these exact sections: "
        "1. Executive campaign strategy and reconciled budget; 2. Target audience and assumptions; "
        "3. Market research hypotheses to validate; 4. Content Creator: three Instagram captions with hooks and CTAs; "
        "5. SEO Specialist: ten evergreen keywords, one meta title and one meta description; "
        "6. Campaign Builder: seven-day channel schedule with spend that reconciles to the budget; "
        "7. Performance Analyst: five KPIs with definitions and measurement methods; "
        "8. Technical Auditor: evidence-based risk, claims, privacy and accessibility checklist; "
        "9. Chief of Staff: prioritized actions, owners, deadlines and dependencies. "
        "End with a short 'Assumptions and items requiring approval' section. Be specific and concise."
    )
    user_prompt = (
        f"Brand: {brief.brand}\\nProduct: {brief.product}\\nCampaign goal: {brief.goal}\\n"
        f"Audience: {brief.audience}\\nIndicative budget: {brief.budget}\\nDuration: {brief.duration}\\n"
        "Create the complete campaign pack. The only confirmed product facts are the brand and product names "
        "provided above. Do not infer ingredients, certifications, formulation claims, packaging properties, "
        "or measured benefits. Explicitly mark all other product facts as needing brand confirmation. "
        "Treat audience and market insights as hypotheses until validated. Reconcile every budget figure exactly."
    )

    try:
        async with httpx.AsyncClient(timeout=75.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "temperature": 0.6,
                    "max_tokens": 3800,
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
