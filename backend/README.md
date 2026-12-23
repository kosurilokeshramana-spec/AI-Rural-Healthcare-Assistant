# Sahaaya backend

Flask API for the AI Rural Healthcare Assistant frontend, including AI health-information endpoints and India-wide nearby healthcare discovery using OpenStreetMap data.

## Run locally

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Run automated tests

From the `backend` directory, run:

```bash
python -m unittest discover -s tests -v
```

The tests cover API health, input validation, emergency handling, Telugu health tips, feedback storage, and nearby-search validation.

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
- `POST /api/chat`: `{"message":"..."}`
- `POST /api/symptom-guidance`: `{"symptoms":"..."}`
- `GET /api/health-tips?lang=en` or `lang=te`
- `POST /api/feedback`: `{"message":"..."}`
- `GET /api/geocode?q=...`: search for an Indian state, district, town, village or PIN code
- `GET /api/nearby-care?lat=...&lon=...&radius=5000&category=all`: nearby mapped healthcare listings

Nearby healthcare data comes from OpenStreetMap via Nominatim and Overpass. Coverage
and tags vary by locality, and rural listings may be incomplete. Phone numbers and
opening hours are shown only when the map data provides them. Users should verify
details with the facility before travelling. Do not treat the map as an authoritative
directory or emergency dispatch service.

## Deploy

Deploy this `backend` directory as a Python web service on a host that supports
Flask/Gunicorn. The included Procfile starts `gunicorn app:app`. Set the environment
variables above. Then put the resulting HTTPS service URL in both the root
`api-config.js` and `frontend/api-config.js` if both frontend copies are used.
GitHub Pages serves only the static frontend; it cannot run this Flask server itself.

## Medical safety

This is an educational prototype, not a medical device. It does not diagnose,
prescribe, or replace a clinician. Do not enter identifying or highly sensitive
patient information. Emergency cases must be directed to local emergency services.
