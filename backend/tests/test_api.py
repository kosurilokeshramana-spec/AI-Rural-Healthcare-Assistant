"""Basic API regression tests. Run: python -m unittest discover -s tests -v"""
import os
import tempfile
import unittest
from unittest.mock import patch

_tmp = tempfile.TemporaryDirectory()
os.environ["DATABASE_PATH"] = os.path.join(_tmp.name, "test-sahaaya.db")

from app import app  # noqa: E402


class SahaayaApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_chat_requires_message(self):
        response = self.client.post("/api/chat", json={"message": " "})
        self.assertEqual(response.status_code, 400)

    def test_emergency_chat_bypasses_ai(self):
        with patch("app.ask_gemini") as ai:
            response = self.client.post("/api/chat", json={"message": "I have chest pain"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["urgency"], "emergency")
        ai.assert_not_called()

    def test_symptom_guidance_is_non_diagnostic(self):
        response = self.client.post(
            "/api/symptom-guidance", json={"symptoms": "mild headache"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["level"], "non_diagnostic")

    def test_telugu_health_tips(self):
        response = self.client.get("/api/health-tips?lang=te")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["tips"])

    def test_feedback_is_saved(self):
        response = self.client.post("/api/feedback", json={"message": "Helpful website"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.get_json()["saved"])

    def test_geocode_rejects_empty_query(self):
        response = self.client.get("/api/geocode?q=")
        self.assertEqual(response.status_code, 400)

    def test_nearby_rejects_invalid_radius(self):
        response = self.client.get(
            "/api/nearby-care?lat=16.5&lon=81.5&radius=3000&category=all"
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
