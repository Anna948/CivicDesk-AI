# CivicDesk AI | React + FastAPI

AI-assisted civic complaint triage dashboard. The MVP accepts a complaint, suggests a category, urgency, department, missing details and next steps, and stores the report in SQLite for human review.

## Requirements
- Python 3.10+
- Node.js 18+
- npm

## Run the backend
```bash
cd backend
python -m venv .venv
```
Activate the environment:
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Then:
```bash
pip install -r requirements.txt
```
Copy `.env.example` to `.env` (optional; no API key is needed for demo mode), then run:
```bash
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## Run the frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Enable Groq LLM analysis (optional)
Add your key to `backend/.env`:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```
Without a key, the app uses built-in deterministic demo rules so you can run and test the full workflow immediately. If Groq is unavailable, it falls back to demo mode.

## API
- `GET /api/health`
- `POST /api/analyze`
- `GET /api/reports`
- `PATCH /api/reports/{id}/status`
- `GET /api/stats`

## Demo complaints
1. A large pothole has formed outside the government school gate. Two-wheelers are swerving into traffic.
2. Garbage has been piling up beside the public market for five days and there is a foul smell.
3. An electric wire has fallen across the road after heavy rain. People are walking nearby.

## Note
This is an independent portfolio prototype. AI output is advisory, may be inaccurate, and requires human verification. It does not contact public authorities or submit real complaints.
