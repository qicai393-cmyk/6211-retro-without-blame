"""Synthetic fixtures only. No API calls."""

THEMES = [
    dict(
        theme_id="T01",
        theme_title_en="Changes to acceptance criteria",
        feedback_ids=["FB01", "FB02"],
        summary_en="The change was recorded before development, but the developer saw it after starting work.",
        verification_en="It is unclear whether the team was notified before development began and which channel was used.",
        question="What does the communication log show about the timing and channel of any notification?",
        example="Monday 17:00 — Task card updated. Monday 17:10 — Team channel notification logged. Tuesday 10:00 — Developer saw the change.",
        options=[
            "Log each change and its timestamp on the task card.",
            "Notify the team and request acknowledgement when criteria change.",
        ],
    ),
    dict(
        theme_id="T02",
        theme_title_en="A shared handover checklist",
        feedback_ids=["FB03", "FB04"],
        summary_en="Both reports describe faster handovers when test links are included in the checklist.",
        options=[
            "Include test links in the handover template.",
            "Try the checklist for one more sprint and measure handover time.",
        ],
    ),
]
FEEDBACK = [
    dict(
        id="FB01",
        observation="I started development at 9 on Tuesday. At 10 I saw a new requirement.",
        impact="I had to redo the validation.",
    ),
    dict(
        id="FB02",
        observation="I updated the acceptance criteria on Monday at 5 pm.",
        impact="I thought everyone had already seen the update.",
    ),
    dict(
        id="FB03",
        observation="The checklist included the latest test link.",
        impact="I started testing without asking for access details.",
    ),
    dict(
        id="FB04",
        observation="We used the shared handover template twice.",
        impact="Both reviews started on time.",
    ),
]
