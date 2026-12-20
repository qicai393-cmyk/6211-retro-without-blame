"""One metadata-only GET, no generation, no secret in output or URL."""
import json
from pathlib import Path
import sys
import urllib.request
import urllib.error
from M5_backend.credentials import read_key, CredentialStoreError
from M5_backend.ai import GEMINI_MODEL
from M5_backend.diagnostics import safe_http_details

def model_check(key):
    request = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/" + GEMINI_MODEL,
        headers={"x-goog-api-key": key}, method="GET"
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.load(response)
        if not isinstance(data, dict) or data.get("name") != "models/" + GEMINI_MODEL:
            return "MODEL_METADATA_UNEXPECTED"
        return "MODEL_METADATA_AVAILABLE"
    except urllib.error.HTTPError as error:
        return "MODEL_METADATA_FAILED: " + safe_http_details(error)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, TypeError):
        return "MODEL_METADATA_FAILED: connection or invalid response"

def main():
    print("PE6211 M5 | Gemini model metadata diagnostic")
    print("This sends one model-info GET only, not a text generation request.")
    print("Confirm the stored key belongs to PE6211 Free Tier (no paid billing).")
    if not sys.stdin.isatty() or "--one-click-metadata-only" not in sys.argv:
        print("Use the local DIAGNOSE launcher. No request sent.")
        return 1
    try:
        key = read_key()
        if not key:
            status = "PE6211_CREDENTIAL_NOT_CONFIGURED"
        else:
            status = model_check(key)
            del key
    except CredentialStoreError:
        status = "PE6211_CREDENTIAL_READ_UNAVAILABLE"
    output = Path(__file__).resolve().parent.parent / "evidence" / "M5" / "gemini_diagnostic_status.txt"
    output.write_text(status + "\nNO_GENERATION_REQUEST_SENT\n", encoding="ascii")
    print(status)
    print("NO_GENERATION_REQUEST_SENT")
    return 0 if status == "MODEL_METADATA_AVAILABLE" else 1

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nInterrupted. No automatic retry.")
        raise SystemExit(1)


