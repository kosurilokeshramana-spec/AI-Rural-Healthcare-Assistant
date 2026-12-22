import os
import re
import sqlite3
from datetime import datetime, timezone
from functools import wraps

import requests
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
allowed_origins = [x.strip() for x in os.getenv("FRONTEND_ORIGINS", "*").split(",") if x.strip()]
CORS(app, resources={r"/api/*": {"origins": allowed_origins}})

DB_PATH = os.getenv("DATABASE_PATH", "sahaaya.db")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

EMERGENCY_TERMS = [
    "chest pain", "cannot breathe", "can't breathe", "difficulty breathing",
    "severe bleeding", "unconscious", "not waking", "stroke", "seizure",
    "fits", "suicide", "poison", "overdose", "వూపిరి ఆడటం లేదు",
    "ఊపిరి ఆడటం లేదు", "తీవ్రమైన ఛాతి నొప్పి", "స్పృహ కోల్పోయ"
]

SYSTEM_PROMPT = """You are Sahaaya, a cautious rural health information assistant.
Give brief, plain-language general health education, not diagnosis or treatment.
Never prescribe medicines, doses, or tell users to stop/change medicines.
Ask users to contact a licensed clinician for personal medical decisions.
If symptoms could be urgent, tell the user to contact local emergency services
or go to the nearest emergency department immediately. Do not claim certainty.
Reply in the language used by the user when possible (English or Telugu)."""


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def emergency_match(text):
    value = (text or "").lower()
    return any(term in value for term in EMERGENCY_TERMS)


def safe_fallback(message):
    if emergency_match(message):
        return ("Your message may describe an emergency. Please contact local emergency "
                "services now or go to the nearest emergency department. Do not wait for "
                "an online response. If possible, ask someone nearby to help.")
    return ("I can share general health information, but I cannot diagnose a condition. "
            "Please describe your question in simple words, and speak with a qualified "
            "doctor or pharmacist for personal medical advice. If symptoms are severe "
            "or getting worse, seek medical care promptly.")


def ask_gemini(message):
    if not GEMINI_API_KEY:
        return safe_fallback(message)
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}")
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": message}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 350}
    }
    try:
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return safe_fallback(message)


@app.get("/")
def home():
    return jsonify({"service": "Sahaaya Rural Healthcare API", "status": "running"})


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "sahaaya-api"})


@app.post("/api/chat")
def chat():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Please enter a health question."}), 400
    if len(message) > 2000:
        return jsonify({"error": "Please keep your question under 2,000 characters."}), 400
    if emergency_match(message):
        return jsonify({
            "reply": safe_fallback(message),
            "urgency": "emergency",
            "disclaimer": "This service is not an emergency response service."
        })
    return jsonify({
        "reply": ask_gemini(message),
        "urgency": "general",
        "disclaimer": "General information only; not a diagnosis or a substitute for a clinician."
    })


@app.post("/api/symptom-guidance")
def symptom_guidance():
    body = request.get_json(silent=True) or {}
    symptoms = str(body.get("symptoms", "")).strip()
    if not symptoms:
        return jsonify({"error": "Please describe the symptoms."}), 400
    if len(symptoms) > 2000:
        return jsonify({"error": "Please keep the description under 2,000 characters."}), 400
    if emergency_match(symptoms):
        return jsonify({
            "level": "emergency",
            "message": safe_fallback(symptoms),
            "next_step": "Contact local emergency services or go to an emergency department now."
        })
    return jsonify({
        "level": "non_diagnostic",
        "message": ("This tool cannot identify a disease or confirm the cause. Note when "
                    "the symptoms started, how they have changed, and any other symptoms. "
                    "Contact a qualified healthcare professional for an assessment."),
        "next_step": "Seek prompt medical care if symptoms are worsening, persistent, or worrying."
    })


@app.get("/api/health-tips")
def health_tips():
    language = request.args.get("lang", "en").lower()
    if language.startswith("te"):
        tips = [
            "సబ్బుతో చేతులను తరచుగా కడుక్కోండి.",
            "శుభ్రమైన తాగునీరు ఉపయోగించండి.",
            "సమతుల ఆహారం తీసుకుని తగినంత నిద్రపోండి.",
            "వైద్యుడు సూచించిన టీకాలను సమయానికి తీసుకోండి."
        ]
    else:
        tips = [
            "Wash hands regularly with soap and clean water.",
            "Use safe drinking water.",
            "Eat a balanced diet and get adequate sleep.",
            "Keep vaccinations up to date with advice from a healthcare worker."
        ]
    return jsonify({"tips": tips})


@app.post("/api/feedback")
def feedback():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()
    if not message or len(message) > 1000:
        return jsonify({"error": "Feedback must be between 1 and 1,000 characters."}), 400
    init_db()
    with db() as conn:
        conn.execute(
            "INSERT INTO feedback(message, created_at) VALUES (?, ?)",
            (message, datetime.now(timezone.utc).isoformat())
        )
    return jsonify({"saved": True}), 201


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Request is too large."}), 413


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
