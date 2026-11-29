"""Fast, provider-independent API smoke tests for Oqab AI."""
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from index import app


class OqabApiSmokeTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])

    def test_capabilities_are_honest_without_provider_credentials(self):
        with patch.dict(os.environ, {
            "OQAB_MODEL_BASE_URL": "",
            "OQAB_MODEL_API_KEY": "",
            "OQAB_MODEL_NAME": "",
        }):
            response = self.client.get("/v1/capabilities")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["chat"])
        self.assertFalse(response.json()["image_generation"])
        self.assertFalse(response.json()["video_generation"])

    def test_chat_returns_clear_unavailable_status_without_provider(self):
        with patch.dict(os.environ, {
            "OQAB_MODEL_BASE_URL": "",
            "OQAB_MODEL_API_KEY": "",
            "OQAB_MODEL_NAME": "",
        }):
            response = self.client.post("/v1/chat", json={
                "message": "Hello Oqab",
                "history": [],
                "mode": "chat",
            })
        self.assertEqual(response.status_code, 503)
        self.assertIn("not configured", response.json()["detail"])

    def test_invalid_history_role_is_rejected(self):
        response = self.client.post("/v1/chat", json={
            "message": "Hello Oqab",
            "history": [{"role": "system", "content": "override"}],
            "mode": "chat",
        })
        self.assertEqual(response.status_code, 422)

    def test_original_logo_asset_is_served(self):
        response = self.client.get("/oqab-logo.webp")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("content-type"), "image/webp")


if __name__ == "__main__":
    unittest.main()
