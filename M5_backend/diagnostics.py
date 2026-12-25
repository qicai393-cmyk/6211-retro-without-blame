"""Redacted HTTP diagnostics. Never retain provider error text or raw bodies."""
import json

STATUSES = {
    "INVALID_ARGUMENT", "FAILED_PRECONDITION", "UNAUTHENTICATED",
    "PERMISSION_DENIED", "NOT_FOUND", "RESOURCE_EXHAUSTED", "INTERNAL",
    "UNAVAILABLE", "DEADLINE_EXCEEDED", "CANCELLED", "UNKNOWN",
}
REASONS = {
    "API_KEY_INVALID", "API_KEY_SERVICE_BLOCKED", "API_KEY_HTTP_REFERRER_BLOCKED",
    "API_KEY_IP_ADDRESS_BLOCKED", "API_KEY_ANDROID_APP_BLOCKED",
    "API_KEY_IOS_APP_BLOCKED", "API_KEY_EXPIRED", "API_KEY_NOT_FOUND",
    "SERVICE_DISABLED", "BILLING_DISABLED", "CONSUMER_INVALID",
    "RATE_LIMIT_EXCEEDED", "QUOTA_EXCEEDED", "ACCESS_TOKEN_SCOPE_INSUFFICIENT",
}
def safe_http_details(error):
    code = error.code if isinstance(error.code, int) and 100 <= error.code <= 599 else 0
    labels = [f"HTTP {code}"]
    try:
        if error.fp is None:
            return " / ".join(labels)
        payload = json.loads(error.read(65536))
        if isinstance(payload, list):
            payload = payload[0] if payload else {}
        obj = payload.get("error", {}) if isinstance(payload, dict) else {}
        if isinstance(obj, dict):
            status = obj.get("status")
            if isinstance(status, str) and status in STATUSES:
                labels.append(status)
            details = obj.get("details", [])
            if isinstance(details, list):
                for detail in details:
                    reason = detail.get("reason") if isinstance(detail, dict) else None
                    if isinstance(reason, str) and reason in REASONS and reason not in labels:
                        labels.append(reason)
    except (OSError, TypeError, ValueError, AttributeError, IndexError):
        pass
    finally:
        try:
            error.close()
        except Exception:
            pass
    return " / ".join(labels)
