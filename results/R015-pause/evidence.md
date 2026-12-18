# Which clock would a pause audit use?

[R015 r1](README.md) · Source check on 15 December 2026 · [Review questions](questions.md)

**An October 1 restart is reported in several places. Do not assign a single duration to every affected workload.** The public record below distinguishes a stopped run, a broader hold, a public notice and an authorization to resume a class of work. It leaves another developer's response open.

## A dated case

These are published statements about 2026. Rows from the same organization share a source. Dates below refer to the displayed editions. The scope descriptions paraphrase the cited passages.

| Record | What it supports | What to keep open |
| --- | --- | --- |
| [OpenAI incident report](https://openai.com/safety-alignment/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/), date fields, opening account and paragraphs immediately after the incident timeline, September 25 | The event is dated September 20. The report distinguishes stopping the affected run from a subsequent decision covering other tool-using training, evaluation and inference on its most capable models. The hold was described as ongoing on the posting date. The stated plan was a fresh run with changes. | Exact enforcement times across workloads. Resumed activity need not mean that the original model continued. |
| [OpenAI guidelines](https://openai.com/index/towards-safety-cases-for-frontier-ai-training/), September 28, introduction and §2, Approvals and Pausing | The proposal envisages senior reviewers with individual vetoes and operational procedures for covered runs. | Which version was binding at the time, who actually exercised a veto or authorized a restart, and whether every job complied. |
| [OpenAI training environment account](https://openai.com/index/securing-our-frontier-model-training-environment/), October 23, “Resuming frontier training with stronger defenses” | The developer reports resuming frontier reinforcement learning and internal inference on October 1 after further testing and changes, eleven days after the pause began. | First actual use for each class, including evaluation. |
| [California complaint](https://oag.ca.gov/system/files/attachments/press-docs/complaint-oai-cyber.pdf#page=24), dated November 16, ¶85, p. 24 lines 3–7 | The pleading dates the announcement to September 25, describes a later inquiry, gives October 1 as the end and describes a five-day pause. | This is an allegation. The paragraph gives no precise enforcement start, accounting convention or underlying workload log. |
| [OpenAI overview](https://openai.com/index/managing-frontier-ai-risk/), November 18, section on containment during research | The developer describes a September 20 to October 1 interval for training and evaluation of its most capable models. | The description does not enumerate the same set of activities as the October restart passage. |

I checked the complaint's cover, ¶85 and signature date in the [31-page copy from the California Attorney General](https://oag.ca.gov/system/files/attachments/press-docs/complaint-oai-cyber.pdf), SHA-256 `8bdb2ced76570d8af68c754145f1345b126cee082f68cf643307fe6e76f3926e`. The [AI Agent Incident Register, AIR-2026-025](https://companyscope.io/register/air-2026-025), under “The pause”, already juxtaposes these accounts. This is a check against the primary texts. I did not inspect the correspondence behind ¶85 or any internal records.

September 20 to October 1 is an eleven-day date difference. September 25 to October 1 is six, with five calendar dates strictly between them. The latter is a possible way to count full intervening dates after an announcement. It is not evidence that the complaint uses that convention. A phased hold or simply an inaccurate duration would also fit parts of the record. The sources do not settle the discrepancy. In particular, starting the clock at publication could miss changes before the notice. Assigning a response to that notice before B could see it would also need a different information channel.

## A check a second team could run

Start with [Charnock's proposal for embedded assessment](https://www.governance.ai/analysis/verifying-frontier-ai-pause-claims-through-embedded-assessments), 24 November 2026, especially the discussion of allocation records, checkpoints and operational evidence. Its discussion of a compute plot concerns July and August. That plot cannot verify the September period. Even a perfect within-developer audit would leave the next steps.

1. **Fix coverage before counting.** An authorized evaluator records the covered workload classes and successors, the trigger, decision, enforcement, exceptions, approval and first actual use for each. Separate additional safety work from ordinary development. A changed identifier alone cannot tell a replacement from a continuation.
2. **Look for a response.** With separate authority from B and affected operators, compare dated commitments made before the warning with actual changes in accepted work, due dates and cancellations at both organizations. Track added, moved, delayed and abandoned demand separately through the backlog after restart. An earlier B job could have had a common cause with A's warning. A pre-existing schedule is a check on that explanation, not a causal control by itself.
3. **Test what reaches the last decision.** Use paired inert replays with the same offered jobs. Vary only the allowed date and information reaching B. Record whether each side needs recovery, when a timely remedy last works, whether two remedies can complete together and the final outcome. Count an overlapping failure once. Preserve unresolved cases. A shared desk, substitution and date-invariant needs are all assumptions to test.
4. **Report only permissible aggregates.** If the paired replays are credible, report how many times both needed rescue and could not get it, per arm, along with coverage and the immediate baseline. For uncertain cases, bound the comparison by scoring those cases both ways. If linkage or the alternative schedule is unavailable, state that gap. Do not infer the result from elapsed days.

A historical pause during internal development can change what work is attempted or which model exists at all. The example fixes two jobs and changes their dates and warning paths. It does not estimate a response for either company or show that these institutions share a rescue service.

## Related mechanisms

[Alaga and Schuett, 2023, abstract and §2](https://arxiv.org/abs/2310.00374v1) discuss evaluation-triggered coordination and conditional resumption. Our question concerns recovery capacity even when both pass. [Danziger and Barabási, 2020, abstract](https://arxiv.org/abs/2011.04623v1) study dependencies in recovery across networks. Dependence on a supporting network differs from this example's contention for one service slot. Neither source supplies the fictional parameters or authenticates this timeline.
