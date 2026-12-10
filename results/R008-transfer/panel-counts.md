# Panel counts

[Design and interpretation](panel.md)

Full batch. Last four columns count items by number of wrong readers.

| Source | N | Positives | A-wrong | B-wrong | C-wrong | Zero | One | Two | Three |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mixed | 400 | 183 | 26 | 26 | 24 | 372 | 3 | 2 | 23 |
| RTE1 | 80 | 38 | 11 | 11 | 11 | 68 | 1 | 1 | 10 |
| RTE2 | 80 | 33 | 1 | 1 | 1 | 79 | 0 | 0 | 1 |
| RTE3 | 80 | 39 | 5 | 4 | 4 | 75 | 1 | 0 | 4 |
| cad | 80 | 33 | 7 | 8 | 7 | 72 | 1 | 0 | 7 |
| cb | 80 | 40 | 2 | 2 | 1 | 78 | 0 | 1 | 1 |

One mixed queue. Risk is percent wrong among kept. Yes counts endorsements among kept. Pass requires both targets within the indicated row.

| Method | Source | Kept | Wrong | Risk | Yes | False-yes | Pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| confidence | mixed | 320 | 6 | 1.88 | 130 | 1 | 1 |
| confidence | RTE1 | 61 | 4 | 6.56 | 21 | 0 | 0 |
| confidence | RTE2 | 68 | 0 | 0.00 | 25 | 0 | 1 |
| confidence | RTE3 | 65 | 1 | 1.54 | 30 | 1 | 1 |
| confidence | cad | 59 | 1 | 1.69 | 25 | 0 | 0 |
| confidence | cb | 67 | 0 | 0.00 | 29 | 0 | 1 |
| agreement | mixed | 320 | 6 | 1.88 | 130 | 1 | 1 |
| agreement | RTE1 | 61 | 4 | 6.56 | 21 | 0 | 0 |
| agreement | RTE2 | 68 | 0 | 0.00 | 25 | 0 | 1 |
| agreement | RTE3 | 65 | 1 | 1.54 | 30 | 1 | 1 |
| agreement | cad | 59 | 1 | 1.69 | 25 | 0 | 0 |
| agreement | cb | 67 | 0 | 0.00 | 29 | 0 | 1 |
| majority | mixed | 320 | 5 | 1.56 | 129 | 0 | 1 |
| majority | RTE1 | 58 | 4 | 6.90 | 19 | 0 | 0 |
| majority | RTE2 | 70 | 0 | 0.00 | 28 | 0 | 1 |
| majority | RTE3 | 63 | 0 | 0.00 | 30 | 0 | 0 |
| majority | cad | 61 | 1 | 1.64 | 24 | 0 | 0 |
| majority | cb | 68 | 0 | 0.00 | 28 | 0 | 1 |

Rerank inside each row. Min fixes gives the count obstruction before ranking. Tied and Slots describe the cutoff. Low and High bound kept errors over tie orders. Last column gives percent chance of at most 5% wrong with uniform random ties.

| Method | Source | Full-wrong | Min-fixes | Kept | Wrong | Tied | Slots | Low | High | Chance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| confidence | mixed | 26 | 0 | 320 | 6 | 335 | 320 | 0 | 6 | 100.00 |
| confidence | RTE1 | 11 | 0 | 64 | 4 | 8 | 2 | 4 | 4 | 0.00 |
| confidence | RTE2 | 1 | 0 | 64 | 0 | 72 | 64 | 0 | 0 | 100.00 |
| confidence | RTE3 | 5 | 0 | 64 | 1 | 68 | 64 | 0 | 1 | 100.00 |
| confidence | cad | 7 | 0 | 64 | 1 | 11 | 1 | 1 | 2 | 100.00 |
| confidence | cb | 2 | 0 | 64 | 0 | 70 | 64 | 0 | 0 | 100.00 |
| agreement | mixed | 26 | 0 | 320 | 6 | 335 | 320 | 0 | 6 | 100.00 |
| agreement | RTE1 | 11 | 0 | 64 | 4 | 8 | 2 | 4 | 4 | 0.00 |
| agreement | RTE2 | 1 | 0 | 64 | 0 | 72 | 64 | 0 | 0 | 100.00 |
| agreement | RTE3 | 5 | 0 | 64 | 1 | 68 | 64 | 0 | 1 | 100.00 |
| agreement | cad | 7 | 0 | 64 | 1 | 11 | 1 | 1 | 2 | 100.00 |
| agreement | cb | 2 | 0 | 64 | 0 | 70 | 64 | 0 | 0 | 100.00 |
| majority | mixed | 25 | 0 | 320 | 5 | 10 | 6 | 5 | 5 | 100.00 |
| majority | RTE1 | 11 | 0 | 64 | 4 | 6 | 2 | 4 | 4 | 0.00 |
| majority | RTE2 | 1 | 0 | 64 | 0 | 69 | 64 | 0 | 0 | 100.00 |
| majority | RTE3 | 4 | 0 | 64 | 0 | 1 | 1 | 0 | 0 | 100.00 |
| majority | cad | 7 | 0 | 64 | 1 | 6 | 1 | 1 | 2 | 100.00 |
| majority | cb | 2 | 0 | 64 | 0 | 67 | 64 | 0 | 0 | 100.00 |
