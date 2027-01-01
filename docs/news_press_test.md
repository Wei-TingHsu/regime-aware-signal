# The press of the past: the test read once

Fixed in TRACK 3.176 before its run. Stories: the GDELT Project's article list (https://www.gdeltproject.org/), stamped by the index at the time. Headlines belong to their publishers.


THE PRESS OF THE PAST, 2027-01-01 08:55 UTC. Share-days with stored minute prices: 500; covered by the files on this computer: 500 (2026-11-25 to 2026-12-31).
Stories with 2 or more publishers: 4,028 (1,678 with 3 or more, 958 with 5 or more). Headlines read by Claude (prompt headline-v2-2026-12-30): 3,921 of 3,921.
Claude's sorting of the 3,921 headlines: about the company 3,580 (91%), not about it 341. Of those about it: business 1,998, analyst's view 537, other 1,045; direction up 939, down 1,432, none 1,209.
Not about the company, by name: NVDA 54 of 1308, AMZN 100 of 539, AAPL 59 of 490, GOOG 53 of 468, META 11 of 295, MSFT 13 of 229, MU 8 of 130, ORCL 12 of 79.

THE VERDICT (first reading). Entry 5 minutes after the index saw the story's 2nd, 3rd or 5th publisher; out at the session's last price; one trade a share a day (the first story); long US$70,000, short US$35,000; after fees and spread. Headlines not about the company and headlines that report a price move are left out.
'against the pool' = less what the other pool shares did over the same minutes. bp = hundredths of a percent.

T1. BOTH SIDES on Claude's direction, business stories

| publishers | trades | average after cost, bp | against the pool, bp | earlier half of the days | later half | won | reached by a coin toss on the direction |
|---|---|---|---|---|---|---|---|
| 2 or more | 256 | -4.6 | +4.6 | -22.0 | +17.9 | 47% | 47.3% |
| 3 or more (MAIN) | 171 | -7.6 | -3.4 | -26.9 | +16.1 | 48% | 56.4% |
| 5 or more | 140 | -2.0 | +6.8 | -16.7 | +15.5 | 51% | 41.2% |
| control: 'other' stories, 3 or more | 30 | -19.9 | -23.9 | | | 40% | 62.1% |

T2. UP ONLY AND DOWN ONLY, business stories

| publishers | Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 or more | any | 198 | +28.0 | -12.7 | 53% | 74.4% | 194 | -31.6 | +8.9 | 43% | 11.8% |
| 2 or more | 0.6 or more | 103 | +46.0 | -2.5 | 58% | 42.6% | 136 | -46.6 | +1.9 | 42% | 30.9% |
| 3 or more (MAIN) | any | 123 | +22.7 | -9.2 | 56% | 64.3% | 136 | -19.0 | +21.7 | 43% | 2.4% |
| 3 or more | 0.6 or more | 57 | +42.0 | -14.0 | 61% | 67.7% | 95 | -27.4 | +16.1 | 44% | 9.9% |
| 5 or more | any | 90 | +29.9 | -11.1 | 59% | 67.2% | 107 | -13.0 | +29.9 | 43% | 1.1% |
| 5 or more | 0.6 or more | 38 | +59.3 | -32.5 | 61% | 88.8% | 74 | -18.1 | +28.3 | 43% | 3.9% |

T1b. THE HOLDING TIME, business stories, 3 publishers or more. MAIN: out at the session's last price (the founder's rule of 28 Dec). The other rows are shown and decide nothing.

| out | BOTH SIDES: trades | average after cost, bp | by a coin toss | UP ONLY: trades | against the pool, bp | by chance | DOWN ONLY: trades | against the pool, bp | by chance |
|---|---|---|---|---|---|---|---|---|---|
| after 30 minutes | 173 | -1.9 | 32.9% | 124 | -6.1 | 55.6% | 137 | +1.9 | 14.9% |
| after 60 minutes | 173 | -4.9 | 48.8% | 124 | -5.3 | 52.8% | 137 | +3.4 | 16.1% |
| after 120 minutes | 173 | -8.1 | 62.6% | 124 | -14.2 | 80.5% | 137 | +10.3 | 4.5% |
| the last price of the session (MAIN) | 171 | -7.6 | 56.4% | 123 | -9.2 | 64.3% | 136 | +21.7 | 2.4% |

T3. THE KIND OF NEWS. Stories that reached 3 publishers inside the session: how far the share moved against the pool in the next 60 minutes (without its sign). The first story of each kind on a share-day.

| kind (Claude) | stories | middle move, bp | average move, bp |
|---|---|---|---|
| business | 105 | 39 | 46 |
| analyst's view | 3 | 43 | 35 |
| other | 68 | 28 | 39 |
Business above other by luck alone in 2.9% of 2,000 mixes of the labels.

| minutes after the story | business: stories | middle move, bp | other: stories | middle move, bp | by luck alone |
|---|---|---|---|---|---|
| 15 | 32 | 17 | 36 | 13 | 19.1% |
| 30 | 32 | 18 | 36 | 26 | 86.0% |
| 60 (MAIN) | 32 | 31 | 36 | 32 | 53.6% |
| 120 | 32 | 35 | 36 | 38 | 56.6% |

T4. THE SIZE. The first story of a share-day (same stories as T3, any kind): Claude's size call against the move of the next 60 minutes.

