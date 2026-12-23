# E-1, version 1: news against what the earlier news said

Made 2026-12-23 23:06 Taipei by `python -m src.expectation_model run`. Design: `docs/EXPECTATION_MODEL.md` (TRACK 3.161, 3.163), fixed before the first run. 2,467 items (one per company and reaction session; 13 companies, 2010-06-04 to 2026-11-13); 1,341 before 2020 for fitting, 1,126 from 2020 for judging. At the centre (30 days, half-life 10 days, thread = the company, 1 session) 1,711 items have at least one earlier item; the middle item has 2 earlier items and a blur of 0.05.

## The verdict

Average gain over the 24 cells that are large enough: **+0.15%** of today's squared error on 2020 to 2026. A grid this good or better in **5.4%** of 2,000 random mixes: **does not pass** (limit 5%, and the gain must be above zero).

## The centre cell

Fitted on 954 items before 2020: reaction = +0.062 +2.145 x score -0.092 x surprise -0.039 x price before. Judged on 757 items from 2020: gain +0.24%.

| what the number means | value |
|---|---|
| b1: points of reaction for a score of +1 with no surprise and no move before | +2.14 |
| b2: extra points for a surprise of +1 (the item says more than the earlier news did) | -0.09 |
| b3: points for each point the share had already gained on the fund in the 5 sessions before | -0.039 |
| gain with the surprise alone (no price term) | +0.03% |
| gain with the price term alone (no surprise) | +0.21% |

## Every cell

| days D | half-life | thread | sessions after | items fitted | items judged | gain % | b2 surprise | b3 price before |
|---|---|---|---|---|---|---|---|---|
| 10 | 3 | company | 1 | 520 | 394 | -0.63 | +0.39 | +0.027 |
| 10 | 3 | company | 2 | 520 | 394 | -0.45 | +1.19 | +0.026 |
| 10 | 3 | company | 3 | 520 | 394 | -0.08 | +1.22 | -0.000 |
| 10 | 3 | company and kind | 1 | too few | too few | | | |
| 10 | 3 | company and kind | 2 | too few | too few | | | |
| 10 | 3 | company and kind | 3 | too few | too few | | | |
| 10 | 10 | company | 1 | 520 | 394 | -0.67 | +0.42 | +0.028 |
| 10 | 10 | company | 2 | 520 | 394 | -0.51 | +1.26 | +0.027 |
| 10 | 10 | company | 3 | 520 | 394 | -0.14 | +1.27 | +0.000 |
| 10 | 10 | company and kind | 1 | too few | too few | | | |
| 10 | 10 | company and kind | 2 | too few | too few | | | |
| 10 | 10 | company and kind | 3 | too few | too few | | | |
| 30 | 10 | company | 1 | 954 | 757 | +0.24 | -0.09 | -0.039 |
| 30 | 10 | company | 2 | 954 | 757 | +0.11 | +0.05 | -0.074 |
| 30 | 10 | company | 3 | 954 | 757 | -0.14 | +0.18 | -0.087 |
| 30 | 10 | company and kind | 1 | too few | too few | | | |
| 30 | 10 | company and kind | 2 | too few | too few | | | |
| 30 | 10 | company and kind | 3 | too few | too few | | | |
| 30 | 30 | company | 1 | 954 | 757 | +0.24 | -0.11 | -0.039 |
| 30 | 30 | company | 2 | 954 | 757 | +0.11 | +0.05 | -0.074 |
| 30 | 30 | company | 3 | 954 | 757 | -0.13 | +0.17 | -0.087 |
| 30 | 30 | company and kind | 1 | too few | too few | | | |
| 30 | 30 | company and kind | 2 | too few | too few | | | |
| 30 | 30 | company and kind | 3 | too few | too few | | | |
| 90 | 30 | company | 1 | 1270 | 1063 | +0.78 | -0.41 | -0.047 |
| 90 | 30 | company | 2 | 1270 | 1063 | +0.65 | -0.50 | -0.047 |
| 90 | 30 | company | 3 | 1270 | 1063 | +0.41 | -0.56 | -0.071 |
| 90 | 30 | company and kind | 1 | 670 | 512 | +0.99 | +1.61 | -0.051 |
| 90 | 30 | company and kind | 2 | 670 | 512 | +0.46 | +1.60 | -0.083 |
| 90 | 30 | company and kind | 3 | 670 | 512 | -0.47 | +1.47 | -0.099 |
| 90 | 90 | company | 1 | 1270 | 1063 | +0.77 | -0.36 | -0.047 |
| 90 | 90 | company | 2 | 1270 | 1063 | +0.70 | -0.48 | -0.047 |
| 90 | 90 | company | 3 | 1270 | 1063 | +0.46 | -0.55 | -0.071 |
| 90 | 90 | company and kind | 1 | 670 | 512 | +1.01 | +1.61 | -0.051 |
| 90 | 90 | company and kind | 2 | 670 | 512 | +0.47 | +1.59 | -0.083 |
| 90 | 90 | company and kind | 3 | 670 | 512 | -0.47 | +1.48 | -0.100 |

Limits: a thread here is only 'the same company' or 'the same company and kind of item', so two unrelated matters of one company fall into one thread; the scores are the reader's; items of several companies on one day are counted as separate. Version 2 has the reader name the thread, its stage and what is expected next.
