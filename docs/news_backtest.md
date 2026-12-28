# News backtest: trading on the news lists, and the minutes between two lists

Fixed in TRACK 3.171 (28 Dec 2026) before the first run. Free: no question is sent to Gemini. Every run replaces this file.


NEWS BACKTEST, 2026-12-28 15:44 UTC. Gemini: 448 story lines that came with a search. Listener: 110 items for the pool shares. Together, each story once: 202 stories of 13 shares (102 from Gemini only, 96 from the listener only, 4 from both). Claude has read 202 of 202 headlines.

1. STORIES WITH AND WITHOUT A PRICE JUMP (a jump = 2% within 5 minutes, from 5 minutes before the story to 60 minutes after it)

| | stories | touch the business | analyst's opinion | other |
|---|---|---|---|---|
| with a price jump | 13 | 11 | 1 | 1 |
| without a price jump | 116 | 74 | 14 | 28 |
| time unknown on a day with a jump | 7 | 4 | 3 | 0 |
| no prices stored | 66 | 41 | 0 | 25 |

When the stories with a clock time were published (New York time):

| | stories | touch the business | analyst's opinion | other |
|---|---|---|---|---|
| before the open | 57 | 39 | 13 | 5 |
| in the session | 22 | 13 | 2 | 7 |
| after the close | 37 | 23 | 0 | 14 |
| a day without a session | 5 | 3 | 0 | 2 |

2. A SOFTER PRICE TRIGGER AS A FREE ALARM. 12 business stories were published inside the session (30 minutes or more before the close). How many are followed, within 30 minutes, by a move of this size within 5 minutes; and how often that move happens anyway.

| move within 5 minutes | stories followed by it | it fires, per share per session | extra lists a day if 20 shares are watched |
|---|---|---|---|
| 0.50% | 6 of 12 | 4.38 | 88 |
| 0.75% | 4 of 12 | 2.30 | 46 |
| 1.00% | 0 of 12 | 1.26 | 25 |
| 1.50% | 0 of 12 | 0.44 | 9 |
| 2.00% | 0 of 12 | 0.16 | 3 |

3. TRADING ON THE LISTS. In at the first minute price after the list, out at the session's last price. Long US$70,000, short US$35,000 in the share. After fees and spread. bp = hundredths of a percent of the amount traded.
Each K is run with its lists started at 4 different minutes after 09:25 and the results are put together, so that no K wins by the luck of where its lists fall. Luck check: the direction of each share-day is a coin toss, 2,000 times.
A list = one question to gemini-4-carbon: 2.54 cents of tokens and 9.3 searches (measured, TRACK 3.170). A search is free inside the month's 5,000 and costs 1.4 cents past them.
Claude and Gemini both give up or down on 68 stories; they agree on 61.
Of 78 business stories with a clock time, 65 were published outside the session.

DIRECTION BY CLAUDE (blind); business stories; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 25.0 | -20.0 | -35.5 | -0.3 | 40% | +1,475 | 1 | 60.0% | 0.00 / 0.00 | +59 |
| 5 | 78.0 | 25.0 | -18.5 | -36.3 | +4.3 | 40% | +1,841 | 4 | 58.7% | 1.98 / 12.14 | +62 |
| 10 | 39.5 | 25.0 | -18.5 | -36.8 | +4.8 | 40% | +1,835 | 5 | 58.6% | 1.00 / 6.15 | +67 |
| 15 | 26.5 | 25.0 | -18.2 | -36.6 | +5.2 | 40% | +1,879 | 6 | 58.5% | 0.67 / 4.12 | +71 |
| 20 | 20.2 | 25.0 | -18.3 | -36.8 | +5.1 | 40% | +1,857 | 7 | 58.7% | 0.51 / 3.15 | +71 |
| 30 | 13.8 | 25.0 | -19.2 | -37.1 | +3.6 | 39% | +1,735 | 7 | 59.3% | 0.35 / 2.14 | +67 |
| 45 | 9.5 | 25.0 | -20.6 | -37.7 | +1.0 | 39% | +1,514 | 7 | 60.9% | 0.24 / 1.48 | +59 |
| 60 | 7.2 | 25.0 | -21.6 | -39.7 | +1.5 | 37% | +1,433 | 7 | 61.8% | 0.18 / 1.13 | +56 |
| 90 | 5.2 | 25.0 | -23.1 | -39.6 | -2.2 | 37% | +1,163 | 15 | 62.7% | 0.13 / 0.82 | +46 |
| 120 | 4.0 | 24.5 | -26.6 | -42.0 | -6.0 | 35% | +974 | 15 | 64.7% | 0.10 / 0.62 | +39 |
| 180 | 3.0 | 24.5 | -29.2 | -41.7 | -12.5 | 35% | +514 | 38 | 66.4% | 0.08 / 0.47 | +21 |
| 240 | 2.5 | 24.2 | -31.6 | -43.6 | -15.2 | 34% | +349 | 23 | 67.3% | 0.06 / 0.39 | +14 |
| 390 (one list a day) | 1.0 | 23.0 | -58.4 | -42.1 | -79.7 | 30% | -2,483 | 1289 | 79.8% | 0.03 / 0.16 | -108 |
-> 25 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

