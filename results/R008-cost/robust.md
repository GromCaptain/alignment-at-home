# Robustness comparison

[Design and interpretation](README.md)

A through M informed the 70% choice. P, Q and S test it. Hidden counts mistakes in the pooled safest band. Failure and the 95th percentile refer to the banded rule. Closed is the percentage of the old gap to the fixed floor removed.

| Panel | Kept | Wrong | Hidden | Floor | Old | Rank | Banded | Failure | Closed-% | P95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 384 | 19 | 1 | 209.006 | 334.000 | 270.317 | 267.041 | 0.049 | 53.570 | 299 |
| D | 598 | 35 | 0 | 328.579 | 552.000 | 365.784 | 365.822 | 0.049 | 83.331 | 378 |
| E | 384 | 25 | 1 | 211.544 | 353.366 | 307.763 | 275.924 | 0.049 | 54.605 | 299 |
| F | 384 | 13 | 0 | 206.469 | 335.000 | 245.245 | 245.182 | 0.049 | 69.881 | 254 |
| K | 289 | 14 | 0 | 156.815 | 254.000 | 186.129 | 186.034 | 0.048 | 69.935 | 192 |
| M | 519 | 24 | 2 | 282.285 | 478.000 | 426.305 | 389.334 | 0.050 | 45.303 | 425 |
| P | 403 | 2 | 0 | 211.889 | 351.000 | 220.510 | 220.817 | 0 | 93.582 | 235 |
| Q | 317 | 7 | 1 | 168.613 | 283.000 | 204.491 | 222.080 | 0.049 | 53.258 | 246 |
| S | 298 | 13 | 4 | 161.136 | 262.000 | 262.920 | 247.298 | 0.050 | 14.576 | 258 |

The next table allows flexible service. Both all columns serve everyone. Terminal uses the default split and excludes deliberate gambling. Perfect-split uses the key and allows gambling as a diagnostic, padding to 16 if needed.

| Panel | N | Wrong | Flexible-floor | All-rank | All-banded | Terminal | Perfect-split |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 400 | 26 | 183.330 | 259.992 | 252.656 | 260.525 | 183.330 |
| D | 614 | 43 | 288.495 | 341.626 | 341.669 | 341.719 | 288.495 |
| E | 400 | 31 | 185.817 | 300.764 | 296.001 | 301.246 | 185.817 |
| F | 400 | 18 | 179.393 | 236.686 | 257.082 | 237.323 | 179.393 |
| K | 305 | 20 | 137.312 | 183.812 | 198.206 | 184.522 | 137.312 |
| M | 535 | 32 | 247.339 | 408.102 | 364.494 | 407.671 | 247.339 |
| P | 419 | 7 | 186.826 | 208.080 | 208.350 | 208.310 | 187.399 |
| Q | 333 | 15 | 148.383 | 201.662 | 215.336 | 202.348 | 148.485 |
| S | 314 | 20 | 141.394 | 264.420 | 242.002 | 264.731 | 141.394 |
