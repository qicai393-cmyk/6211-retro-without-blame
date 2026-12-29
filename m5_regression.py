"""Replay archived synthetic examples by default. Explicit live mode runs one set."""
import argparse, hashlib, json, tempfile, time
from pathlib import Path
from M5_backend.ai import OpenAICompatible, check_model_wording, build_draft, request_grouping, load_validator, AIError

SETS = {"tuning": ("feedback_tuning_FB01_FB15.json","tuning_output_v1.1.json",1,15),
        "blind": ("feedback_blind_test_FB22_FB29.json","blind_output_v1.1_FB22_FB29_tester.json",22,29)}

def run(name, client=None, *, saved=False, checkpoint=None):
    if saved and (client is not None or name not in SETS):
        raise ValueError('Saved replay cannot use a live client or target')
    folder = Path(__file__).parent / "M6_grouping"
    source, archived, start, end = SETS["tuning" if name == "target" else name]
    items = json.loads((folder/source).read_text(encoding="utf-8-sig"))
    expected = {f"FB{i:02}" for i in range(start,end+1)}
    if len(items)!=len(expected) or {x["id"] for x in items} != expected:
        raise ValueError("Unexpected dataset")
    if name == "target":
        if client is None:
            raise ValueError("Target requires a client")
        expected = {"FB15"}
        items = [item for item in items if item["id"] in expected]
    latency = None
    if saved:
        path = folder.parent / "evidence" / "M5" / f"live_ea2885f_{name}.json"
        response = json.loads(path.read_bytes())["raw"]
    elif client is None:
        response = json.loads((folder/archived).read_text(encoding="utf-8-sig"))
    else:
        before = time.perf_counter()
        response = request_grouping(client, items, checkpoint=checkpoint)
        latency = round(1000*(time.perf_counter()-before))
    if not isinstance(response.get("themes"),list) or not response["themes"]:
        raise ValueError("Missing themes")
    wording = "not checked"
    if saved or client is not None:
        try:
            check_model_wording(response, items)
            wording = "no rule triggered"
        except ValueError:
            wording = "review required"
    draft = build_draft(response, items) if saved or client is not None else response
    result = load_validator()(items, draft)
    if (saved or client is not None) and result["warnings"]:
        raise ValueError("Check structural warnings before accepting the draft")
    if {i for t in result["themes"] for i in t["feedback_ids"]} != expected or any(
            t["confirmation_status"]!="pending" for t in result["themes"]):
        raise ValueError("Coverage or review status failed")
    mode = "replay_ea2885f" if saved else ("live" if client is not None else "replay")
    return dict(dataset=name, mode=mode, latency_ms=latency, raw=response,
                raw_wording=wording,
                draft=draft, validated=result)


def save_record(folder, record):
    """Write a new dataset once and checksum the files in this run."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    name = record["dataset"]
    if name not in (*SETS, "target"):
        raise ValueError("Unknown dataset")
    path = folder / (name + ".json")
    if path.exists():
        raise FileExistsError(path)
    for other in folder.glob("*.json"):
        if json.loads(other.read_bytes())["mode"] != record["mode"]:
            raise ValueError("Keep live and replay evidence separate")
    data = json.dumps(record, ensure_ascii=False, indent=2).encode("utf8")
    with path.open("xb") as f:
        f.write(data)
    lines = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name
             for p in sorted(folder.glob("*.json"))]
    (folder / "SHA256SUMS").write_bytes(("\n".join(lines) + "\n").encode("ascii"))
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", choices=[*SETS, "target"])
    mode.add_argument("--saved", action="store_true", help="Recheck the saved ea2885f replies offline")
    parser.add_argument("--out", type=Path, help="New directory for this run")
    args = parser.parse_args()
    try:
        for name in ([args.live] if args.live else SETS):
            client = None
            if args.out and (args.out / (name + ".json")).exists():
                raise SystemExit("Output already exists. Choose another directory.")
            if args.live:
                if input("Verify synthetic input, free quota and no paid billing. Type VERIFIED-FREE-PE6211: ") != "VERIFIED-FREE-PE6211":
                    raise SystemExit("Cancelled")
                client = OpenAICompatible.from_env()
            record = run(name, client, saved=args.saved)
            if args.out or client:
                folder = args.out or Path(tempfile.mkdtemp(dir=Path.home(), prefix="PE6211_"))
                print("Saved", save_record(folder, record))
            result = record["validated"]
            print(name, record["mode"], len(result["themes"]), "themes", len(result["warnings"]), "warnings")
    except (AIError, ValueError, KeyError, TypeError, AttributeError, OSError):
        raise SystemExit("Stopped. Check input, access or response. No retry.")
