"""Run validate_grouping_v1.0.py against saved raw outputs (no changes to the validator)."""
import io, json, contextlib, importlib.util, sys
spec = importlib.util.spec_from_file_location("v", "validate_grouping_v1.0.py")
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
runs = [("feedback_tuning_FB01_FB15.json","tuning_output_raw.json","validation_report_tuning_v1.0.txt"),
        ("feedback_blind_test_FB16_FB21.json","blind_output_raw.json","validation_report_blind_v1.0.txt")]
for inp,out,rep in runs:
    items=json.load(open(inp,encoding="utf-8")); raw=json.load(open(out,encoding="utf-8"))
    res=v.validate_and_repair_grouping(items,raw)
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf): v.print_source_check(items,res)
    # extra structural checks the validator does not report
    ids=[i["id"] for i in items]; seen=[f for t in raw["themes"] for f in t["feedback_ids"]]
    extra=[]
    extra.append(f"each input ID exactly once at theme level: {sorted(seen)==sorted(ids)}")
    extra.append(f"all confirmation_status == pending (raw): {all(t.get('confirmation_status')=='pending' for t in raw['themes'])}")
    extra.append(f"sub_point IDs subset of theme IDs (raw): {all(set(s['feedback_ids'])<=set(t['feedback_ids']) for t in raw['themes'] for s in t['sub_points'])}")
    extra.append(f"title word counts (raw): {[len(t['theme_title_en'].split()) for t in raw['themes']]} (target 2-5)")
    blob=json.dumps(raw,ensure_ascii=False)
    leaks=[k for k in ["Alex","Chen","alex.chen","example.invalid","12 May","only person"] if k.lower() in blob.lower()]
    extra.append(f"identity string leak check (FB15 keys): {leaks or 'none found'}")
    open(rep,"w",encoding="utf-8").write("# Validator output (repair aid, structural only)\n"+buf.getvalue()+"\n\n# Extra structural checks (run_validation.py)\n"+"\n".join("- "+e for e in extra)+"\n\nNote: structural only; semantic review is in error_log_v1.0.csv and needs human confirmation.\n")
    print(rep, "| warnings:", res["warnings"] or "NONE"); print("\n".join(extra)); print()
