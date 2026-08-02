# SpamShield Backend (FastAPI)

## Run locally in PyCharm

1. **Open** `backend/` as the project root (or mark it as Sources Root).
2. **Create venv**: PyCharm → Settings → Project → Python Interpreter → Add → Virtualenv.
   Or via terminal:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Configure environment**: copy `.env.example` to `.env` and fill in `DATABASE_URL`
   (a Neon Postgres connection string). If you leave it blank, SpamShield automatically
   falls back to a local SQLite file (`spamshield.db`) so you can develop without Neon.
4. **Generate a sample dataset** (no internet/Kaggle download needed):
   ```bash
   python data/generate_sample_dataset.py
   ```
   This writes `data/raw/emails.csv`. To use the real datasets instead, download
   the SpamAssassin corpus and SMS Spam Collection from Kaggle and combine them
   into a single `label,text` CSV at that same path.
5. **Train the models** (run whichever you want available — the API gracefully
   reports any missing model as "not trained yet" instead of crashing):
   ```bash
   python models_training/train_tfidf_nb.py     # seconds, always do this one
   python models_training/train_lstm.py         # a few minutes, needs tensorflow
   python models_training/train_bert.py         # slowest, needs torch+transformers, GPU recommended
   ```
6. **Run the API** — in PyCharm, right-click `main.py` → Run, or:
   ```bash
   python main.py
   ```
   Server starts at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## PyCharm Run Configuration
- Script path: `backend/main.py`
- Working directory: `backend/`
- Environment variables: loaded automatically from `.env` via `python-dotenv`

## Endpoints
| Method | Path | Description |
|---|---|---|
| POST | `/api/classify-email` | Classify a single email `{subject, body, model?}` |
| POST | `/api/batch-scan` | Upload `.csv`/`.txt`, get bulk results |
| GET  | `/api/history` | Scan history (`?filter=spam|legitimate|all`) |
| GET  | `/api/history/export` | Download scan history as CSV |
| POST | `/api/report-false-positive` | Flag a scan for the retraining queue |
| GET  | `/api/retraining-queue` | View everything queued for retraining |
| GET  | `/api/wordcloud` | Top-N spam keyword cloud (PNG + ranked list) |
| GET  | `/api/models/status` | Which of the 3 models are actually trained |
| GET  | `/api/health` | Health check |

## Notes on the ensemble
`model=null` (or `"ensemble"`) averages the spam probability across every
model that's currently trained. If **no** models are trained yet, the API
still works — it falls back to a lightweight keyword/heuristic classifier
(`services/highlighter.py`) so the frontend never breaks.

## Docker
```bash
docker build -t spamshield-backend .
docker run -p 8000:8000 --env-file .env spamshield-backend
```
