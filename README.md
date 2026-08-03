# 🛡️ SpamShield —  NLP Email Spam Classifier

Full-stack spam detection app comparing **TF-IDF + Naive Bayes**, **LSTM**,
and **DistilBERT**, with an ensemble mode, suspicious-word highlighting,
batch scanning, scan history, and a spam-keyword word cloud.

- **Frontend**: Next.js 14 (App Router, TypeScript, Tailwind) — dark UI, acid-green
  (`#aaff00`) + deep-red (`#ff2b4e`) theme, Space Grotesk + Courier New.
- **Backend**: FastAPI, served with `uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)`
- **Database**: Neon PostgreSQL (auto-falls-back to local SQLite if `DATABASE_URL` is unset)
- **Models**: `models/spam_tfidf.pkl` + `models/spam_nb.pkl`, `models/spam_lstm.h5` +
  `models/tokenizer.pkl`, `models/spam_bert/` (HuggingFace DistilBERT)
- **Deploy**: Vercel (frontend) + any Python host (Railway/Render/Fly/your own VM) for the
  FastAPI backend, connected via GitHub.

```
spamshield/
├── backend/                 # FastAPI app — run with `python main.py`
│   ├── main.py
│   ├── database.py
│   ├── services/
│   │   ├── highlighter.py       # suspicious word/link/style detector
│   │   ├── batch_processor.py   # CSV/TXT parser for batch scan
│   │   ├── wordcloud_service.py # word cloud PNG + keyword ranking
│   │   └── model_service.py     # loads all 3 models + ensemble logic
│   ├── models_training/
│   │   ├── train_tfidf_nb.py
│   │   ├── train_lstm.py
│   │   └── train_bert.py
│   ├── data/generate_sample_dataset.py   # synthetic dataset so you can run this today
│   ├── models/               # trained model artifacts land here
│   ├── requirements.txt
│   ├── .env.example
│   ├── Dockerfile
│   └── README.md
└── frontend/                 # Next.js 14 app — run with `npm run dev`
    ├── app/
    │   ├── page.tsx                    # email composer + scan UI
    │   ├── layout.tsx / globals.css
    │   ├── components/
    │   │   ├── ShieldIcon.tsx          # animated shield (glows red/green)
    │   │   ├── ScanGauge.tsx           # 0-100% spam probability gauge
    │   │   ├── ModelComparison.tsx     # TF-IDF/NB vs LSTM vs DistilBERT
    │   │   ├── BatchScan.tsx           # upload .csv/.txt
    │   │   ├── History.tsx             # scan history + false-positive report
    │   │   └── WordCloudPanel.tsx      # top 50 spam keywords
    │   └── lib/api.ts                  # typed API client
    ├── package.json / next.config.js / tailwind.config.ts
    ├── vercel.json
    └── .env.local.example
```

## Quickstart (local, PyCharm-friendly)

### 1. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # fill in Neon DATABASE_URL, or leave blank for SQLite
python data/generate_sample_dataset.py                # creates a working dataset instantly
python models_training/train_tfidf_nb.py              # fast — do this one first
python models_training/train_lstm.py                  # optional
python models_training/train_bert.py                  # optional, slow on CPU
python main.py                                         # → http://localhost:8000/docs
```
In PyCharm: just right-click `backend/main.py` → **Run**, with working directory set to `backend/`.

### 2. Frontend
```bash
cd frontend
npm install
cp .env.local.example .env.local     # points to http://localhost:8000 by default
npm run dev                          # → http://localhost:3000
```

## Deploying
- **Frontend → Vercel**: import the GitHub repo, set root directory to `frontend/`,
  add env var `NEXT_PUBLIC_API_URL` pointing at your deployed backend.
- **Backend → Railway/Render/Fly**: deploy `backend/` (Dockerfile included), set
  `DATABASE_URL` to your Neon connection string and `ALLOWED_ORIGINS` to your Vercel URL.
- **Database → Neon**: create a project at console.neon.tech, copy the connection
  string into `DATABASE_URL`. Tables are auto-created on backend startup.

## Advanced features included beyond the base spec
- **Ensemble mode**: averages spam probability across all trained models when no
  specific model is requested.
- **Graceful degradation**: if a model isn't trained yet, the API reports it as
  unavailable instead of crashing, and falls back to a keyword heuristic if *none*
  are trained — so the whole app is usable on day one with zero training.
- **`/api/models/status`**: frontend can show which of the 3 models are actually live.
- **Suspicious-link analysis**: flags shortened URLs (bit.ly, tinyurl, etc.), raw-IP
  links, excessive caps/punctuation, and dollar-amount mentions — not just keywords.
- **CSV export** of scan history (`/api/history/export`).
- **False-positive → retraining queue** (`/api/retraining-queue`) for a human-in-the-loop
  retrain workflow.
- **In-memory rate limiting** per endpoint bucket.
- **Synthetic dataset generator** so the entire pipeline (train → serve → UI) runs
  today without waiting on a Kaggle download.
- **Dockerfile** for the backend for easy deployment to any container host.
- **SQLite fallback** for the database layer — zero-config local dev.

## Notes on the datasets
This scaffold ships with `data/generate_sample_dataset.py`, a synthetic spam/ham
generator, so you can run the full training → serving → UI loop immediately.
For production-quality models, download and combine:
- SMS Spam Collection: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
- SpamAssassin Public Corpus: https://www.kaggle.com/datasets/beatoa/spamassassin-public-corpus

into a single `label,text` CSV at `backend/data/raw/emails.csv`, then re-run the
three training scripts.