| Claude's size | stories | middle move, bp | average move, bp |
|---|---|---|---|
| 2 or 3 (medium, large) | 32 | 45 | 50 |
| 0 or 1 (none, small) | 104 | 38 | 46 |
Larger above smaller by luck alone in 16.6% of 2,000 mixes of the labels.

| minutes after the story | size 2 or 3: stories | middle move, bp | size 0 or 1: stories | middle move, bp | by luck alone |
|---|---|---|---|---|---|
| 15 | 17 | 23 | 51 | 12 | 1.0% |
| 30 | 17 | 35 | 51 | 20 | 1.8% |
| 60 (MAIN) | 17 | 45 | 51 | 31 | 16.8% |
| 120 | 17 | 20 | 51 | 37 | 93.8% |

T5. THE SHAPE OF THE DAY (the founder's hypothesis of 1 Jan). A share-day has FUNDAMENTAL NEWS when a story that Claude read as 'business' and about the company had 3 publishers or more, first seen by the index between the close before and this session's close. The two short sessions (27 Nov, 24 Dec) are left out.
straightness = the session's net move divided by all its moves up and down in steps of 15 minutes, the share against the other pool shares: 1 = a straight slope, about 0.15 to 0.20 = steps that are a coin toss. line fit = how well a straight line fits the path (1 = exactly).

| share-days | number | straightness, middle | line fit, middle | net move against the pool, middle bp | first hour and the rest went the same way |
|---|---|---|---|---|---|
| fundamental news, one direction only (MAIN) | 89 | 0.23 | 0.31 | 109 | 47% |
|   of those: first seen before the open | 82 | 0.23 | 0.33 | 107 | 46% |
|   of those: first seen inside the session | 7 | 0.27 | 0.21 | 136 | 57% |
| fundamental news in both directions | 82 | 0.20 | 0.33 | 96 | 50% |
| any fundamental news | 171 | 0.22 | 0.32 | 101 | 49% |
| no fundamental news | 289 | 0.17 | 0.34 | 95 | 41% |
MAIN: on the shares that have both kinds of days (79 days with fundamental news in one direction, 220 without any), straightness is +0.013 higher on the days with fundamental news than on the same share's days without; luck alone gives that or more in 22.9% of 2,000 mixes.
Direction: on 83 days with fundamental news in one direction, the session's net move against the pool went the way of the news on 46 (55%); a coin gives 46 or more in 19.0%.
The same with other values (shown; they decide nothing):

| publishers | step, minutes | against the pool | days with fundamental news, one direction | days without | straightness with, middle | without, middle | difference inside the same share | by luck alone |
|---|---|---|---|---|---|---|---|---|
| 2 or more | 5 | yes | 132 | 207 | 0.11 | 0.09 | -0.008 | 79.2% |
| 2 or more | 15 | yes | 132 | 207 | 0.19 | 0.17 | -0.014 | 80.4% |
| 2 or more | 30 | yes | 132 | 207 | 0.27 | 0.23 | -0.015 | 75.6% |
| 3 or more | 5 | yes | 89 | 289 | 0.13 | 0.09 | +0.009 | 17.5% |
| 3 or more | 15 | yes | 89 | 289 | 0.23 | 0.17 | +0.013 | 22.9% | MAIN
| 3 or more | 15 | no (the share alone) | 89 | 289 | 0.21 | 0.22 | +0.001 | 46.1% |
| 3 or more | 30 | yes | 89 | 289 | 0.31 | 0.24 | +0.014 | 27.0% |
| 5 or more | 5 | yes | 92 | 318 | 0.12 | 0.10 | -0.006 | 72.0% |
| 5 or more | 15 | yes | 92 | 318 | 0.22 | 0.17 | -0.010 | 73.6% |
| 5 or more | 30 | yes | 92 | 318 | 0.31 | 0.25 | -0.017 | 78.0% |
| the session is split after | with fundamental news: both parts the same way | without |
|---|---|---|
| 30 minutes | 46% of 89 | 41% of 289 |
| 60 minutes | 47% of 89 | 41% of 289 |
| 120 minutes | 54% of 89 | 44% of 289 |

THE FIVE ANSWERS, by the rules fixed before the run (TRACK 3.171, 3.172, 3.176, 3.177):
  1. Trading both sides on Claude's direction: DOES NOT PAY (171 trades, -7.6 bp a trade after cost, a coin toss does as well in 56.4%; needed: 30 trades, above 0, under 5%, above 0 in both halves).
  2. Long only: DOES NOT GAIN (123 trades, -9.2 bp a trade against the pool, by chance 64.3%; needed: 30 trades, above 0 against the pool, under 5%). Short only: 136 trades, +21.7 bp against the pool, by chance 2.4%.
  3. Fundamental or not: Claude's 'business' label DOES mark the news that moves the share more (needed: 30 stories of each kind, a larger middle move, under 5%).
  4. Size of the effect: Claude's size call DOES NOT go with a larger move (same rule).
  5. The shape of the day: fundamental news DOES NOT go with a straighter session (79 days with it, 220 without, inside the same shares; difference +0.013, by luck 22.9%; needed: 30 days of each kind, straighter, under 5%). The net move went the way of the news on 46 of 83 days.
Limits: one month, 20 shares, a falling and rebounding December for the chip names; sites of one owner still count as several publishers; the index's times are steps of 15 minutes; a headline, not the article, was read. The forward record of the watcher decides from here.
