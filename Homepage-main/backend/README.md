# Interview Master Backend

FastAPI backend for the interview training modes.

## Run

```powershell
cd c:\Users\sanab\Downloads\Homepage-main\Homepage-main
pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Add `OPENAI_API_KEY` in `backend\.env` to enable LLM-generated questions, AI evaluation, TTS, and STT. Without a key, the API still runs with deterministic fallback questions and scoring.

OpenAI example:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-5
```

Groq example:

```env
OPENAI_API_KEY=your_groq_key_here
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=llama-3.3-70b-versatile
```

## Main Flow

Start a bot session:

```http
POST /sessions
{
  "mode": "practice",
  "bot": "aptitude"
}
```

Submit an answer:

```http
POST /sessions/{session_id}/answers
{
  "answer": "A"
}
```

Practice mode returns feedback after every answer. Simulation mode does not return per-answer feedback and only returns the final report after completion.

## Bots

- `aptitude`: 10 medium MCQs
- `reasoning`: logical puzzles, series, pattern recognition
- `communication`: open-ended soft-skills questions, voice enabled
- `dsa`: 10 MCQs, 1 easy coding, 1 medium coding
- `hr`: behavioral questions, voice enabled

Voice endpoints are restricted to `communication` and `hr`:

- `POST /voice/tts`
- `POST /voice/stt?bot=hr`
