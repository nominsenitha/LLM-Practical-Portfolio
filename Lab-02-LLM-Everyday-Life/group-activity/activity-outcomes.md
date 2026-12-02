# Activity outcomes · StudyFlow

## Product and intended user

StudyFlow is an individual planner concept for Group 5’s *Busy Student* scenario. Its intended user is a university student balancing lectures and group work with a programming assignment due on Friday. The immediate aim is to help the student choose a manageable next task.

## Four features in the concept

| Feature | What the student would see or do |
| --- | --- |
| Week view | See the 10:00 lecture, the 14:00 study block and both upcoming deadlines together. |
| Task breakdown | Split the programming assignment into steps such as implementation and testing, then correct the estimate for work remaining. |
| Suggested next task | Read a concrete recommendation, its duration and the reason it takes priority today. |
| Change plan | Correct the task status or record a meeting that now occupies the suggested hour. Review the alternative before saving it. |

## Worked example

**Starting point.** The mock-up says “Start assignment testing — 60 minutes”. It gives the Friday deadline and unfinished testing as the reason. A student who agrees can select **Use suggestion**.

**If a meeting takes the hour.** Suppose a group meeting now runs from 14:00 to 15:00. The hour previously set aside for testing has zero minutes available. Timetable logic could check another student-approved study block before Friday. If there is no suitable hour, the LLM could explain that the available time is insufficient and ask which part of testing the student could realistically complete. The student chooses whether to revise the task.

**If testing is already finished.** Changing the time would only move an unnecessary task. The student could select **Change plan**, mark testing complete and review the remaining work. If no work remains on the assignment, the later presentation can come back into consideration.

## Outputs and evidence

 The [presentation](StudyFlow-presentation.pptx) visualises the example. The [data flow diagram](../screenshots/StudyFlow-data-flow.jpeg) shows which information would reach the LLM and where the student would confirm an edit.

## What the activity shows

The mock-up exposes an assumption a calendar alone cannot settle: an available hour can still be the wrong hour for testing. Keeping the reason visible gives the student something specific to challenge.

To evaluate the idea, give a student the sample week, introduce the 14:00 meeting and ask them to revise the plan. Observe whether they notice the overlap, preserve the meeting and choose a feasible next step or identify that none fits. Ask what made them accept or reject the suggestion. This is a proposed observation. The available materials establish the design, with usability and productivity still open questions.