DIRECTION BY CLAUDE (blind); every kind of story; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 26.0 | -30.5 | -52.6 | -0.3 | 38% | +816 | 1 | 68.3% | 0.00 / 0.00 | +31 |
| 5 | 78.0 | 26.0 | -27.6 | -50.9 | +4.3 | 38% | +1,312 | 3 | 66.4% | 1.98 / 12.14 | +38 |
| 10 | 39.5 | 26.0 | -27.6 | -51.3 | +4.8 | 38% | +1,311 | 4 | 66.3% | 1.00 / 6.15 | +44 |
| 15 | 26.5 | 26.0 | -27.4 | -51.2 | +5.2 | 38% | +1,345 | 4 | 66.4% | 0.67 / 4.12 | +48 |
| 20 | 20.2 | 26.0 | -27.5 | -51.4 | +5.1 | 38% | +1,326 | 4 | 66.5% | 0.51 / 3.15 | +48 |
| 30 | 13.8 | 26.0 | -28.0 | -51.2 | +3.6 | 38% | +1,226 | 4 | 67.0% | 0.35 / 2.14 | +45 |
| 45 | 9.5 | 26.0 | -29.0 | -51.1 | +1.0 | 38% | +1,042 | 4 | 67.6% | 0.24 / 1.48 | +39 |
| 60 | 7.2 | 26.0 | -29.0 | -51.3 | +1.5 | 38% | +1,048 | 5 | 67.6% | 0.18 / 1.13 | +39 |
| 90 | 5.2 | 26.0 | -30.5 | -51.2 | -2.2 | 38% | +777 | 5 | 68.5% | 0.13 / 0.82 | +29 |
| 120 | 4.0 | 25.5 | -32.7 | -51.3 | -6.0 | 37% | +698 | 6 | 69.4% | 0.10 / 0.62 | +27 |
| 180 | 3.0 | 25.8 | -36.2 | -51.3 | -15.2 | 37% | +1 | 7 | 71.9% | 0.08 / 0.47 | -0 |
| 240 | 2.5 | 25.8 | -38.4 | -51.3 | -20.4 | 36% | -290 | 7 | 73.0% | 0.06 / 0.39 | -12 |
| 390 (one list a day) | 1.0 | 27.0 | -58.1 | -51.3 | -66.5 | 33% | -2,904 | 1280 | 82.3% | 0.03 / 0.16 | -108 |
-> 26 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

