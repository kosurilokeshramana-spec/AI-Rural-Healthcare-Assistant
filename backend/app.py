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
    if DB_PATH != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL CHECK(length(message) BETWEEN 1 AND 1000),
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("PRAGMA journal_mode = WAL")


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

# India-wide healthcare discovery using OpenStreetMap. Data coverage varies by locality.
import math
OVERPASS_URL=os.getenv("OVERPASS_URL","https://overpass-api.de/api/interpreter")
NOMINATIM_URL=os.getenv("NOMINATIM_URL","https://nominatim.openstreetmap.org/search")
OSM_HEADERS={"User-Agent":"SahaayaRuralHealthcareAssistant/1.0 (community healthcare discovery)"}
CARE_FILTERS={
"all":'nwr(around:{radius},{lat},{lon})[amenity~"^(hospital|clinic|doctors|pharmacy|blood_bank|laboratory)$"];nwr(around:{radius},{lat},{lon})[healthcare~"^(hospital|clinic|doctor|pharmacy|blood_donation|laboratory|centre)$"];nwr(around:{radius},{lat},{lon})[emergency=ambulance_station];',
"government_hospital":'nwr(around:{radius},{lat},{lon})[amenity=hospital][operator:type=public];nwr(around:{radius},{lat},{lon})[amenity=hospital][operator~"(?i)(government|public|state|district)"];',
"private_hospital":'nwr(around:{radius},{lat},{lon})[amenity=hospital][operator:type=private];',
"phc_chc":'nwr(around:{radius},{lat},{lon})[healthcare=centre];nwr(around:{radius},{lat},{lon})[amenity~"^(clinic|doctors)$"][name~"(?i)(PHC|primary health|community health|CHC)"];',
"clinic":'nwr(around:{radius},{lat},{lon})[amenity~"^(clinic|doctors)$"];nwr(around:{radius},{lat},{lon})[healthcare~"^(clinic|doctor)$"];',
"pharmacy":'nwr(around:{radius},{lat},{lon})[amenity=pharmacy];nwr(around:{radius},{lat},{lon})[healthcare=pharmacy];',
"blood_bank":'nwr(around:{radius},{lat},{lon})[amenity=blood_bank];nwr(around:{radius},{lat},{lon})[healthcare=blood_donation];',
"diagnostic":'nwr(around:{radius},{lat},{lon})[amenity=laboratory];nwr(around:{radius},{lat},{lon})[healthcare=laboratory];',
"ambulance":'nwr(around:{radius},{lat},{lon})[emergency=ambulance_station];nwr(around:{radius},{lat},{lon})[amenity=ambulance_station];'
}
def _distance_km(lat1,lon1,lat2,lon2):
 p1,p2=math.radians(lat1),math.radians(lat2);dp=math.radians(lat2-lat1);dl=math.radians(lon2-lon1)
 v=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
 return 6371.0*2*math.atan2(math.sqrt(v),math.sqrt(1-v))
@app.get("/api/geocode")
def geocode():
 query=request.args.get("q","").strip()
 if not query or len(query)>180:return jsonify({"error":"Enter a valid Indian location or PIN code."}),400
 try:
  response=requests.get(NOMINATIM_URL,params={"q":query,"countrycodes":"in","format":"jsonv2","limit":5},headers=OSM_HEADERS,timeout=12)
  response.raise_for_status();return jsonify({"results":response.json()})
 except requests.RequestException:return jsonify({"error":"The location search service is temporarily unavailable."}),502
@app.get("/api/nearby-care")
def nearby_care():
 try:lat=float(request.args.get("lat",""));lon=float(request.args.get("lon",""));radius=int(request.args.get("radius","25000"))
 except (TypeError,ValueError):return jsonify({"error":"Valid latitude and longitude are required."}),400
 if not(-90<=lat<=90 and -180<=lon<=180):return jsonify({"error":"Location coordinates are outside valid ranges."}),400
 if radius not in(5000,10000,25000,50000):return jsonify({"error":"Choose a search radius of 5, 10, 25 or 50 km."}),400
 category=request.args.get("category","all")
 if category not in CARE_FILTERS:return jsonify({"error":"Unsupported healthcare category."}),400
 query="[out:json][timeout:25];("+CARE_FILTERS[category].format(radius=radius,lat=lat,lon=lon)+");out center tags;"
 try:
  response=requests.post(OVERPASS_URL,data={"data":query},headers=OSM_HEADERS,timeout=35);response.raise_for_status();elements=response.json().get("elements",[])
 except (requests.RequestException,ValueError):return jsonify({"error":"OpenStreetMap search is busy or unavailable. Please retry shortly."}),502
 results=[];seen=set()
 for element in elements:
  tags=element.get("tags",{});point=element.get("center",element);item_lat=point.get("lat");item_lon=point.get("lon")
  if item_lat is None or item_lon is None:continue
  key=(element.get("type"),element.get("id"))
  if key in seen:continue
  seen.add(key);name=tags.get("name") or tags.get("official_name") or tags.get("operator")
  if not name:continue
  address=", ".join(filter(None,[tags.get("addr:housenumber"),tags.get("addr:street"),tags.get("addr:suburb"),tags.get("addr:city") or tags.get("addr:town") or tags.get("addr:village"),tags.get("addr:state"),tags.get("addr:postcode")]))
  amenity=tags.get("amenity","");healthcare=tags.get("healthcare","");emergency=tags.get("emergency","")
  if emergency=="ambulance_station":label="Ambulance service"
  elif "blood" in amenity or "blood" in healthcare:label="Blood bank"
  elif amenity=="pharmacy" or healthcare=="pharmacy":label="Pharmacy"
  elif amenity=="hospital" or healthcare=="hospital":label="Hospital"
  elif healthcare=="laboratory" or amenity=="laboratory":label="Diagnostic centre"
  elif "centre" in healthcare or any(x in tags.get("name","").lower() for x in("phc","primary health","chc","community health")):label="PHC / CHC"
  else:label="Clinic / doctor"
  if category=="government_hospital" and label=="Hospital":label="Government hospital"
  if category=="private_hospital" and label=="Hospital":label="Private hospital"
  results.append({"name":name,"address":address or tags.get("addr:full") or "","phone":tags.get("phone") or tags.get("contact:phone") or "","opening_hours":tags.get("opening_hours") or "","category_label":label,"lat":float(item_lat),"lon":float(item_lon),"distance_km":_distance_km(lat,lon,float(item_lat),float(item_lon)),"source":"OpenStreetMap"})
 results.sort(key=lambda item:item["distance_km"])
 return jsonify({"results":results[:100],"count":min(len(results),100),"source":"OpenStreetMap"})


# Initialise persistent storage when imported by Gunicorn as well as when run locally.
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
