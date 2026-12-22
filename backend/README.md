# Sahaaya backend

Flask API for the AI Rural Healthcare Assistant frontend.

## Run locally

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

API runs at http://127.0.0.1:5000.

## Environment

Copy `.env.example` values into your hosting provider's environment settings.
Keep `GEMINI_API_KEY` private; never put it in frontend JavaScript or GitHub Pages.
Without a key, chat uses a cautious fallback response. With a key, Gemini provides
general educational answers under a safety prompt.

Set `FRONTEND_ORIGINS` to the exact GitHub Pages origin. Multiple origins can be
comma-separated. Set a persistent disk/path for `DATABASE_PATH` if using feedback.

## Endpoints

- `GET /` and `GET /api/health`: service status
- `POST /api/chat`: `{"message":"..." }`
- `POST /api/symptom-guidance`: `{"symptoms":"..." }`
- `GET /api/health-tips?lang=en` or `lang=te`
- `POST /api/feedback`: `{"message":"..." }`

## Deploy

Deploy this `backend` directory as a Python web service on a host that supports
Flask/Gunicorn. Set the environment variables above. Then put the resulting HTTPS
service URL in the root `api-config.js` file. GitHub Pages serves only the static
frontend; it cannot run this Flask server itself.

## Medical safety

This is an educational prototype, not a medical device. It does not diagnose,
prescribe, or replace a clinician. Do not enter identifying or highly sensitive
patient information. Emergency cases must be directed to local emergency services.
