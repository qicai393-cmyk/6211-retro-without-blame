import io
import json
import unittest
from unittest.mock import patch
import urllib.error
from M5_backend.diagnostics import safe_http_details
from M5_backend.ai import GEMINI_MODEL
from M5_backend.diagnose_pe6211_api import model_check

class TestSafeDiagnostics(unittest.TestCase):
    def test_compatible_error_array_and_redaction(self):
        body = [{"error":{"status":"INVALID_ARGUMENT","message":"secret-not-for-log",
                 "details":[{"reason":"API_KEY_INVALID"},{"reason":"secret-not-for-log"}]}}]
        error = urllib.error.HTTPError("https://example.invalid", 400, "", {}, io.BytesIO(json.dumps(body).encode()))
        result = safe_http_details(error)
        self.assertEqual(result, "HTTP 400 / INVALID_ARGUMENT / API_KEY_INVALID")
        self.assertNotIn("secret", result)

    def test_metadata_get_has_header_not_url_and_no_generation(self):
        response = io.BytesIO(json.dumps({"name":"models/" + GEMINI_MODEL}).encode())
        with patch("urllib.request.urlopen", return_value=response) as send:
            self.assertEqual(model_check("fictional-key"), "MODEL_METADATA_AVAILABLE")
            req = send.call_args.args[0]
            self.assertEqual(req.method, "GET")
            self.assertNotIn("fictional-key", req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"), "fictional-key")
            self.assertIsNone(req.data)
            send.assert_called_once()

    def test_metadata_failure_no_retry(self):
        error = urllib.error.HTTPError("https://example.invalid", 503, "", {}, io.BytesIO(b"invalid body"))
        with patch("urllib.request.urlopen", side_effect=error) as send:
            self.assertEqual(model_check("fictional-key"), "MODEL_METADATA_FAILED: HTTP 503")
            send.assert_called_once()

if __name__ == "__main__":
    unittest.main()

