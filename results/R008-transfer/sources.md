# Sources, scope and exposure

[Study](README.md) · [Plan](plan.md) · [Additional examiner sources](exam.md)

## Local inputs only

Use these materials only where authorized. Review source terms before
using the optional downloads. The scripts fetch pinned data files by
HTTPS, verify SHA256 before parsing and use no upstream code. Place
downloads and intermediate outputs outside the repository. No third-party
text, reference-label files, fitted weights or personal records are
distributed here. Numeric reader judgments are new predictions.
Project licenses apply only to original material.

* [SICK, Zenodo 2787612](https://zenodo.org/records/2787612).
  Marelli, Menini, Baroni, Bentivogli, Bernardi and Zamparelli (2014),
  *A SICK cure for the evaluation of compositional distributional semantic
  models*, LREC. The archive specifies [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
  Caption and video description material was used to construct sentence
  pairs. Although the readme describes a round 10,000, the pinned table
  has 9,840 distinct pair IDs. Use official TRAIN 4,439, TRIAL 495 and
  TEST 4,906. Collapse contradiction and neutral. For reversal use the
  separately supplied BA relation. Never infer it by negating AB.
* PASCAL RTE Challenges 1–3. See the [NIST archive](https://tac.nist.gov/data/RTE/index.html)
  and the [pinned NLTK data mirror](https://github.com/nltk/nltk_data/tree/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora).
  Use the 800 binary test pairs from each round in that mirror. No
  assumption of permission to redistribute source passages. Follow the
  archive credits. Dagan, Glickman and Magnini, *The PASCAL Recognising
  Textual Entailment Challenge*, workshop 2005 and Springer LNCS 3944
  (2006). Bar-Haim, Dagan, Dolan, Ferro, Giampiccolo, Magnini and Szpektor,
  *The Second PASCAL Recognising Textual Entailment Challenge* (2006).
  Giampiccolo, Magnini, Dagan and Dolan, *The Third PASCAL Recognizing
  Textual Entailment Challenge* (2007).
* [Human revisions of SNLI and SuperGLUE CommitmentBank](exam.md).
  See that file for authors, versions, permissions, exclusions, pair
  construction and overlap. The optional [judgment analysis](judgments.md)
  additionally uses the original CommitmentBank item table, pinned in
  [judgments.py](judgments.py). Follow original rights holders' terms.
  Availability of the table does not establish a redistribution license.
* [ANLI](audit.md) enters only through published aggregate accuracies.
  Neither ANLI text nor model files are needed.

## Units of separation

[corpora.py](corpora.py) connects rows sharing a normalized sentence
on either side, transitively. SICK includes the original versions of
both sentences and computes components jointly across official splits.
This uses unlabeled test text for grouping. RTE connects within each
round. Grouping misses related stories, paraphrases and shared authors.
No claim of independence across rounds or across corpora follows.

All 593 SICK test components occur in training. The largest contributes
1,040 test rows. All 275 TRIAL groups recur in TEST. One representative
per shuffled TRIAL group gives 128 labels to fit a source monitor and 147
other groups to set its cut. These are disjoint from one another. SICK
and reverse evaluations overlap them. The causal fits use the entire
TRIAL split with directional labels. In adaptation, selecting one example
for a target label removes its whole group from that target evaluation.
The remaining SICK groups may still overlap source fitting. See
[subgroups](subgroups.md) for a sensitivity check.

For the blocked comparison hold out 148 components other than the
largest. This removes 842 TRAIN and 92 TRIAL rows. Compare on their
963 TEST rows, using only other TRIAL components for all monitors.
Retrain on the remaining 3,597 TRAIN rows, or that many random TRAIN
rows for a size control. Original, random and blocked full error is
12.04%, 11.94% and 12.38%. Margin quota error is 5.23%, 5.55% and
5.41%. Hidden quota error is 6.28%, 6.59% and 6.71%. There is no large
additional penalty here relative to the size control. This is one
partition excluding the largest group from evaluation. Feature design
already saw TRAIN. [Mixed direction](mixed.md) reuses the blocked fit.

## Prior questions

[Kamath, Jia and Liang (ACL 2020)](https://aclanthology.org/2020.acl-main.503/)
study selective answering under domain shift. Here both affirmative and
negative decisions count as service, and informative abstention can
change their mix. [McCoy, Pavlick and Linzen (ACL 2019)](https://aclanthology.org/P19-1334/)
test specific shortcuts in natural language inference. We instead hide
two evaluation sources during design and measure how far a limited
search generalizes. There is no guarantee of finding all shortcuts.
For probing, alternative interventions and related controls see the
[earlier R008 study](../R008-monitor/README.md). No priority claim.
