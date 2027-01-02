# Export check on Windows

M5 ran the app from main `a7757860` with the two M7 test modules from [d272622a](https://github.com/qicai393-cmyk/6211-retro-without-blame/tree/d272622ab0ee812ee7e3606a7c24f91b9593b266/M7_export). Python 3.12.14, Streamlit 1.63.0 and Chrome 159 were used locally with Gemini disabled.

## What Chrome downloaded

We used M7’s synthetic fixture to write each state to the same isolated SQLite round. Playwright opened the running Streamlit app in headless Chrome and selected Export after each change. The browser exercised the download path. The fixture supplied the decision and action directly.

| Round R01 | Result | File |
| --- | --- | --- |
| [No decision](empty.png) | The page explained why no download was available. The button was absent. | None |
| [Adopted decision](decision.png) | D01 was present and the actions list was empty. | [First download](decision.json) |
| [Action added](action.png) | A01 linked back to D01. The decision stayed the same. | [Second download](action.json) |

Both downloads had the suggested name `reviewed_round.json`. We saved them under different names for comparison. Each parsed file matched the expected round export. Neither contained the private test strings, theme title, feedback IDs or completion evidence.

## Automated checks

All 110 tests passed across four runs. The two M7 page tests use a simulated interface. The Chrome checks above are separate.

```text
python -B -m unittest discover -s M5_backend/tests
python -B -m unittest test_m5_semantics test_acceptance test_flow M1_action_board.test_m5_integration M1_action_board.test_m4_handoff
python -B -m unittest discover -s M4_review -p test_m4.py
python -B -m unittest M7_export.test_export M7_export.test_export_page -v
```

The runs covered 68 backend, 26 integration and semantic, 6 discussion and 10 export tests respectively. The last command needs the two test files from the linked M7 branch. [M7 test names and results](results.txt)

Both offline replay modes returned seven tuning themes and five blind themes with zero warnings. No new Gemini request was made.

[Repeat the walkthrough](../../../M5_INTEGRATION.md)
