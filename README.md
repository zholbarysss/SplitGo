# SplitGo 2.0

Personal and business finance management with FastAPI, PostgreSQL, SQLAlchemy and a JavaScript frontend.

Features: accounts, income and expenses, budgets, savings, debts, investments, subscriptions, business finance, currency, exports, Gemini assistant and receipt scanning.

## Local setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a local `.env` (never commit it):

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
GEMINI_API_KEY=your_gemini_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

```bash
alembic upgrade head
uvicorn main:app --reload --port 8006
```

Open http://localhost:8006/app/ or http://localhost:8006/docs.
Receipt OCR requires Tesseract installed on the host. Gemini requests require a valid key and available model quota.

Legacy shared and travel database models and migration history are retained to preserve existing data and Alembic metadata. Their API routes are removed.
