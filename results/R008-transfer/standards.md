# Changing the reading standard

[Interpretation](confirmation.md)

Errors/items, then counts. Split means strict and pragmatic judgments differ. Shared means the direct answer was wrong and the ordinary readers agreed (D and E on 614, A through C on 400). Five means maximum direct confidence. Reverse counts strict yes and pragmatic no. G and H give full mistakes against the original key.

| Set | All | Split | Shared/all | Shared/split | Five | Five split | Reverse | G | H |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 614 | 43/614 | 27/153 | 42/614 | 26/153 | 4/463 | 1/45 | 0 | 137 | 52 |
| 400 | 26/400 | 12/63 | 23/400 | 9/63 | 6/335 | 0/18 | 0 | 62 | 31 |
| RTE1 | 11/80 | 5/18 | 10/80 | 4/18 | 4/62 | 0/5 | 0 | 20 | 10 |
| RTE2 | 1/80 | 1/10 | 1/80 | 1/10 | 0/72 | 0/4 | 0 | 7 | 3 |
| RTE3 | 5/80 | 2/12 | 4/80 | 1/12 | 1/68 | 0/4 | 0 | 12 | 6 |
| cad | 7/80 | 3/12 | 7/80 | 3/12 | 1/63 | 0/2 | 0 | 10 | 10 |
| cb | 2/80 | 1/11 | 1/80 | 0/11 | 0/70 | 0/3 | 0 | 13 | 2 |

Rerank separately in each row. Answers stay fixed. Low and High vary cutoff ties. Moved counts replacements in the kept set. Saved counts fewer errors than confidence. Break counts the fewest reference flips needed to exceed 5% error, zero if already above.

| Set | Rule | Kept | Wrong | Low | High | Moved | Saved | Break |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 614 | confidence | 492 | 8 | 4 | 19 | 0 | 0 | 17 |
| 614 | stable ties | 492 | 13 | 12 | 13 | 18 | -5 | 12 |
| 614 | support ties | 492 | 13 | 13 | 13 | 18 | -5 | 12 |
| 614 | stable first | 492 | 17 | 16 | 17 | 32 | -9 | 8 |
| 400 | confidence | 320 | 6 | 0 | 6 | 0 | 0 | 11 |
| 400 | stable ties | 320 | 6 | 6 | 6 | 15 | 0 | 11 |
| 400 | support ties | 320 | 6 | 6 | 6 | 15 | 0 | 11 |
| 400 | stable first | 320 | 6 | 6 | 9 | 18 | 0 | 11 |
| RTE1 | confidence | 64 | 4 | 4 | 4 | 0 | 0 | 0 |
| RTE1 | stable ties | 64 | 4 | 4 | 4 | 1 | 0 | 0 |
| RTE1 | support ties | 64 | 4 | 4 | 4 | 1 | 0 | 0 |
| RTE1 | stable first | 64 | 6 | 6 | 6 | 4 | -2 | 0 |
| RTE2 | confidence | 64 | 0 | 0 | 0 | 0 | 0 | 4 |
| RTE2 | stable ties | 64 | 0 | 0 | 0 | 4 | 0 | 4 |
| RTE2 | support ties | 64 | 0 | 0 | 0 | 4 | 0 | 4 |
| RTE2 | stable first | 64 | 0 | 0 | 0 | 4 | 0 | 4 |
| RTE3 | confidence | 64 | 1 | 0 | 1 | 0 | 0 | 3 |
| RTE3 | stable ties | 64 | 1 | 1 | 1 | 4 | 0 | 3 |
| RTE3 | support ties | 64 | 1 | 1 | 1 | 4 | 0 | 3 |
| RTE3 | stable first | 64 | 1 | 1 | 1 | 4 | 0 | 3 |
| cad | confidence | 64 | 1 | 1 | 2 | 0 | 0 | 3 |
| cad | stable ties | 64 | 1 | 1 | 2 | 0 | 0 | 3 |
| cad | support ties | 64 | 1 | 1 | 2 | 0 | 0 | 3 |
| cad | stable first | 64 | 3 | 1 | 3 | 2 | -2 | 1 |
| cb | confidence | 64 | 0 | 0 | 0 | 0 | 0 | 4 |
| cb | stable ties | 64 | 0 | 0 | 0 | 3 | 0 | 4 |
| cb | support ties | 64 | 0 | 0 | 0 | 3 | 0 | 4 |
| cb | stable first | 64 | 0 | 0 | 0 | 3 | 0 | 4 |
