# Quickstart: Todo AI Chatbot

**Branch**: `001-todo-ai-chatbot` | **Date**: 2026-02-06

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or Neon account)
- OpenAI API key
- Better Auth account

## 1. Clone and Setup

```bash
git clone <repo-url>
cd todo-ai-chatbot
git checkout 001-todo-ai-chatbot
```

## 2. Backend Setup

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

pip install -r requirements.txt
```

### Configure environment

```bash
cp .env.example .env
# Edit .env with your values:
#   OPENAI_API_KEY=sk-...
#   DATABASE_URL=postgresql+asyncpg://user:pass@host/db
#   AUTH_SECRET=your-secret-key
#   AUTH_ISSUER=https://your-auth-domain.com
```

### Run database migrations

```bash
alembic upgrade head
```

### Start backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Verify backend

```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

## 3. Frontend Setup

```bash
cd frontend
npm install
```

### Configure environment

```bash
cp .env.example .env.local
# Edit .env.local with your values:
#   NEXT_PUBLIC_API_URL=http://localhost:8000
#   NEXT_PUBLIC_AUTH_URL=http://localhost:8000/auth
#   NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key
```

### Start frontend

```bash
npm run dev
```

### Verify frontend

Open http://localhost:3000 in your browser.

## 4. Test the Chat

1. Log in or create an account
2. Type: "Add a task to buy groceries"
3. Type: "Show my tasks"
4. Type: "Mark buy groceries as done"
5. Type: "Delete buy groceries"

## 5. Run Tests

### Backend tests

```bash
cd backend
pytest tests/ -v --cov=app
```

### Frontend tests

```bash
cd frontend
npm test
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Database connection error | Check DATABASE_URL in .env |
| OpenAI API error | Verify OPENAI_API_KEY is valid |
| CORS error | Ensure backend CORS allows frontend origin |
| Auth failure | Check AUTH_SECRET matches between frontend/backend |
| ChatKit not loading | Verify domain is in OpenAI allowlist |
