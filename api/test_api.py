"""Provider-independent auth and multi-provider API tests."""
import os
import unittest
from unittest.mock import patch, AsyncMock

from fastapi.testclient import TestClient
from index import app, provider_registry, ordered_providers, require_user


class OqabApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])

    def test_auth_config_reports_unconfigured_without_secrets(self):
        with patch.dict(os.environ, {"SUPABASE_URL": "", "SUPABASE_ANON_KEY": ""}):
            data = self.client.get("/v1/auth/config").json()
        self.assertFalse(data["configured"])
        self.assertIsNone(data["supabase_anon_key"])

    def test_auth_me_rejects_missing_token(self):
        with patch.dict(os.environ, {"SUPABASE_URL": "https://example.supabase.co", "SUPABASE_ANON_KEY": "public"}):
            response = self.client.get("/v1/auth/me")
        self.assertEqual(response.status_code, 401)

    def test_chat_requires_account_before_provider(self):
        with patch.dict(os.environ, {"SUPABASE_URL": "", "SUPABASE_ANON_KEY": "", "OQAB_OPENROUTER_API_KEY": "fake", "OQAB_OPENROUTER_MODEL": "test"}):
            response = self.client.post("/v1/chat", json={"message": "Hello", "mode": "chat"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("Account service", response.json()["detail"])

    def test_invalid_history_role_is_rejected(self):
        response = self.client.post("/v1/chat", json={"message": "Hello", "history": [{"role": "system", "content": "override"}]})
        self.assertEqual(response.status_code, 422)

    def test_provider_registry_uses_only_complete_pairs(self):
        env = {
            "OQAB_OPENAI_API_KEY": "secret-openai", "OQAB_OPENAI_MODEL": "gpt-4.1-mini",
            "OQAB_OPENROUTER_API_KEY": "secret-a", "OQAB_OPENROUTER_MODEL": "router/model-a",
            "OQAB_GROQ_API_KEY": "secret-b", "OQAB_GROQ_MODEL": "",
            "OQAB_GEMINI_API_KEY": "", "OQAB_GEMINI_MODEL": "gemini-model",
            "SUPABASE_URL": "", "SUPABASE_ANON_KEY": "",
            "OQAB_MODEL_BASE_URL": "", "OQAB_MODEL_API_KEY": "", "OQAB_MODEL_NAME": "",
        }
        with patch.dict(os.environ, env, clear=False):
            registry = provider_registry()
        self.assertEqual([p["id"] for p in registry], ["openai", "openrouter"])
        self.assertNotIn("secret-a", str(self.client.get("/v1/capabilities").json()))

    def test_provider_order_is_deterministic(self):
        env = {
            "OQAB_OPENROUTER_API_KEY": "a", "OQAB_OPENROUTER_MODEL": "a-model",
            "OQAB_GROQ_API_KEY": "b", "OQAB_GROQ_MODEL": "b-model",
            "OQAB_AI_PROVIDER_ORDER": "groq,openai,openrouter",
            "OQAB_OPENAI_API_KEY": "c", "OQAB_OPENAI_MODEL": "c-model",
        }
        with patch.dict(os.environ, env, clear=False):
            self.assertEqual([p["id"] for p in ordered_providers()], ["groq", "openai", "openrouter"])

    def test_original_logo_asset_is_served(self):
        response = self.client.get("/oqab-logo.webp")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("content-type"), "image/webp")


if __name__ == "__main__":
    unittest.main()

    def test_openai_provider_is_registered(self):
        env = {
            "OQAB_OPENAI_API_KEY": "test-openai-key",
            "OQAB_OPENAI_MODEL": "gpt-4.1-mini",
            "OQAB_OPENROUTER_API_KEY": "",
            "OQAB_OPENROUTER_MODEL": "",
            "OQAB_GROQ_API_KEY": "",
            "OQAB_GROQ_MODEL": "",
            "OQAB_GEMINI_API_KEY": "",
            "OQAB_GEMINI_MODEL": "",
            "OQAB_MISTRAL_API_KEY": "",
            "OQAB_MISTRAL_MODEL": "",
            "OQAB_CEREBRAS_API_KEY": "",
            "OQAB_CEREBRAS_MODEL": "",
            "OQAB_MODEL_BASE_URL": "",
            "OQAB_MODEL_API_KEY": "",
            "OQAB_MODEL_NAME": "",
        }
        with patch.dict(os.environ, env, clear=False):
            registry = provider_registry()
        openai = next(p for p in registry if p["id"] == "openai")
        self.assertEqual(openai["base_url"], "https://api.openai.com/v1")
        self.assertEqual(openai["model"], "gpt-4.1-mini")
        self.assertNotIn("test-openai-key", str(self.client.get("/v1/capabilities").json()))
