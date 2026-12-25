"""Offline tests: simulated Windows Credential Manager, no secret or network."""
import ctypes
import unittest
from unittest.mock import patch, MagicMock
from M5_backend import credentials
from M5_backend.ai import AIError, OpenAICompatible, GEMINI_MODEL

class TestCredentials(unittest.TestCase):
    def test_write_uses_current_user_local_generic_target(self):
        api = MagicMock()
        def check_write(ptr, flags):
            entry = ctypes.cast(ptr, ctypes.POINTER(credentials.Credential)).contents
            self.assertEqual(entry.TargetName, credentials.TARGET)
            self.assertEqual(entry.Persist, credentials.CRED_PERSIST_LOCAL_MACHINE)
            self.assertEqual(entry.Type, credentials.CRED_TYPE_GENERIC)
            self.assertEqual(ctypes.string_at(entry.CredentialBlob, entry.CredentialBlobSize), b"mock-only")
            self.assertEqual(flags, 0)
            return 1
        api.CredWriteW.side_effect = check_write
        with patch.object(credentials, "_api", return_value=api):
            credentials.store_key("mock-only")
        api.CredWriteW.assert_called_once()

    def test_read_and_free_returned_buffer(self):
        api = MagicMock()
        blob = (ctypes.c_ubyte * 9).from_buffer_copy(b"mock-only")
        credential = credentials.Credential(CredentialBlob=blob, CredentialBlobSize=9)
        def read(target, type_, flags, out):
            self.assertEqual(target, credentials.TARGET)
            ctypes.cast(out, ctypes.POINTER(ctypes.POINTER(credentials.Credential)))[0] = ctypes.pointer(credential)
            return 1
        api.CredReadW.side_effect = read
        with patch.object(credentials, "_api", return_value=api):
            self.assertEqual(credentials.read_key(), "mock-only")
        api.CredFree.assert_called_once()

    def test_missing_credential_returns_none(self):
        api = MagicMock()
        api.CredReadW.return_value = 0
        with patch.object(credentials, "_api", return_value=api), patch.object(ctypes, "get_last_error", return_value=1168, create=True):
            self.assertIsNone(credentials.read_key())

    def test_credential_write_failure_never_prints_key(self):
        api = MagicMock()
        api.CredWriteW.return_value = 0
        with patch.object(credentials, "_api", return_value=api):
            with self.assertRaisesRegex(credentials.CredentialStoreError, "Windows refused"):
                credentials.store_key("mock-only")

    def test_cannot_read_key_without_free_gate(self):
        with patch.dict("os.environ", {}, clear=True), patch("M5_backend.ai.read_key") as read, patch("urllib.request.urlopen") as send:
            with self.assertRaises(AIError):
                OpenAICompatible.from_env()
            read.assert_not_called()
            send.assert_not_called()

    def test_configured_key_reused(self):
        with patch.dict("os.environ", {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES"}, clear=True), patch("M5_backend.ai.read_key", return_value="mock-only") as read:
            for _ in range(2):
                client = OpenAICompatible.from_env()
                self.assertEqual(client.key, "mock-only")
                self.assertEqual(client.model, GEMINI_MODEL)
            self.assertEqual(read.call_count, 2)

    def test_inherited_unrelated_key_is_ignored(self):
        env = {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES", "GEMINI_API_KEY": "unrelated-mock"}
        with patch.dict("os.environ", env, clear=True), patch("M5_backend.ai.read_key", return_value="mock-only"):
            self.assertEqual(OpenAICompatible.from_env().key, "mock-only")

    def test_no_key_stops(self):
        with patch.dict("os.environ", {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES"}, clear=True), patch("M5_backend.ai.read_key", return_value=None), patch("urllib.request.urlopen") as send:
            with self.assertRaisesRegex(AIError, "not configured"):
                OpenAICompatible.from_env()
            send.assert_not_called()

    def test_wrong_model_blocks_before_reading(self):
        with patch.dict("os.environ", {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES", "M5_AI_MODEL": "other-model"}, clear=True), patch("M5_backend.ai.read_key") as read:
            with self.assertRaises(AIError):
                OpenAICompatible.from_env()
            read.assert_not_called()

if __name__ == "__main__":
    unittest.main()

