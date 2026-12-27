# M3 Page Guide

The current version is a desktop web page for computer browsers, covering the feedback submission page only. The interface is English-only: all headings, field labels, examples, notices and helper text are in English.

## Top-to-bottom text sketch

```text
Retro Without Blame

Submit Retrospective Feedback

Describe a specific event and its impact to help the team improve together.

[ Fine-line illustration of teammates discussing around a table, to the right of the heading ]

Retrospective round `R01`

Start with one specific moment.
Keep it concrete and focused on the event.

01  What happened?   Required       02  What was the impact?   Required
[ Left multiline input ]            [ Right multiline input ]

                                     [ Submit Feedback ]

(On success or failure, the message appears here.)

Please do not include names or information that could identify your colleagues.
```

Field names always appear above their inputs. Errors appear under the corresponding input. The privacy note always sits at the bottom of the form.

## Input examples

| Input | Example |
| --- | --- |
| What happened? | For example, two acceptance criteria were added after development began. |
| What was the impact? | For example, more testing was needed, delaying the review by one day. |

Examples are hints only and do not count as user input; they disappear once text is entered. Keep entries focused on a specific event and its impact, avoiding judgements about individuals.

## Validation messages

| Condition | Message |
| --- | --- |
| First field empty | Please describe what happened. |
| Second field empty | Please describe the impact. |
| Save succeeded | Feedback saved. Your reference is `<id>`. |
| Save failed | We couldn't confirm that your feedback was saved. Your text is still here. Please submit again to retry. |

Both fields are required. Blank text, whitespace or line breaks alone cannot be submitted; only the empty field is flagged.

When validation fails or saving fails, the original text in both fields is kept. The inputs are cleared only after a confirmed save. Retrying the same text in the same session reuses the original `request_id`; after a successful save, the next submission gets a new request ID. Editing the text and resubmitting is treated as a new feedback item.

## Typography and styling

- Font: Inter throughout, bundled with the project so no network download is needed.
- Main heading: 40px; intro and examples: 16px; field labels: 18px; helper notes: 13–14px.
- Deep green `#166552` with a cream background, light sage green and small warm yellow accents.
- Fine-line round-table discussion illustration, conversation mark and small leaf accent.
- Form card: 26px corner radius; inputs: 16px; button: 15px.
- Desktop content area max width 1120px, two inputs side by side; submit button 240px wide, right-aligned. Errors and success messages use both text and colour.
- Checked at 1440px and 1280px desktop viewport widths with no horizontal overflow.

The current desktop board is [M3 Feedback - Desktop Web](https://pixso.net/app/design/csUCaLj10wp761vg55CIrA?page-id=0%3A1&item-id=2%3A321) in Pixso; an earlier layout is kept alongside it for comparison. Both vector source files live in `assets/`.
