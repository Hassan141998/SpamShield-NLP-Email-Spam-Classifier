"""
SpamShield backend — FastAPI app.

Run locally (e.g. in PyCharm):
    1. python -m venv venv && source venv/bin/activate  (or venv\\Scripts\\activate on Windows)
    2. pip install -r requirements.txt
    3. copy .env.example -> .env and fill in DATABASE_URL (Neon) — optional, falls back to SQLite
    4. python data/generate_sample_dataset.py          (creates a sample dataset)
    5. python models_training/train_tfidf_nb.py        (fast — always do this one)
       python models_training/train_lstm.py            (optional, needs tensorflow)
       python models_training/train_bert.py             (optional, needs torch+transformers, slow)
    6. python main.py
       -> API available at http://localhost:8000  (docs at /docs)

PyCharm run config: set script path to backend/main.py, working directory = backend/.
"""
import os
import time
import logging
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

import database
from services import batch_processor
from services.highlighter import find_suspicious_words
from services.wordcloud_service import generate_wordcloud_png_base64, get_keyword_ranking
from services import model_service

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("spamshield")

app = FastAPI(
    title="SpamShield API",
    description="NLP-powered email spam classifier (TF-IDF/NB, LSTM, DistilBERT + ensemble)",
    version="1.0.0",
)

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    database.init_db()
    logger.info("SpamShield API started. Using %s.", "SQLite (dev fallback)" if database.USE_SQLITE else "Neon PostgreSQL")


# ---------- simple in-memory rate limiter (advanced feature) ----------
_rate_limit_bucket = {}
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "120"))


def _check_rate_limit(key: str):
    now = time.time()
    window_start = now - 60
    hits = [t for t in _rate_limit_bucket.get(key, []) if t > window_start]
    hits.append(now)
    _rate_limit_bucket[key] = hits
    if len(hits) > RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Rate limit exceeded, slow down.")


# ---------------------------- schemas ----------------------------
class ClassifyRequest(BaseModel):
    subject: str = ""
    body: str
    model: Optional[str] = None  # 'tfidf_nb' | 'lstm' | 'distilbert' | 'ensemble'


class FalsePositiveRequest(BaseModel):
    scan_id: int


# ---------------------------- routes ----------------------------
@app.get("/api/health")
def health():
    return {"status": "ok", "db": "sqlite" if database.USE_SQLITE else "postgres"}


@app.post("/api/classify-email")
def classify_email(req: ClassifyRequest):
    _check_rate_limit("classify")
    full_text = f"{req.subject}\n{req.body}".strip()
    if not full_text:
        raise HTTPException(status_code=400, detail="subject or body is required")

    result = model_service.classify(full_text, model_name=req.model)
    suspicious = find_suspicious_words(full_text)

    subject_preview = (req.subject or req.body)[:255]
    scan_id = database.insert_scan(
        subject_preview=subject_preview,
        result=result["label"],
        confidence=result["confidence"],
        model_used=result["model_used"],
        suspicious_words=",".join(w["word"] for w in suspicious),
    )

    return {
        "scan_id": scan_id,
        "label": result["label"],
        "confidence": result["confidence"],
        "model_used": result["model_used"],
        "suspicious_words": suspicious,
        "model_comparison": result["model_comparison"],
    }


@app.post("/api/batch-scan")
async def batch_scan(file: UploadFile = File(...), model: Optional[str] = Query(default=None)):
    _check_rate_limit("batch")
    contents = await file.read()
    try:
        emails = batch_processor.parse_uploaded_file(file.filename, contents)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not emails:
        raise HTTPException(status_code=400, detail="No valid emails found in file.")

    results = []
    for email in emails:
        full_text = f"{email['subject']}\n{email['body']}".strip()
        result = model_service.classify(full_text, model_name=model)
        suspicious = find_suspicious_words(full_text)
        scan_id = database.insert_scan(
            subject_preview=(email["subject"] or email["body"])[:255],
            result=result["label"],
            confidence=result["confidence"],
            model_used=result["model_used"],
            suspicious_words=",".join(w["word"] for w in suspicious),
        )
        results.append({
            "scan_id": scan_id,
            "subject": email["subject"],
            "label": result["label"],
            "confidence": result["confidence"],
            "model_used": result["model_used"],
            "suspicious_words": suspicious,
        })

    spam_count = sum(1 for r in results if r["label"] == "spam")
    return {
        "total": len(results),
        "spam_count": spam_count,
        "legitimate_count": len(results) - spam_count,
        "results": results,
    }


@app.get("/api/history")
def history(limit: int = 100, filter: Optional[str] = Query(default="all")):
    rows = database.get_history(limit=limit, result_filter=filter)
    return {"count": len(rows), "history": rows}


@app.post("/api/report-false-positive")
def report_false_positive(req: FalsePositiveRequest):
    database.report_false_positive(req.scan_id)
    return {"status": "queued_for_retraining", "scan_id": req.scan_id}


@app.get("/api/retraining-queue")
def retraining_queue():
    """Admin view of everything reported as a false positive, awaiting retrain."""
    return {"queue": database.get_false_positive_queue()}


@app.get("/api/wordcloud")
def wordcloud(top_n: int = 50):
    png_base64 = generate_wordcloud_png_base64(top_n=top_n)
    ranking = get_keyword_ranking(top_n=top_n)
    return {"image_base64": png_base64, "keywords": ranking}


@app.get("/api/models/status")
def models_status():
    """Advanced feature: lets the frontend show which models are actually
    trained/available vs. missing, instead of guessing."""
    return {
        "tfidf_nb": model_service._load_tfidf_nb() is not None,
        "lstm": model_service._load_lstm() is not None,
        "distilbert": model_service._load_bert() is not None,
    }


@app.get("/api/history/export")
def export_history_csv():
    """Advanced feature: export scan history as CSV."""
    import csv
    import io
    from fastapi.responses import StreamingResponse

    rows = database.get_history(limit=10000)
    buf = io.StringIO()
    if rows:
        writer = csv.DictWriter(buf, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=scan_history.csv"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
