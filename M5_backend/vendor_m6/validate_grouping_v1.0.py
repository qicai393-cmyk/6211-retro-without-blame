import json
from typing import Any, Dict, List, Set


def validate_and_repair_grouping(
    feedback_items: List[Dict[str, str]],
    llm_output: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Validates LLM grouping output against input feedback IDs (FB01, FB02...).
    - Removes hallucinated/non-existent feedback IDs.
    - Backfills any omitted input feedback IDs into a fallback theme.
    - Attaches explicit warnings for every automated repair.
    - Forces confirmation_status = "pending" until facilitator review (M4).
    - Outputs both detailed M6 themes and M1-compatible accepted theme stubs.
    """
    id_to_item = {item["id"]: item for item in feedback_items}
    valid_ids: Set[str] = set(id_to_item.keys())
    warnings: List[str] = []

    themes = llm_output.get("themes")
    if not isinstance(themes, list):
        themes = []
        warnings.append("WARN_MISSING_THEMES_LIST: LLM output had no valid 'themes' list.")

    seen_ids: Set[str] = set()
    cleaned_themes: List[Dict[str, Any]] = []

    for idx, theme in enumerate(themes, start=1):
        theme_id = theme.get("theme_id") or f"T{idx:02d}"
        title_en = (theme.get("theme_title_en") or "Untitled theme").strip()
        title_zh = (theme.get("theme_title_zh") or "Untitled theme").strip()
        summary_en = (theme.get("summary_en") or "").strip()

        raw_t_ids = theme.get("feedback_ids") or []
        clean_t_ids: List[str] = []
        for fid in raw_t_ids:
            if fid not in valid_ids:
                warnings.append(
                    f"WARN_INVALID_ID_REMOVED: '{fid}' in theme {theme_id} does not exist in input."
                )
            elif fid not in clean_t_ids:
                clean_t_ids.append(fid)

        raw_subs = theme.get("sub_points") or []
        clean_subs: List[Dict[str, Any]] = []
        for s_idx, sub in enumerate(raw_subs, start=1):
            raw_s_ids = sub.get("feedback_ids") or []
            clean_s_ids: List[str] = []
            for fid in raw_s_ids:
                if fid not in valid_ids:
                    warnings.append(
                        f"WARN_INVALID_ID_REMOVED: '{fid}' in {theme_id}.sub_points[{s_idx}] does not exist."
                    )
                elif fid not in clean_s_ids:
                    clean_s_ids.append(fid)
                    if fid not in clean_t_ids:
                        clean_t_ids.append(fid)
                        warnings.append(
                            f"WARN_ID_ADDED_TO_THEME: '{fid}' was in sub_point but missing from {theme_id}.feedback_ids; auto-added."
                        )

            clean_subs.append({
                "point_en": (sub.get("point_en") or "").strip(),
                "feedback_ids": clean_s_ids,
                "status_tag": sub.get("status_tag") or "opinion_or_incomplete_info",
            })

        if not clean_t_ids:
            warnings.append(
                f"WARN_EMPTY_THEME_IDS: Theme {theme_id} ('{title_en}') had no valid feedback IDs."
            )

        seen_ids.update(clean_t_ids)
        cleaned_themes.append({
            "theme_id": theme_id,
            "theme_title_en": title_en,
            "theme_title_zh": title_zh,
            "summary_en": summary_en,
            "feedback_ids": clean_t_ids,
            "confirmation_status": "pending",
            "sub_points": clean_subs,
        })

    # Backfill any omitted input IDs
    missing_items = [item for item in feedback_items if item["id"] not in seen_ids]
    if missing_items:
        missing_id_list = [item["id"] for item in missing_items]
        warnings.append(
            f"WARN_MISSED_IDS_BACKFILLED: Auto-appended ungrouped input IDs {missing_id_list} to fallback theme."
        )
        cleaned_themes.append({
            "theme_id": f"T{len(cleaned_themes) + 1:02d}",
            "theme_title_en": "Unassigned items",
            "theme_title_zh": "Auto-added ungrouped items",
            "summary_en": "Items auto-appended by validation script because they were omitted from model grouping. Specific grouping requires facilitator review.",
            "feedback_ids": missing_id_list,
            "confirmation_status": "pending",
            "sub_points": [
                {
                    "point_en": "Auto-backfilled item; verify theme placement and details manually.",
                    "feedback_ids": missing_id_list,
                    "status_tag": "opinion_or_incomplete_info",
                }
            ],
        })

    # M1_Action_Board_V2.html dropdown compatible preview format
    m1_preview = [
        {
            "id": t["theme_id"],
            "title": t["theme_title_en"],
            "feedbackIds": t["feedback_ids"],
            "confirmation_status": t["confirmation_status"],
        }
        for t in cleaned_themes
    ]

    return {
        "warnings": warnings,
        "themes": cleaned_themes,
        "m1_dropdown_preview": m1_preview,
    }


def print_source_check(feedback_items: List[Dict[str, str]], result: Dict[str, Any]) -> None:
    id_to_item = {item["id"]: item for item in feedback_items}
    print("=== WARNINGS ===")
    for w in result["warnings"] or ["NONE"]:
        print(" -", w)

    print("\n=== THEMES & SOURCE TEXT CHECK ===")
    for t in result["themes"]:
        print(f"\n[{t['theme_id']}] {t['theme_title_en']} ({t['theme_title_zh']}) | status={t['confirmation_status']}")
        print(f"Summary: {t['summary_en']}")
        print(f"IDs: {t['feedback_ids']}")
        for fid in t["feedback_ids"]:
            src = id_to_item[fid]
            print(f"   * ({fid}) Obs: {src['observation']} | Imp: {src['impact']}")
        for sp in t["sub_points"]:
            print(f"   - Sub ({sp['status_tag']}) {sp['feedback_ids']}: {sp['point_en']}")

    print("\n=== M1 DROPDOWN PREVIEW ===")
    print(json.dumps(result["m1_dropdown_preview"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    with open("feedback_tuning_FB01_FB15.json", "r", encoding="utf-8") as f:
        sample_inputs = json.load(f)

    # Example mock output containing an invalid ID (FB99) and omitting FB02 to demonstrate auto-repair
    mock_llm_output = {
        "themes": [
            {
                "theme_id": "T01",
                "theme_title_en": "Changes after kickoff",
                "theme_title_zh": "Requirement and scope changes after kickoff",
                "summary_en": "Acceptance criteria changed after sprint work began.",
                "feedback_ids": ["FB01", "FB99"],
                "sub_points": [
                    {
                        "point_en": "Acceptance criteria changed after work started.",
                        "feedback_ids": ["FB01"],
                        "status_tag": "factual_observation",
                    }
                ],
            }
        ]
    }
    validated = validate_and_repair_grouping(sample_inputs, mock_llm_output)
    print_source_check(sample_inputs, validated)


