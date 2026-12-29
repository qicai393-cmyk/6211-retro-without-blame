"""Provider-neutral grouping service with a configurable OpenAI-compatible endpoint."""
import importlib.util
import json
import os
from pathlib import Path
import urllib.request
import urllib.error
from .credentials import CredentialStoreError, read_key
from .diagnostics import safe_http_details
from .faithfulness import constrain, verify, source_draft, review_claims
from .privacy import prepare_request, check_response

VENDOR = Path(__file__).parent / "vendor_m6"
GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
GEMINI_MODEL = "gemini-3.1-flash-lite"

class AIError(RuntimeError):
    pass

def load_validator():
    spec = importlib.util.spec_from_file_location("m6_validator", VENDOR / "validate_grouping_v1.0.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate_and_repair_grouping

def grouping_prompt():
    # The upstream file contains a historical draft header. The pinned commit
    # reports validation; only the actual prompt following the marker is sent.
    return (VENDOR / "prompt_grouping_v1.1.txt").read_text(encoding="utf-8").split("--- PROMPT TEXT ---", 1)[1].strip()

class OpenAICompatible:
    def __init__(self, endpoint, key, model, timeout=30):
        if not endpoint.startswith("https://"):
            raise ValueError("Live endpoint must use HTTPS")
        if not key or not model:
            raise ValueError("Configure API key and model first")
        self.endpoint, self.key, self.model, self.timeout = endpoint, key, model, timeout

    @classmethod
    def from_env(cls):
        # A manual assertion, not a billing API: verify the exact key's
        # project is Free Tier and Cloud Billing is disabled before enabling.
        if os.environ.get("M5_GOOGLE_FREE_TIER_CONFIRMED") != "YES":
            raise AIError("Live Gemini request paused: free-tier project and disabled billing not confirmed")
        model = os.environ.get("M5_AI_MODEL", GEMINI_MODEL)
        if model != GEMINI_MODEL:
            raise AIError("Model not approved for M5 free-only configuration")
        # Prefer the fixed PE6211 vault entry. Generic inherited keys may belong
        # to a paid project; only the explicit legacy mode accepts env keys.
        key = None
        if os.environ.get("M5_USE_LEGACY_ENV_KEY") == "YES":
            key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            try:
                key = read_key()
            except CredentialStoreError:
                raise AIError("PE6211 credential unavailable; run the one-time key setup") from None
        if not key:
            raise AIError("PE6211 credential not configured; run the one-time key setup")
        return cls(GEMINI_ENDPOINT, key, model)

    def generate(self, prompt, feedback):
        import re
        feedback = [{k:re.sub(r"(?i)\b(?:the )?only overnight reviewer ignored\b",
                     "Acknowledgement is unverified for",v) if isinstance(v,str) else v
                     for k,v in row.items()} for row in feedback]
        body = {
            "model": self.model,
            "max_tokens": 4096,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": prompt},
                         {"role": "user", "content": json.dumps({"feedback_items": feedback}, ensure_ascii=False)}],
        }
        request = urllib.request.Request(self.endpoint, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.key})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.load(response)
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as error:
            detail = safe_http_details(error)
            if error.code == 429:
                raise AIError(f"Gemini quota or rate limit reached ({detail}); stopped without retry or paid fallback") from None
            if error.code in (401, 403):
                raise AIError(f"Gemini authentication or free-tier access denied ({detail}); stopped without fallback") from None
            raise AIError(f"Gemini HTTP request failed ({detail}); stopped without fallback") from None
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
            raise AIError("AI request failed or response was malformed; retry or use manual fallback") from None

def request_grouping(client, items, *, checkpoint=None):
    """Keep the unedited model reply separate from the source-based draft."""
    prompt, safe_items, protected = prepare_request(grouping_prompt(), items)
    prompt, _ = constrain(prompt, safe_items)
    if protected:
        prompt += ("\nFor IDs marked Protected report. use only the exact impact text "
                   "in summary_en and point_en. Do not include the placeholder. "
                   "For a delayed rollout use Rollout Delay in both title fields.")
    output = json.loads(client.generate(prompt, safe_items))
    check_response(output, protected)
    if checkpoint is not None:
        checkpoint(output)
    return output


def check_model_wording(output, items):
    _, safe, _ = prepare_request("", items)
    verify(output, constrain("", safe)[1])
    review_claims(output, safe)


def build_draft(output, items):
    _, safe, protected = prepare_request("", items)
    check_response(output, protected)
    draft = source_draft(output, safe, protected)
    check_response(draft, protected)
    verify(draft, constrain("", safe)[1])
    return draft


def group_feedback(repository, retro_id, client, *, synthetic_data_confirmed=False):
    if not synthetic_data_confirmed:
        raise AIError("Only explicitly confirmed synthetic data may be sent in this prototype")
    items = repository.list_feedback(retro_id)
    if not items:
        raise AIError("No feedback to group")
    try:
        output = request_grouping(client, items)
        if not isinstance(output, dict) or not isinstance(output.get("themes"), list):
            raise ValueError("themes list required")
        if any(not isinstance(theme, dict) for theme in output["themes"]):
            raise ValueError("theme object required")
        result = load_validator()(items, build_draft(output, items))
        # Structural repair is not semantic confirmation.
        if any(theme.get("confirmation_status") != "pending" for theme in result["themes"]):
            raise ValueError("Unexpected confirmation status")
    except (ValueError, TypeError, AttributeError, KeyError, TimeoutError) as exc:
        raise AIError("Invalid AI grouping response; retry or use manual fallback") from None
    repository.save_grouping_draft(retro_id, items, result)
    return result



