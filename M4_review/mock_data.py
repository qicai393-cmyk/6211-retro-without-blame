"""Synthetic fixtures only. No API calls."""

THEMES = [
    dict(
        theme_id="T01",
        theme_title_en="Changes to acceptance criteria",
        theme_title_zh="验收标准变更沟通",
        feedback_ids=["FB01", "FB02"],
        summary_en="The change was recorded before development, but the developer saw it after starting work.",
        verification_en="It is unclear whether the team was notified before development began and which channel was used.",
        verification_zh="开发前是否已通知团队、通过什么渠道通知，仍需核实。",
        question="What does the communication log show about the timing and channel of any notification?",
        question_zh="沟通记录中是否有变更通知？如有，发送时间和渠道是什么？",
        example="Monday 17:00 — Task card updated. Monday 17:10 — Team channel notification logged. Tuesday 10:00 — Developer saw the change.",
        options=[
            "Log each change and its timestamp on the task card.",
            "Notify the team and request acknowledgement when criteria change.",
        ],
    ),
    dict(
        theme_id="T02",
        theme_title_en="A shared handover checklist",
        theme_title_zh="交接清单",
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
        zh="周二九点开工，十点看到新要求，需要重做校验。",
    ),
    dict(
        id="FB02",
        observation="I updated the acceptance criteria on Monday at 5 pm.",
        impact="I thought everyone had already seen the update.",
        zh="周一下午五点已更新任务卡，以为大家都看到了。",
    ),
    dict(
        id="FB03",
        observation="The checklist included the latest test link.",
        impact="I started testing without asking for access details.",
        zh="清单附有测试链接，拿到后可以直接测试。",
    ),
    dict(
        id="FB04",
        observation="We used the shared handover template twice.",
        impact="Both reviews started on time.",
        zh="两次使用交接模板，评审都按时开始。",
    ),
]
