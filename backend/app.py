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
