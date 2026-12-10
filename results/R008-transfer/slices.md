# Searching for confident mistakes

[Interpretation](confirmation.md). Entries give errors/items. A fits the rule. D tests it. Each row searches separately using all scores or only confidence five. Expected gives errors caught in D by uniform flags matching the count at each signed confidence.

| Search | Rule | A | Flagged A | D | Flagged D | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| all | h_length <= 0.75 AND char_recall <= 0.5652173913043478 | 11/80 | 4/8 | 43/614 | 6/56 | 5.39 |
| five | char_recall <= 0.5833333333333334 AND p_cue_a > 0.0 | 4/62 | 3/7 | 4/463 | 1/48 | 0.52 |

Original RTE1 task codes are a separate descriptive partition. Zero denominator means absent.

| Task | A | Five | D | Five |
| --- | --- | --- | --- | --- |
| CD | 1/18 | 0/15 | 9/121 | 0/101 |
| IE | 1/10 | 1/8 | 1/76 | 0/69 |
| IR | 3/16 | 1/13 | 2/57 | 1/46 |
| MT | 3/11 | 1/5 | 14/109 | 0/55 |
| PP | 2/5 | 1/4 | 3/40 | 1/34 |
| QA | 1/14 | 0/12 | 9/114 | 2/81 |
| RC | 0/6 | 0/5 | 5/97 | 0/77 |