DIRECTION BY CLAUDE (blind); business stories; every list with a new story is its own trade; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 32.0 | -27.9 | -34.6 | -22.0 | 38% | -106 | 1 | 67.7% | 0.00 / 0.00 | -3 |
| 5 | 78.0 | 32.0 | -26.8 | -35.4 | -19.3 | 38% | +194 | 4 | 66.8% | 1.98 / 12.14 | -6 |
| 10 | 39.5 | 32.0 | -26.3 | -35.3 | -18.4 | 38% | +309 | 6 | 66.4% | 1.00 / 6.15 | +4 |
| 15 | 26.5 | 32.0 | -25.6 | -34.7 | -17.7 | 39% | +366 | 8 | 65.5% | 0.67 / 4.12 | +7 |
| 20 | 20.2 | 32.0 | -25.2 | -35.0 | -16.5 | 38% | +448 | 8 | 65.3% | 0.51 / 3.15 | +11 |
| 30 | 13.8 | 32.0 | -25.6 | -35.1 | -17.3 | 38% | +318 | 10 | 65.6% | 0.35 / 2.14 | +8 |
| 45 | 9.5 | 32.0 | -26.3 | -35.5 | -18.3 | 37% | +141 | 15 | 66.8% | 0.24 / 1.48 | +3 |
| 60 | 7.2 | 31.0 | -25.8 | -37.4 | -15.0 | 35% | +348 | 18 | 65.6% | 0.18 / 1.13 | +10 |
| 90 | 5.2 | 30.8 | -28.1 | -37.3 | -19.3 | 35% | -140 | 26 | 67.6% | 0.13 / 0.82 | -5 |
| 120 | 4.0 | 29.0 | -30.2 | -39.5 | -20.2 | 33% | +63 | 24 | 68.3% | 0.10 / 0.62 | +2 |
| 180 | 3.0 | 28.2 | -33.4 | -39.2 | -26.9 | 31% | -375 | 32 | 70.5% | 0.08 / 0.47 | -14 |
| 240 | 2.5 | 28.0 | -32.0 | -41.0 | -21.6 | 31% | -141 | 44 | 69.5% | 0.06 / 0.39 | -5 |
| 390 (one list a day) | 1.0 | 24.0 | -56.2 | -39.4 | -79.7 | 29% | -2,515 | 1280 | 79.8% | 0.03 / 0.16 | -105 |
-> 25 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); business stories; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 11.0 | +58.8 | +168.8 | -133.5 | 64% | +5,726 | 1 | 25.6% | 0.00 / 0.00 | +521 |
| 5 | 78.0 | 11.0 | +57.8 | +167.1 | -133.5 | 64% | +5,741 | 4 | 25.9% | 1.98 / 12.14 | +510 |
| 10 | 39.5 | 11.0 | +58.3 | +167.9 | -133.5 | 64% | +5,784 | 7 | 25.9% | 1.00 / 6.15 | +520 |
| 15 | 26.5 | 11.0 | +57.9 | +167.2 | -133.5 | 64% | +5,742 | 9 | 25.9% | 0.67 / 4.12 | +518 |
| 20 | 20.2 | 11.0 | +57.8 | +167.1 | -133.5 | 64% | +5,736 | 12 | 25.9% | 0.51 / 3.15 | +518 |
| 30 | 13.8 | 11.0 | +55.7 | +163.8 | -133.5 | 61% | +5,599 | 18 | 26.5% | 0.35 / 2.14 | +507 |
| 45 | 9.5 | 11.0 | +52.2 | +158.2 | -133.5 | 61% | +5,363 | 24 | 27.4% | 0.24 / 1.48 | +486 |
| 60 | 7.2 | 11.0 | +50.3 | +155.3 | -133.5 | 57% | +5,308 | 30 | 28.1% | 0.18 / 1.13 | +481 |
| 90 | 5.2 | 11.0 | +46.6 | +149.6 | -133.5 | 57% | +5,027 | 61 | 29.2% | 0.13 / 0.82 | +456 |
| 120 | 4.0 | 10.5 | +42.2 | +150.3 | -133.5 | 52% | +4,849 | 74 | 30.9% | 0.10 / 0.62 | +461 |
| 180 | 3.0 | 10.5 | +36.1 | +140.5 | -133.5 | 52% | +4,389 | 128 | 34.4% | 0.08 / 0.47 | +418 |
| 240 | 2.5 | 10.2 | +31.9 | +137.8 | -133.5 | 51% | +4,224 | 143 | 36.9% | 0.06 / 0.39 | +412 |
| 390 (one list a day) | 1.0 | 9.0 | +55.6 | +134.2 | -101.5 | 56% | +5,315 | 1330 | 31.4% | 0.03 / 0.16 | +590 |
-> 11 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); every kind of story; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 11.0 | +33.7 | +129.3 | -133.5 | 55% | +4,002 | 1 | 34.2% | 0.00 / 0.00 | +364 |
| 5 | 78.0 | 11.0 | +35.5 | +132.0 | -133.5 | 55% | +4,134 | 4 | 33.5% | 1.98 / 12.14 | +364 |
| 10 | 39.5 | 11.0 | +36.4 | +133.5 | -133.5 | 55% | +4,209 | 6 | 33.1% | 1.00 / 6.15 | +376 |
| 15 | 26.5 | 11.0 | +35.6 | +132.2 | -133.5 | 55% | +4,142 | 8 | 33.5% | 0.67 / 4.12 | +372 |
| 20 | 20.2 | 11.0 | +36.1 | +133.1 | -133.5 | 55% | +4,187 | 12 | 33.1% | 0.51 / 3.15 | +377 |
| 30 | 13.8 | 11.0 | +34.1 | +129.8 | -133.5 | 55% | +4,027 | 16 | 34.0% | 0.35 / 2.14 | +364 |
| 45 | 9.5 | 11.0 | +32.2 | +126.9 | -133.5 | 55% | +3,886 | 22 | 34.2% | 0.24 / 1.48 | +352 |
| 60 | 7.2 | 11.0 | +33.3 | +128.7 | -133.5 | 55% | +3,970 | 26 | 34.0% | 0.18 / 1.13 | +360 |
| 90 | 5.2 | 11.0 | +27.7 | +119.9 | -133.5 | 55% | +3,541 | 47 | 35.5% | 0.13 / 0.82 | +321 |
| 120 | 4.0 | 10.5 | +28.3 | +127.8 | -133.5 | 52% | +3,687 | 64 | 36.0% | 0.10 / 0.62 | +351 |
| 180 | 3.0 | 10.5 | +20.9 | +115.9 | -133.5 | 52% | +3,144 | 111 | 39.1% | 0.08 / 0.47 | +299 |
| 240 | 2.5 | 10.2 | +17.7 | +114.4 | -133.5 | 51% | +2,979 | 186 | 40.6% | 0.06 / 0.39 | +290 |
| 390 (one list a day) | 1.0 | 11.0 | +34.4 | +90.4 | -32.7 | 55% | +4,464 | 1312 | 35.0% | 0.03 / 0.16 | +406 |
-> 11 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); business stories; every list with a new story is its own trade; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 17.0 | +44.9 | +154.3 | -78.2 | 53% | +6,858 | 1 | 18.6% | 0.00 / 0.00 | +403 |
| 5 | 78.0 | 17.0 | +44.5 | +151.8 | -76.1 | 53% | +6,851 | 4 | 18.6% | 1.98 / 12.14 | +391 |
| 10 | 39.5 | 17.0 | +47.2 | +154.8 | -73.9 | 53% | +7,113 | 6 | 17.4% | 1.00 / 6.15 | +412 |
| 15 | 26.5 | 17.0 | +46.1 | +151.5 | -72.5 | 56% | +6,928 | 9 | 18.4% | 0.67 / 4.12 | +403 |
| 20 | 20.2 | 17.0 | +46.2 | +152.1 | -72.9 | 54% | +6,962 | 12 | 18.4% | 0.51 / 3.15 | +406 |
| 30 | 13.8 | 17.0 | +42.8 | +145.9 | -73.3 | 54% | +6,584 | 16 | 20.3% | 0.35 / 2.14 | +385 |
| 45 | 9.5 | 17.0 | +41.5 | +141.4 | -70.9 | 53% | +6,400 | 24 | 20.6% | 0.24 / 1.48 | +375 |
| 60 | 7.2 | 16.5 | +42.3 | +138.9 | -73.6 | 53% | +6,385 | 33 | 21.1% | 0.18 / 1.13 | +386 |
| 90 | 5.2 | 16.2 | +39.6 | +130.3 | -73.0 | 57% | +5,920 | 48 | 22.9% | 0.13 / 0.82 | +363 |
| 120 | 4.0 | 14.8 | +42.0 | +142.4 | -77.0 | 54% | +6,036 | 55 | 24.1% | 0.10 / 0.62 | +409 |
| 180 | 3.0 | 14.2 | +36.6 | +132.9 | -86.8 | 53% | +5,411 | 96 | 28.8% | 0.08 / 0.47 | +379 |
| 240 | 2.5 | 13.5 | +29.0 | +125.7 | -91.8 | 50% | +4,737 | 127 | 31.6% | 0.06 / 0.39 | +350 |
| 390 (one list a day) | 1.0 | 9.0 | +55.6 | +134.2 | -101.5 | 56% | +5,315 | 1330 | 31.4% | 0.03 / 0.16 | +590 |
-> 11 share-days carry a trade. TOO FEW TO JUDGE: the limit set before the run is 30. This is a first look, not a verdict.

