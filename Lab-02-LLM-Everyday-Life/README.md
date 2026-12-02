# Lab 02 — AI in Everyday Challenges

## Group 5 — The Busy Student | UniSync AI

| Information | Details |
|---|---|
| Module | PUSL 3205 — Large Language Models and Generative AI |
| Laboratory | Lab 02 — AI in Everyday Challenges |
| Group | Group 5 — The Busy Student |
| Product name | **UniSync AI** |
| Product type | Proposed AI-powered student productivity and time management application |
| LLM used | ChatGPT (product concept and documentation assistance) |
| My student ID | **33795** |
| Prototype status | **Conceptual low-fidelity wireframe, not a functional application** |

## 1. Objective

The objective of this laboratory activity is to apply Large Language Models (LLMs) to an everyday challenge faced by university students. The activity encourages critical thinking, problem-solving, and creativity by using an LLM as a product-development partner to design a practical solution to a real-world problem.

## 2. Problem Statement

University students often struggle to balance lectures, assignments, group projects, independent studying, extracurricular activities, personal commitments, and deadlines. Managing these responsibilities simultaneously can lead to forgotten tasks, last-minute submissions, poor time management, and unnecessary stress.

Traditional calendars and to-do lists can help students record tasks, but students must often decide manually when to complete each activity and how to reorganize their schedules when priorities change.

**Design challenge:** Develop a product that helps busy university students organize their responsibilities and manage their time more effectively.

## 3. Proposed Solution — UniSync AI

**Tagline:** *Plan smarter. Study better. Live balanced.*

UniSync AI is a proposed AI-powered mobile productivity application designed specifically for university students. It combines academic scheduling, task prioritization, deadline reminders, and personalized study planning in one platform.

Students would enter their lecture timetable, deadlines, estimated task durations, and personal commitments. The AI assistant would suggest realistic daily or weekly schedules, break large assignments into smaller tasks, and propose adjustments when plans change. Students would review and approve suggested changes rather than allowing the AI to make important scheduling decisions automatically.

The main innovation is **adaptive scheduling**: instead of simply reminding students about deadlines, UniSync AI would help them decide what to do next and identify suitable times to complete their work.

## 4. Target Users

- Undergraduate and postgraduate university students.
- Students balancing academic work with part-time employment or internships.
- Students involved in group projects and extracurricular activities.
- Students who struggle with procrastination, overlapping commitments, or missed deadlines.

## 5. Key Features

| Feature | Description | Expected benefit |
|---|---|---|
| AI Smart Planner | Suggests a daily or weekly schedule based on deadlines, availability, and estimated task durations. | Better time management |
| Intelligent Task Prioritization | Suggests priorities using urgency, importance, and workload. | Focus on important responsibilities |
| Adaptive Rescheduling | Proposes alternative time slots when tasks are delayed or plans change. | Greater flexibility |
| Smart Deadline Reminders | Offers configurable reminders before assignments, exams, and meetings. | Fewer missed deadlines |
| Assignment Breakdown | Divides large assignments into manageable subtasks and milestones. | Reduced last-minute work |
| AI Study Assistant | Accepts natural-language requests for study-planning advice. | Easier planning |
| Focus Timer | Supports focused study sessions with scheduled breaks. | Improved concentration |
| Group Project Planner | Helps organize shared milestones and responsibilities. | Better collaboration |
| Progress Dashboard | Displays completed tasks, upcoming deadlines, and planned study time. | Better workload awareness |
| Work–Life Balance | Reserves time for meals, rest, hobbies, and personal commitments. | More sustainable habits |

*These are proposed features, not implemented or tested software features.*

## 6. LLM-Assisted Product Development

ChatGPT was used to help generate and structure the product concept, suggested features, and initial documentation. The workflow below describes a proposed process for documenting the group's product-development activity. **Suggested prompts are not presented as evidence that the group actually ran them.**

| Stage | Purpose | Intended deliverable |
|---|---|---|
| Problem identification | Identify time-management problems faced by busy students. | Clear problem statement |
| Idea generation | Brainstorm solutions with an LLM. | Alternative product ideas |
| Concept selection | Compare usefulness, feasibility, and innovation. | Selected product concept |
| Feature development | Refine functionality and audience. | Prioritized features |
| Prototype design | Plan an interface and user journey. | Visual mock-up |
| Critical evaluation | Consider scheduling mistakes, privacy, and limitations. | Improved design |

### Suggested LLM prompts for documenting the activity

1. **Problem analysis:** "Act as a product development consultant. Identify the main time management challenges faced by university students balancing lectures, assignments, group projects, part-time work and personal commitments."
2. **Product ideation:** "Suggest five innovative product ideas that help busy university students manage their time. Compare their usefulness, feasibility and originality, and recommend a suitable concept."
3. **Feature design:** "Develop an AI-powered student productivity application called UniSync AI. Describe its target users, essential features, adaptive scheduling functionality and benefits. Prioritize the features needed for a minimum viable product."
4. **Prototype design:** "Design a mobile dashboard wireframe for UniSync AI. Include a daily timetable, prioritized tasks, upcoming deadlines, a progress indicator and an AI planning assistant. Keep the interface simple and student-friendly."
5. **Critical evaluation:** "Critically evaluate UniSync AI. Identify possible scheduling errors, unrealistic workloads, privacy risks and limitations of LLM-generated recommendations. Suggest practical safeguards and improvements."

