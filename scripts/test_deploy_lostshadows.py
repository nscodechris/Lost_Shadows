from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.conf import settings
from lost_shadows.range_support import byte_range
from lost_shadows.production_views import music
from django.test import RequestFactory

class ProductionDeploymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game", verbosity=0)
        cls.user = get_user_model().objects.create_user("deploy-check", password="not-production-secret")

    def test_health(self):
        response = self.client.get("/healthz/", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_cookie_and_proxy_configuration(self):
        self.assertFalse(settings.DEBUG)
        self.assertEqual(settings.SESSION_COOKIE_NAME, "lostshadows_sessionid")
        self.assertEqual(settings.CSRF_COOKIE_NAME, "lostshadows_csrftoken")
        self.assertTrue(settings.SESSION_COOKIE_SECURE and settings.CSRF_COOKIE_SECURE)
        self.assertEqual(self.client.get("/", HTTP_HOST=settings.HOST,
                                        HTTP_X_FORWARDED_PROTO="https").status_code, 200)
        self.assertEqual(self.client.get("/", HTTP_HOST=settings.HOST).status_code, 301)
        self.assertEqual(self.client.get("/", HTTP_HOST="untrusted.invalid").status_code, 400)

    def test_range_and_auth(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "track.mp3"
            f.write_bytes(b"0123456789")
            with patch("game.soundtrack.generated_path", return_value=f):
                self.assertEqual(self.client.get("/music/town/", secure=True, HTTP_HOST="localhost").status_code, 302)
                self.client.force_login(self.user)
                response = self.client.get("/music/town/", secure=True, HTTP_HOST="localhost", HTTP_RANGE="bytes=0-1")
                self.assertEqual(response.status_code, 206)
                self.assertEqual(response["Content-Range"], "bytes 0-1/10")
                self.assertEqual(b"".join(response.streaming_content), b"01")
                response.close()
                response = self.client.get("/music/town/", secure=True, HTTP_HOST="localhost", HTTP_RANGE="bytes=100-")
                self.assertEqual(response.status_code, 416)

    def test_parser(self):
        self.assertEqual(byte_range("bytes=-3", 10), (7,9))
        self.assertEqual(byte_range("bytes=2-", 10), (2,9))
        self.assertEqual(byte_range("bytes=0-100", 10), (0,9))
        for bad in ("bytes=4-3", "bytes=-0", "bytes=0-1,4-5", "bytes=10-"):
            with self.assertRaises(ValueError):
                byte_range(bad, 10)
