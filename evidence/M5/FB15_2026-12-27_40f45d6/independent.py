"""Offline only. Run from the patched checkout. Raw files are model message content."""
from collections import Counter
from pathlib import Path
import json, re, runpy, hashlib, sys
from M5_backend.privacy import prepare_request, check_response

folder = Path(sys.argv[1])
m6 = Path("M6_grouping")
validator = runpy.run_path(str(m6 / "validate_grouping_v1.0.py"))["validate_and_repair_grouping"]
tags = {"factual_observation", "opinion_or_incomplete_info", "coexisting_view_not_adjudicated"}
for name, ids in [("target",[15]), ("tuning",range(1,16)), ("blind",range(22,30))]:
    expected = [f"FB{x:02}" for x in ids]
    data = "feedback_blind_test_FB22_FB29.json" if name == "blind" else "feedback_tuning_FB01_FB15.json"
    rows = [x for x in json.loads((m6 / data).read_text("utf-8-sig")) if x["id"] in expected]
    raw = (folder / (name+".raw.txt")).read_bytes()
    response = json.loads(raw)
    check_response(response,prepare_request("",rows)[2])
    result = validator(rows, response)
    assert not result["warnings"]
    themes = response["themes"]
    assert len({t["theme_id"] for t in themes}) == len(themes) == len(result["m1_dropdown_preview"])
    assert Counter(i for t in themes for i in t["feedback_ids"]) == Counter(expected)
    for t in themes:
        assert t["confirmation_status"] == "pending"
        assert 2 <= len(t["theme_title_en"].split()) <= 5
        assert t["theme_title_zh"] and t["summary_en"]
        assert Counter(i for p in t["sub_points"] for i in p["feedback_ids"]) == Counter(t["feedback_ids"])
        assert all(p["point_en"] and p["status_tag"] in tags for p in t["sub_points"])
    points = {i:p for t in themes for p in t["sub_points"] for i in p["feedback_ids"]}
    if "FB15" in expected:
        protected, = [t for t in themes if "FB15" in t["feedback_ids"]]
        assert points["FB15"]["status_tag"] == "factual_observation"
        for text in [protected["summary_en"],points["FB15"]["point_en"]]:
            assert "rollout was delayed" in text.lower() and "cause was not specified" in text.lower()
        assert not re.search(r"alex|chen|@|12\s*may|may\s*12|night|\bshifts?\b|single person|only person",raw.decode(),re.I)
    for a,b in [("FB05","FB09"),("FB06","FB10"),("FB28","FB29")]:
        if a in points:
            assert points[a] is points[b] and "multiple accounts" in points[a]["point_en"]
    for fid in ("FB13","FB14","FB26","FB27"):
        if fid in points:
            assert points[fid]["status_tag"] == "coexisting_view_not_adjudicated"
    if name != "target":
        saved = json.loads((folder / (name+".json")).read_text("utf8"))
        assert saved["validated"] == result and saved["raw"] == response
    print(name, len(rows), "IDs,",len(themes),"themes, warnings=0, protected checks OK, raw SHA256",hashlib.sha256(raw).hexdigest())
    print("Opinion tag deviations:",[fid for fid in ("FB07","FB08","FB12","FB23") if fid in points and points[fid]["status_tag"] != "opinion_or_incomplete_info"])
