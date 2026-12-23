# J24: is news traded against what was already in the price?

Made 2026-12-23 09:01 Taipei by `python -m src.expectation_retest run`. Registered in TRACK 3.160 before the first run. 2,466 company-sessions with a scored item (13 companies, 2010-06-04 to 2026-11-13; 2,610 scored items before one was kept per company and session). 'Before' and 'after' are the share's move minus the move of the chip fund SMH, in percentage points. The reader's score says what the item says; 'before' says what the share had already done.

## The centre cell: score limit 0.3, 5 sessions before, 5% before

| what the item says (reader's score) | what the share did before | items | separate days | after 1 session | after 2 | after 3 | share with a rise after 1 |
|---|---|---|---|---|---|---|---|
| bad | already fell | 29 | 29 (under 30) | -3.27 | -3.92 | -3.86 | 41% |
| bad | neither | 153 | 152 | -2.75 | -3.15 | -3.34 | 30% |
| bad | already rose | 12 | 12 (under 30) | -3.60 | -3.30 | -3.57 | 50% |
| neither | already fell | 124 | 121 | +0.02 | +0.46 | +0.60 | 46% |
| neither | neither | 1409 | 1238 | +0.05 | -0.03 | -0.02 | 50% |
| neither | already rose | 122 | 117 | -0.60 | -0.81 | -0.80 | 43% |
| good | already fell | 41 | 41 | +4.00 | +3.74 | +4.62 | 68% |
| good | neither | 504 | 448 | +1.78 | +1.73 | +1.74 | 58% |
| good | already rose | 72 | 69 | -0.24 | +0.29 | -0.12 | 43% |

## The founder's two statements

| statement | at the centre cell | cells of the 81 with 20 items on each side | the whole grid against 2,000 random mixes |
|---|---|---|---|
| RELIEF: bad news after a fall reacts better than bad news without one | -0.46 points (29 items after a fall, 165 without) | 48 | a grid this strong or stronger in 36.3% of the mixes: does not pass |
| SELL THE NEWS: good news after a rise reacts worse than good news without one | +2.19 points (72 items after a rise, 545 without) | 72 | a grid this strong or stronger in 5.1% of the mixes: does not pass |

A positive number supports the statement. Limits: items of different companies on one day are counted as separate (the column of separate days shows how many days stand behind a line); 'before' is a price measure of expectation, not a reading of what was expected; the scores are the reader's, made without knowledge of the price.

## Every cell, 1 session after (points; blank = fewer than 20 items on a side)

| score limit | sessions before | move before % | RELIEF gap | items after a fall / without | SELL THE NEWS gap | items after a rise / without |
|---|---|---|---|---|---|---|
| 0.2 | 3 | 3 | +1.14 | 47 / 230 | +1.10 | 122 / 635 |
| 0.2 | 3 | 5 | +0.39 | 23 / 254 | +0.76 | 45 / 712 |
| 0.2 | 3 | 8 |  | 9 / 268 |  | 15 / 742 |
| 0.3 | 3 | 3 | +1.54 | 41 / 153 | +1.35 | 103 / 514 |
| 0.3 | 3 | 5 |  | 19 / 175 | +0.96 | 38 / 579 |
| 0.3 | 3 | 8 |  | 8 / 186 |  | 14 / 603 |
| 0.5 | 3 | 3 |  | 18 / 67 | +1.00 | 67 / 334 |
| 0.5 | 3 | 5 |  | 12 / 73 | +0.58 | 26 / 375 |
| 0.5 | 3 | 8 |  | 7 / 78 |  | 11 / 390 |
| 0.2 | 5 | 3 | -0.00 | 65 / 212 | +0.81 | 188 / 569 |
| 0.2 | 5 | 5 | -0.57 | 36 / 241 | +1.86 | 83 / 674 |
| 0.2 | 5 | 8 |  | 16 / 261 | +0.91 | 38 / 719 |
| 0.3 | 5 | 3 | +0.01 | 51 / 143 | +0.77 | 162 / 455 |
| 0.3 | 5 | 5 | -0.46 | 29 / 165 | +2.19 | 72 / 545 |
| 0.3 | 5 | 8 |  | 14 / 180 | +1.29 | 34 / 583 |
| 0.5 | 5 | 3 | -0.64 | 24 / 61 | +0.70 | 113 / 288 |
| 0.5 | 5 | 5 |  | 17 / 68 | +2.13 | 50 / 351 |
| 0.5 | 5 | 8 |  | 10 / 75 | +0.73 | 24 / 377 |
| 0.2 | 10 | 3 | -0.22 | 84 / 193 | +1.12 | 249 / 508 |
| 0.2 | 10 | 5 | -0.53 | 57 / 220 | +1.03 | 145 / 612 |
| 0.2 | 10 | 8 | +0.52 | 31 / 246 | +1.70 | 71 / 686 |
| 0.3 | 10 | 3 | +0.10 | 67 / 127 | +1.25 | 209 / 408 |
| 0.3 | 10 | 5 | -0.14 | 45 / 149 | +1.27 | 124 / 493 |
| 0.3 | 10 | 8 | +1.13 | 24 / 170 | +1.90 | 63 / 554 |
| 0.5 | 10 | 3 | -0.58 | 37 / 48 | +1.12 | 143 / 258 |
| 0.5 | 10 | 5 | -0.59 | 26 / 59 | +1.16 | 87 / 314 |
| 0.5 | 10 | 8 |  | 13 / 72 | +1.53 | 46 / 355 |