### Role of the LLM

The LLM can support brainstorming, problem analysis, feature generation, interface planning, and critical evaluation. Human review remains essential because an LLM may suggest unrealistic schedules, overlook constraints, or generate inaccurate information.

## 7. Visual Prototype / Mock-up

The following **low-fidelity conceptual wireframe** illustrates the proposed mobile dashboard. Tasks and progress figures are fictional examples, not screenshots of a functional application.

```text
+----------------------------------------+
| UniSync AI                         [=]  |
| Good morning, Student!                 |
|----------------------------------------|
| TODAY'S PROGRESS                       |
| [##########----------]  50%             |
| 2 of 4 tasks completed                 |
|----------------------------------------|
| TODAY'S SCHEDULE                       |
| 09:00  LLM Lecture                     |
| 11:00  Group Project Meeting           |
| 13:00  Lunch Break                     |
| 14:00  Assignment Research             |
| 16:00  Personal Time                   |
|----------------------------------------|
| PRIORITY TASKS                         |
| [!] HIGH    NLP Assignment - Tomorrow  |
| [ ] MEDIUM  Group Project - Friday     |
| [ ] LOW     Revise Lecture Notes       |
|----------------------------------------|
| AI PLANNER                             |
| Suggested: Use your 14:00 free slot    |
| for assignment research.               |
| [Review plan]           [Ask AI]       |
|----------------------------------------|
| Home        Calendar       Tasks    AI |
+----------------------------------------+
```

### 7.1 Proposed System Workflow

1. Student enters timetable, deadlines, task durations, and personal commitments.
2. The planner suggests available study slots and prioritizes tasks.
3. The student reviews and approves or edits the proposed schedule.
4. If a commitment changes, the assistant suggests revised time slots.
5. A progress dashboard would show upcoming tasks and completed work.

This is a **proposed user journey**, not a tested technical implementation.

### 7.2 Example User Scenario

A student has a lecture at 9:00 AM, a group meeting at 11:00 AM, and an assignment due the next day. The student asks:

> I have lectures and a group meeting today. My assignment is due tomorrow. Help me organize my study time without missing lunch or personal time.

An **illustrative** UniSync AI response could be:

| Time | Suggested activity |
|---|---|
| 09:00–10:30 | Attend lecture |
| 11:00–12:00 | Attend group project meeting |
| 12:00–13:00 | Lunch and rest |
| 13:00–14:00 | Research assignment |
| 14:00–14:15 | Short break |
| 14:15–15:15 | Complete assignment draft |
| 15:15–15:45 | Review and prepare for submission |
| 16:00 onwards | Personal time |

The student can approve or modify this suggested plan. **This is not a recorded output from a working scheduling application.**

## 8. Results and Supporting Evidence

The currently documented deliverables are the **product name, concept, intended users, proposed features, conceptual workflow, and low-fidelity wireframe** in this README. No functional application, usability test, or measured productivity improvement is claimed.

If the group has actually recorded its LLM interactions, presentation, or approved mock-up, those artifacts can be added later. Suggested paths:

| Optional evidence file | What it would document |
|---|---|
| `screenshots/01_problem_analysis.png` | Recorded LLM-assisted problem analysis |
| `screenshots/02_product_ideation.png` | Actual brainstorming discussion |
| `screenshots/03_feature_design.png` | Actual feature refinement |
| `screenshots/04_visual_prototype.png` | Group-approved visual prototype |
| `screenshots/05_critical_evaluation.png` | Actual critical evaluation |
| `group-activity/discussion-summary.md` | Recorded group discussion and decisions |

*Do not claim these files exist unless they have been created.*

## 9. Observations and Reflection

The conceptual design illustrates how an LLM can support idea generation and organize complex requirements into a product proposal. Adaptive scheduling could provide more flexibility than a static to-do list, especially when deadlines or commitments change.

However, AI-generated schedules require human verification. An LLM may underestimate task duration, suggest overlapping activities, or overlook personal circumstances. A practical application should use deterministic calendar conflict checks, reliable deadline data, and user approval. It should also minimize collection of personal information and protect calendar data.

These are **design observations**, not measured experimental findings.

## 10. Learning Outcomes

This activity supports learning to:

- Apply LLMs to real-world student challenges.
- Use prompt engineering for product development.
- Identify user needs and design practical features.
- Develop a product concept and visual prototype.
- Critically evaluate AI suggestions and their limitations.
- Collaborate on creative problem-solving.
- Consider responsible AI, privacy, and human oversight.

## 11. Future Improvements

Potential improvements include university timetable integration, calendar synchronization, personalized study analytics, voice-based planning, and shared group project scheduling. A future working prototype could be evaluated using user feedback, schedule accuracy, missed-deadline frequency, and usability measures.

## 12. Conclusion

UniSync AI is a proposed AI-powered time-management solution for the **Group 5 — The Busy Student** challenge. By combining personalized planning, task prioritization, and adaptive scheduling, the concept aims to help university students organize academic and personal responsibilities. The exercise illustrates how an LLM can support creative product design while human judgment remains central.

## 13. References

- PUSL 3205 — Lab Sheet 02, *AI in Everyday Challenges*, Group 5 — The Busy Student.
- Group-supplied UniSync AI concept and documentation text.

---

**Portfolio identification:** Lab 02 | Group 5 | Student ID **33795**
