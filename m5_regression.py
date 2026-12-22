"""Replay archived synthetic examples by default. Explicit live mode runs one set."""
import argparse, json, time
from pathlib import Path
from M5_backend.ai import OpenAICompatible, grouping_prompt, load_validator, AIError

SETS = {"tuning": ("feedback_tuning_FB01_FB15.json","tuning_output_v1.1.json",1,15),
        "blind": ("feedback_blind_test_FB22_FB29.json","blind_output_v1.1_FB22_FB29_tester.json",22,29)}

def run(name, client=None):
    folder = Path(__file__).parent / "M6_grouping"
    source, archived, start, end = SETS[name]
    items = json.loads((folder/source).read_text(encoding="utf-8-sig"))
    expected = {f"FB{i:02}" for i in range(start,end+1)}
    if len(items)!=len(expected) or {x["id"] for x in items} != expected:
        raise ValueError("Unexpected dataset")
    latency = None
    if client is None:
        raw = (folder/archived).read_text(encoding="utf-8-sig")
    else:
        prompt = grouping_prompt()
        before = time.perf_counter()
        raw = client.generate(prompt, items)
        latency = round(1000*(time.perf_counter()-before))
    response = json.loads(raw)
    if not isinstance(response.get("themes"),list) or not response["themes"]:
        raise ValueError("Missing themes")
    result = load_validator()(items,response)
    if {i for t in result["themes"] for i in t["feedback_ids"]} != expected or any(
            t["confirmation_status"]!="pending" for t in result["themes"]):
        raise ValueError("Coverage or review status failed")
    return dict(dataset=name,mode="replay" if client is None else "live",latency_ms=latency,
                validated=result,raw=json.loads(raw))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",choices=SETS)
    args=parser.parse_args()
    try:
        for name in ([args.live] if args.live else SETS):
            client=None
            if args.live:
                if input("Verify synthetic input, free quota and no paid billing. Type VERIFIED-FREE-PE6211: ")!="VERIFIED-FREE-PE6211":
                    raise SystemExit("Cancelled")
                client=OpenAICompatible.from_env()
            record=run(name,client)
            if client:
                import tempfile
                with tempfile.NamedTemporaryFile(mode="w",dir=Path.home(),prefix="PE6211_"+name+"_",suffix=".json",delete=False,encoding="utf8") as f:
                    json.dump(record,f,ensure_ascii=False,indent=2)
                    print("Saved in home folder",Path(f.name).name)
            result=record["validated"]
            print(name,record["mode"],len(result["themes"]),"themes",len(result["warnings"]),"warnings")
    except (AIError,ValueError,KeyError,TypeError,AttributeError,OSError):
        raise SystemExit("Stopped. Check input, access or response. No retry.")
