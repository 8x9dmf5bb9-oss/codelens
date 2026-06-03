# CodeLens 🔍

> AI-powered code study assistant — explain algorithms, analyse complexity, debug, generate quizzes.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

---

## What it does

Paste any code → choose a mode → get an instant AI response:

| Mode | What you get |
|---|---|
| **Explain** | Step-by-step plain-English breakdown |
| **Complexity** | Time & space complexity with explanation |
| **Debug** | Bug list + corrected code + what changed |
| **Quiz me** | 3 questions to test your understanding |

Supports Python, JavaScript, TypeScript, Go, Rust, Java, C++, C#, Ruby.

---

## Run locally (5 minutes)

### Option A — just open the HTML (no backend needed)

```bash
open frontend/index.html
```

The frontend calls the Anthropic API directly. You'll need your API key in the browser (see `window.CODELENS_API` in `index.html`).

### Option B — full stack with Docker

```bash
# 1. Set your key
export ANTHROPIC_API_KEY=sk-ant-...

# 2. Start everything
docker-compose up --build

# Frontend → http://localhost:3000
# API docs  → http://localhost:8000/docs
```

### Option C — run backend manually

```bash
cd backend
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn main:app --reload --port 8000
```

Then open `frontend/index.html` in a browser.

---

## Project structure

```
codelens/
├── frontend/
│   └── index.html          # Single-file app (HTML + CSS + JS)
├── backend/
│   ├── main.py             # FastAPI app with streaming SSE endpoint
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── README.md
```

---

## API

```
POST /api/analyse
Content-Type: application/json

{
  "code":     "def fib(n): ...",
  "language": "Python",
  "mode":     "explain"        # explain | complexity | bugs | quiz
}
```

Returns a **Server-Sent Events** stream of `data: <chunk>\n\n` followed by `data: [DONE]\n\n`.

---

## Deploy to the web

### Railway (free tier)

```bash
railway login
railway init
railway up
```

Set `ANTHROPIC_API_KEY` in Railway's environment variables panel.

### Render

1. Connect your GitHub repo to [render.com](https://render.com)
2. Set start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
3. Add `ANTHROPIC_API_KEY` as an environment variable
4. Deploy — get a public URL

Then update `window.CODELENS_API` in `frontend/index.html` to your Render URL and host the frontend on GitHub Pages.

---

## License

MIT © 2024 Your Name
