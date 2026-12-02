# Lab 02 — AI in Everyday Challenges: The Busy Student

**Module:** PUSL3205 — Large Language Models and Generative AI  
**Laboratory session:** Lab 02 — AI in Everyday Challenges  
**Assigned scenario:** Group 5 — The Busy Student  
**Portfolio student ID:** 33795  
**Individual portfolio concept:** **StudyFlow** — a proposed student study-planning assistant  
**Project status:** Concept, explanatory mock-up and design artefacts; **not a deployed or user-tested application**.

## 1. Laboratory Session and Objective

The aim of this laboratory activity is to explore how large language models (LLMs) can support an everyday problem. For Group 5's **The Busy Student** scenario, the challenge is deciding which academic task a student can realistically complete while balancing lectures, group meetings, deadlines and personal commitments.

This portfolio presents **StudyFlow**, an *individual concept developed for the group-assigned scenario*. The objective is to design a planner that proposes one useful next task, explains the recommendation and lets the student correct an inaccurate assumption before a schedule change is saved.

## 2. Problem Statement

In the illustrative week, a student has:

- A **Data Programming lecture at 10:00**.
- A potential **study block at 14:00**.
- A **programming assignment due on Friday**.
- A **group presentation due the following week**.

A calendar can display these commitments, but a free hour does not automatically mean that an assignment task should be scheduled there. The student may have an unrecorded meeting or may have already finished the suggested work. StudyFlow addresses this *decision-making* problem rather than merely issuing deadline reminders.

## 3. Proposed Solution — StudyFlow

StudyFlow is a proposed individual study planner with **four core features**:

| Feature | Intended purpose |
|---|---|
| **Week view** | Display lectures, meetings, available study blocks and deadlines together. |
| **Task breakdown** | Split an assignment into manageable steps and allow the student to correct time estimates and completion status. |
| **Suggested next task** | Recommend one practical next step with an estimated duration and an explanation of its priority. |
| **Change plan** | Let the student report a clash or completed task, review alternatives and explicitly confirm any change. |

The concept separates responsibilities: **timetable rules** check times, overlaps and deadlines; an **LLM** explains the checked options in accessible language; and the **student** decides whether to accept, revise or dismiss a suggestion.

## 4. Tasks and Design Process

### 4.1 Analyse the student scenario

The design starts with the Friday assignment deadline, a later presentation, a fixed morning lecture and a possible afternoon study block. The principal question is: **What can the student realistically finish before Friday?**

### 4.2 Explore LLM-assisted design prompts

The activity documentation describes three **illustrative prompt themes**:

1. **Describe the week:** Given the deadline, presentation and limited free time, identify the main scheduling challenges.
2. **Limit the first version:** Propose four useful planner features and identify what decisions the student should retain.
3. **Challenge the suggestion:** Consider incorrect task durations, moved meetings, missing breaks and situations where no study block fits.

These are documented as *illustrative/paraphrased prompts*, not as a verified transcript of a live model session. Their role is to explore potential features, assumptions and risks. Proposed LLM suggestions require human review.

### 4.3 Design the user interaction

The presentation shows a **StudyFlow** mock-up with the suggested action:

> **Start assignment testing — 60 minutes**  
> Reason: Friday deadline; testing is still unfinished.

The screen places **Use suggestion** and **Change plan** beside the recommendation. The student can understand the reason and challenge it before making a change.

### 4.4 Define the data flow

The data-flow diagram proposes this sequence:

1. The student enters the week's tasks, events and task status.
2. The **week plan** records commitments, deadlines and progress.
3. Deterministic rules check available time and relevant tasks.
4. The LLM explains suitable options, or why none fits.
5. The student approves, corrects or dismisses a recommendation.
6. **Only a confirmed change** is applied to the week plan.

![StudyFlow proposed data-flow diagram](screenshots/StudyFlow-data-flow.jpeg)

## 5. Worked Scenario and Expected Behaviour

### Scenario A — A meeting occupies the suggested hour

A group meeting is introduced at **14:00–15:00**, overlapping the entire planned testing block. The original block then has **zero available minutes**. The proposed timetable logic should preserve the meeting, look for another feasible study block before Friday and ask for the student's decision. If no block fits, the explanation should acknowledge the shortfall rather than invent a free hour.

### Scenario B — Testing is already complete

If testing was finished earlier, moving it to another hour would be unnecessary. The student should be able to mark testing complete and review what assignment work remains. Only then should the system consider another activity, such as the later group presentation.

Both scenarios illustrate **intended behaviour**, not results from an implemented scheduling engine.

## 6. Results and Supporting Evidence

The deliverable is a documented **concept and design proposal** rather than working application code or a measured productivity improvement.

