"""Runnable M6 grouping prototype: read JSON -> call LLM -> validate -> write JSON.

This is the reusable function the M6->M5 interface (section 6, question 1) called for.
M6 provides the call path and validation; M5 decides when to call it and owns the
API key, endpoint, deployment and the single run entry point.

Dependencies: Python 3 standard library only (urllib, json, argparse). No pip install.

Two modes:
  live  - POST to an OpenAI-compatible chat-completions endpoint.
  mock  - feed a saved assistant reply through the exact same parse/validate path
          without any API key. Use this to verify the pipeline offline.

Non-JSON and failure handling (interface section 6, question 2):
  * fenced ```json blocks are unwrapped; leading/trailing prose is stripped by
    locating the first balanced {...} object in the reply.
  * on a malformed object the prototype retries up to --max-retries times, then
    writes the raw reply to <output>.raw.txt and exits non-zero. It never passes
    unparsed text to the validator.
  * HTTP / timeout errors are retried with a short linear backoff; the last
    error is reported. --timeout is in seconds.
  * validator warnings are NEVER swallowed: they are printed and saved next to
    the validated output. Structural repair is the validator's job; semantics
    still need human confirmation.

Example (offline, no key):
  python grouping_client.py --items feedback_tuning_FB01_FB15.json \
      --prompt prompt_grouping_v1.1.txt --mode mock \
      --mock-output tuning_output_v1.1.json --out validated_demo.json

Example (live, OpenAI-compatible endpoint):
  export GROUPING_API_KEY=...   # or pass --api-key-env NAME
  python grouping_client.py --items feedback_blind_test_FB22_FB29.json \
      --prompt prompt_grouping_v1.1.txt --mode live \
      --endpoint https://api.openai.com/v1/chat/completions --model gpt-4o-mini \
      --out validated_demo.json
"""

import argparse
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.request


def load_validator(path):
    """Load validate_grouping_v1.0.py by path (kept unmodified)."""
    spec = importlib.util.spec_from_file_location("m6_validator", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_messages(prompt_text, items):
    """Assemble the exact user message: prompt text + feedback JSON only.

    No labels, expected groupings or tuning output are included (blind-safe).
    """
    payload = json.dumps(items, ensure_ascii=False, indent=2)
    return [
        {
            "role": "user",
            "content": prompt_text.strip() + "\n\nINPUT FEEDBACK JSON:\n" + payload,
        }
    ]


def extract_json_object(text):
    """Return the first balanced JSON object in a reply, or raise ValueError.

    Handles ```json fences and prose before/after the object.
    """
    if not isinstance(text, str):
        raise ValueError("LLM reply is not text")
    body = text.strip()
    if body.startswith("```"):
        body = body[3:]
        if body.lower().startswith("json"):
            body = body[4:]
        body = body.strip()
        if body.endswith("```"):
            body = body[:-3].strip()
    start = body.find("{")
    if start < 0:
        raise ValueError("no JSON object found in reply")
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(body)):
        ch = body[i]
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(body[start : i + 1])
    raise ValueError("unbalanced JSON object in reply")


def call_endpoint(messages, endpoint, model, api_key, timeout):
    """Single OpenAI-compatible chat-completions POST. Returns reply text."""
    request_body = json.dumps(
        {"model": model, "messages": messages, "temperature": 0}
    ).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=request_body,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def get_grouping(messages, args):
    """Fetch and parse a grouping object, with retry. Returns (obj, raw_replies)."""
    raw_replies = []
    last_error = None
    for attempt in range(1, args.max_retries + 1):
        try:
            if args.mode == "mock":
                with open(args.mock_output, encoding="utf-8") as fh:
                    text = fh.read()
            else:
                text = call_endpoint(
                    messages, args.endpoint, args.model, args.api_key, args.timeout
                )
            raw_replies.append(text)
            obj = extract_json_object(text)
            if not isinstance(obj, dict) or "themes" not in obj:
                raise ValueError("parsed JSON has no 'themes' object")
            return obj, raw_replies
        except (ValueError, KeyError, urllib.error.URLError, OSError) as exc:
            last_error = exc
            print(
                "attempt %d/%d failed: %s: %s" % (attempt, args.max_retries, type(exc).__name__, exc),
                file=sys.stderr,
            )
            if attempt < args.max_retries:
                time.sleep(attempt)  # linear backoff: 1s, 2s, ...
    # Preserve the raw reply for diagnosis; never hand unparsed text to the validator.
    with open(args.out + ".raw.txt", "w", encoding="utf-8") as fh:
        fh.write("\n\n=== ATTEMPT SEPARATOR ===\n\n".join(raw_replies))
    print("raw replies saved to", args.out + ".raw.txt", file=sys.stderr)
    raise RuntimeError(
        "could not obtain a valid grouping JSON after %d attempts: %s"
        % (args.max_retries, last_error)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--items", required=True, help="input feedback JSON (list)")
    parser.add_argument("--prompt", required=True, help="prompt text file (v1.0 or v1.1)")
    parser.add_argument("--out", required=True, help="validated grouping JSON output path")
    parser.add_argument("--validator", default="validate_grouping_v1.0.py")
    parser.add_argument("--mode", choices=["live", "mock"], default="mock")
    parser.add_argument(
        "--mock-output",
        help="saved assistant reply to feed through the pipeline in mock mode",
    )
    parser.add_argument(
        "--endpoint",
        default=os.environ.get("GROUPING_ENDPOINT", "https://api.openai.com/v1/chat/completions"),
    )
    parser.add_argument("--model", default=os.environ.get("GROUPING_MODEL", "gpt-4o-mini"))
    parser.add_argument(
        "--api-key-env",
        default="GROUPING_API_KEY",
        help="name of the environment variable holding the API key",
    )
    parser.add_argument("--timeout", type=float, default=60.0, help="HTTP timeout, seconds")
    parser.add_argument("--max-retries", type=int, default=3)
    args = parser.parse_args(argv)

    if args.mode == "mock" and not args.mock_output:
        parser.error("--mock-output is required in mock mode")
    if args.mode == "live" and not os.environ.get(args.api_key_env):
        parser.error("live mode needs an API key in env var " + args.api_key_env)
    args.api_key = os.environ.get(args.api_key_env, "")

    with open(args.items, encoding="utf-8") as fh:
        items = json.load(fh)
    with open(args.prompt, encoding="utf-8") as fh:
        prompt_text = fh.read()
    # Only the section after the prompt text marker is the actual instruction.
    if "--- PROMPT TEXT ---" in prompt_text:
        prompt_text = prompt_text.split("--- PROMPT TEXT ---", 1)[1]

    messages = build_messages(prompt_text, items)
    obj, raw_replies = get_grouping(messages, args)

    validator = load_validator(args.validator)
    result = validator.validate_and_repair_grouping(items, obj)

    out_obj = {
        "themes": result["themes"],
        "m1_dropdown_preview": result["m1_dropdown_preview"],
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out_obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    warn_path = args.out + ".warnings.txt"
    with open(warn_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(result["warnings"] or ["NONE"]) + "\n")

    print("wrote", args.out, "(", len(result["themes"]), "themes )")
    print("wrote", warn_path)
    print("validator warnings:", result["warnings"] or "NONE")
    print("NOTE: validator checks structure only; semantic review still needs human confirmation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
