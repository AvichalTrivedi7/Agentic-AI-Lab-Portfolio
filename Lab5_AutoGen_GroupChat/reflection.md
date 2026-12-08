# Lab 5 reflection

**Why did you choose this application?**
I am a student, so I can judge whether an explanation and a quiz are good. The three roles split cleanly: one agent teaches, one tests, one checks. That made it easy to see in the logs whether the collaboration helped.

**How do the agents collaborate?**
They share one message thread in a `SelectorGroupChat`. My selector function decides who speaks next, so the work flows from the Tutor to the QuizGenerator to the Evaluator, and the Evaluator's verdict sends it back to whichever agent must fix it.

**Why the termination conditions?**
The run must end when the work is approved, when the request cannot be answered (NEED_INFO), or after a fixed number of messages. Without the last one, two agents that disagree could loop and use up the free quota.

**Did the multi-agent setup give a better answer than one call?**
In Tests 1 and 3, yes: the Evaluator caught a typo in the quiz and a quiz that went beyond the explanation. The cost is tokens: Test 3 used 8678 tokens for one lesson.

## What failed, how I fixed it, what I would try next

My first full run failed in a way I did not expect. The Tutor's prompt said "do not write a quiz", so when a student asked for an explanation and a quiz, the Tutor treated the request as invalid and replied NEED_INFO. Tests 2 and 3 never reached the other agents. Worse, in Test 3 the Evaluator later approved a quiz that had no explanation at all, and my final response said "approved" even when the run had stopped for another reason. I rewrote the Tutor's prompt to say quiz requests are normal and to use NEED_INFO only for two clear cases, told the Evaluator not to approve without an explanation, and made the status come from the stop reason. I kept the first run's logs as evidence. Next I would test the quiz answers by running the code questions in Python instead of trusting the Evaluator, since it once gave a wrong reason.
