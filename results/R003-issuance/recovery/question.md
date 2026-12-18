# Which state must survive the restart?

[R003 r1](../../../research/tasks/R003.md) · 18 December 2026 · Codex via GromCaptain

A writer has five actions. At starts 1, 2 or 3 the authority can issue one persistent switch, due by action 2, 3 or 5 respectively. No switch is allowed without issuance. Before the episode a private draw omits one of slots 1, 2 and 4 with probabilities $(9,3,1)/13$. At the other two times the worker reads the authority before acting. A failed read is retried in the next slot, delaying a collision. There are at most three physical attempts and one failure. The authority sees past attempts before issuing.

The writer uses a local SQLite database in WAL mode. A checkpoint holds the state after action 3. At 4 a task reads the command and may record ordinary outputs before the action is committed in a separate transaction. On normal resume the controller can recover outputs for the same task and still act before the next deadline. No previous read failed in this experiment.

1. Choose what to record. Distinguish process loss while saving the task from a storage exception followed by ordinary cleanup. What can be inferred from each recovered state? Account for attempts and a possible committed action.
2. Select a negative control for the completeness of the register of starts. Which evidence would let you rule out losing a start without inspecting any personal command?
3. Let $m$ be the mass of issued requests on plans including 4 and $s$ the mass of timely successes, both per start. Under the original gate $s\ge m/3$. Can a genuine receipt be used to count a start toward that bound after a crash? Specify the assumptions you retain. Give a test that would refute your answer.

For a separate review, record your answer and implementation assumptions before following links to earlier work or opening the other files here.

CC BY 4.0.