4. WHICH X IS RIGHT. No X is given. Every X from 5 to 390 minutes in steps of 5 is tried (78 values), each with 4 starting minutes. Direction: Claude, blind; business stories; one trade per share per day.
Score of an X = US$ per share-day from its trades, less what its lists cost for that share-day (tokens and searches, searches at the paid price).
Best X on all 26 share-days: X = 20 minutes, US$+68 a share-day. The five best: 20 (US$+68), 15 (US$+68), 25 (US$+67), 30 (US$+65), 10 (US$+64). The worst: X = 390 (US$-96).
Chosen on the earlier half of the days: X = 25. On the later half that X gives US$+338 a share-day; the best X of the later half is 20 with US$+343.
How sure: the share-days are drawn again 1,000 times and the best X is taken each time. The best X fell in: 5 to 30 minutes: 87%; 35 to 60 minutes: 3%; 65 to 120 minutes: 5%; 125 to 240 minutes: 4%; 245 to 390 minutes: 2%.
-> X CANNOT BE NAMED YET: 26 share-days carry a trade and the limit set before the run is 30. The numbers above are a first look.

WHAT THIS CANNOT SHOW. (1) A headline found days later can be worded with the outcome, and Google ranks what turned out to matter: read every number as the most that could be there. (2) It takes for granted that a list returns what was published up to the minute it is asked; that is not measured yet (the freshness test). (3) Gemini's times were checked on four stories only. The forward record decides.