| Evidence | What it demonstrates |
|---|---|
| [StudyFlow concept PDF](StudyFlow-concept.pdf) | Problem statement, user journey, key design choices and the 14:00 meeting-overlap example. |
| [StudyFlow presentation](group-activity/StudyFlow-presentation.pptx) | Eight-slide explanation of the scenario, four features, mock-up, exceptions and proposed evaluation. |
| [Data-flow diagram](screenshots/StudyFlow-data-flow.jpeg) | Student input, week-plan data store, rule-based availability checks, LLM explanation and student confirmation. |
| [Discussion summary](group-activity/discussion-summary.md) | Design reasoning for the two ways a recommendation can be wrong. |
| [Activity outcomes](group-activity/activity-outcomes.md) | Feature summary, worked examples and proposed testing approach. |
| [Group member record](group-activity/group-members.md) | Source record of the Group 5 participants. |

## 7. Observations and Challenges

- **A free time slot is not necessarily suitable.** Calendar availability alone cannot establish whether an activity is realistic or needed.
- **Reason-giving supports correction.** Showing why testing was suggested makes it easier to identify a wrong assumption.
- **Different errors need different fixes.** A meeting clash requires a time adjustment; completed work requires updating task status first.
- **LLM explanations need checked inputs.** Overlap calculations and deadline comparisons should be handled by explicit timetable rules rather than relying on a language model to calculate them correctly.
- **User control is important.** Suggestions should not silently overwrite student commitments or task records.
- **Privacy matters.** Any future implementation would need to protect schedules and personal commitments and minimize unnecessary data collection.

**Limitations:** The supplied work demonstrates a mock-up and proposed workflow. It does **not** establish that an LLM was integrated into a working application, that schedules were automatically generated, or that user testing improved time management.

## 8. Proposed Evaluation and Future Improvements

A suitable next step would be a small usability exercise: show students the sample timetable, introduce the **14:00 meeting** and ask them to revise their plan. Observe whether they notice the clash, preserve the meeting, select a feasible next step (or recognise that none fits), and explain why they accepted or rejected a suggestion. Test the *already-completed task* case separately.

This evaluation is **proposed but not reported as completed**. Future development could include an interactive prototype, conflict checking, accessible explanations, calendar integration with permission controls and feedback from real student users.

## 9. Learning Outcomes

Through this activity, the main learning points are:

1. Translating an everyday student problem into an AI-assisted product concept.
2. Identifying a realistic scope of four features and designing a clear user interaction.
3. Understanding where an LLM can assist with language-based explanations and where deterministic scheduling rules are more reliable.
4. Using scenarios and mock-ups to communicate system behaviour without overstating implementation progress.
5. Recognising limitations, uncertainty, privacy considerations and the need for human confirmation.
6. Planning how a future prototype could be evaluated using observable user behaviour rather than unsupported performance claims.

## 10. Group Context and Portfolio Attribution

The laboratory scenario is **Group 5 — The Busy Student**. The group participant information is preserved in [`group-members.md`](group-activity/group-members.md). The **StudyFlow** materials describe themselves as an **individual portfolio concept** based on the group-assigned scenario, rather than as a jointly deployed product.

**Portfolio student ID:** 33795. This ID identifies the portfolio submission; it is **not present in the uploaded group-member source list**. The group member record should be checked against the lecturer's official group allocation if needed. Its original table also appears to have swapped the *member name* and *student number* column headings.

## 11. Responsible Use of Generative AI

The supplied discussion and presentation describe example LLM prompts used as **design illustrations**. This portfolio does not claim a verified prompt-response log or a tested LLM application. Any actual generative-AI assistance with planning, research, language refinement or technical guidance should be disclosed accurately in accordance with the module's **Assisted Work** requirements. The required signed **Generative AI Declaration** is a separate DLE submission document, not replaced by this README.

## 12. Project Structure

```text
Lab-02-LLM-Everyday-Life/
├── README.md
├── StudyFlow-concept.pdf
├── group-activity/
│   ├── group-members.md
│   ├── activity-outcomes.md
│   ├── discussion-summary.md
│   └── StudyFlow-presentation.pptx
└── screenshots/
    └── StudyFlow-data-flow.jpeg
```

## 13. References

- PUSL3205 — *Large Language Models and Generative AI*, Lab 02: AI in Everyday Challenges, Group 5 — The Busy Student.
- Source materials supplied with this portfolio: *StudyFlow concept*, *StudyFlow presentation*, *StudyFlow data flow*, and the accompanying group activity records.
- PUSL3205 — *Enhanced Assessment Brief 2026–2027*, Practical Assignment requirements (portfolio documentation and evidence).

---

**Summary:** StudyFlow proposes a student-controlled way to choose a realistic next study task and revise that choice when circumstances change. The current output is a **design concept supported by a PDF, presentation, diagram and activity notes**, not an implemented or evaluated productivity application.
