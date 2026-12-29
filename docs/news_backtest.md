# News backtest: trading on the news lists, and the minutes between two lists

Fixed in TRACK 3.171 (28 Dec 2026) before the first run. Free: no question is sent to Gemini. Every run replaces this file.


NEWS BACKTEST, 2026-12-29 01:48 UTC. Gemini: 647 story lines that came with a search. Listener: 110 items for the pool shares. Together, each story once: 364 stories of 17 shares (263 from Gemini only, 95 from the listener only, 6 from both). Claude has read 364 of 364 headlines.

1. STORIES WITH AND WITHOUT A PRICE JUMP (a jump = 2% within 5 minutes, from 5 minutes before the story to 60 minutes after it)

| | stories | touch the business | analyst's opinion | other |
|---|---|---|---|---|
| with a price jump | 30 | 23 | 5 | 2 |
| without a price jump | 223 | 151 | 26 | 46 |
| time unknown on a day with a jump | 12 | 8 | 3 | 1 |
| no prices stored | 99 | 71 | 2 | 26 |

When the stories with a clock time were published (New York time):

| | stories | touch the business | analyst's opinion | other |
|---|---|---|---|---|
| before the open | 108 | 75 | 25 | 8 |
| in the session | 51 | 36 | 3 | 12 |
| after the close | 74 | 48 | 2 | 24 |
| a day without a session | 7 | 5 | 0 | 2 |

2. A SOFTER PRICE TRIGGER AS A FREE ALARM. 32 business stories were published inside the session (30 minutes or more before the close). How many are followed, within 30 minutes, by a move of this size within 5 minutes; and how often that move happens anyway.

| move within 5 minutes | stories followed by it | it fires, per share per session | extra lists a day if 20 shares are watched |
|---|---|---|---|
| 0.50% | 13 of 32 | 3.74 | 75 |
| 0.75% | 7 of 32 | 1.89 | 38 |
| 1.00% | 1 of 32 | 1.00 | 20 |
| 1.50% | 0 of 32 | 0.33 | 7 |
| 2.00% | 0 of 32 | 0.12 | 2 |

3. TRADING ON THE LISTS. In at the first minute price after the list, out at the session's last price. Long US$70,000, short US$35,000 in the share. After fees and spread. bp = hundredths of a percent of the amount traded.
Each K is run with its lists started at 4 different minutes after 09:25 and the results are put together, so that no K wins by the luck of where its lists fall. Luck check: the direction of each share-day is a coin toss, 2,000 times.
A list = one question to gemini-4-carbon: 2.54 cents of tokens and 9.3 searches (measured, TRACK 3.170). A search is free inside the month's 5,000 and costs 1.4 cents past them.
Claude and Gemini both give up or down on 164 stories; they agree on 154.
Of 164 business stories with a clock time, 128 were published outside the session.

DIRECTION BY CLAUDE (blind); business stories; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 42.0 | -28.4 | -26.0 | -31.2 | 38% | -1,930 | 1 | 71.5% | 0.00 / 0.00 | -46 |
| 5 | 78.0 | 42.0 | -31.5 | -25.7 | -38.5 | 36% | -2,720 | 4 | 74.1% | 1.98 / 12.14 | -77 |
| 10 | 39.5 | 42.0 | -31.2 | -25.7 | -37.9 | 36% | -2,685 | 8 | 73.9% | 1.00 / 6.15 | -70 |
| 15 | 26.5 | 42.0 | -30.0 | -24.6 | -36.6 | 38% | -2,491 | 9 | 73.6% | 0.67 / 4.12 | -63 |
| 20 | 20.2 | 42.0 | -30.2 | -24.9 | -36.7 | 36% | -2,533 | 12 | 73.7% | 0.51 / 3.15 | -63 |
| 30 | 13.8 | 42.0 | -30.0 | -24.9 | -36.1 | 37% | -2,543 | 18 | 73.6% | 0.35 / 2.14 | -63 |
| 45 | 9.5 | 42.0 | -30.2 | -25.4 | -36.0 | 38% | -2,671 | 26 | 74.2% | 0.24 / 1.48 | -65 |
| 60 | 7.2 | 42.2 | -31.9 | -27.0 | -37.8 | 36% | -2,945 | 36 | 76.4% | 0.18 / 1.13 | -71 |
| 90 | 5.2 | 42.5 | -33.3 | -26.2 | -41.6 | 36% | -3,314 | 66 | 77.8% | 0.13 / 0.82 | -79 |
| 120 | 4.0 | 42.5 | -33.0 | -27.7 | -39.3 | 36% | -3,207 | 104 | 76.0% | 0.10 / 0.62 | -76 |
| 180 | 3.0 | 42.2 | -33.3 | -26.9 | -40.9 | 37% | -3,454 | 172 | 76.0% | 0.08 / 0.47 | -82 |
| 240 | 2.5 | 42.5 | -32.7 | -28.2 | -37.9 | 38% | -3,229 | 629 | 75.9% | 0.06 / 0.39 | -76 |
| 390 (one list a day) | 1.0 | 48.0 | -31.5 | -26.4 | -38.1 | 38% | -1,243 | 1289 | 76.2% | 0.03 / 0.16 | -26 |
-> 42 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

DIRECTION BY CLAUDE (blind); every kind of story; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 49.0 | -27.2 | -47.1 | -8.1 | 39% | -2,419 | 1 | 72.2% | 0.00 / 0.00 | -49 |
| 5 | 78.0 | 49.0 | -32.1 | -48.1 | -16.7 | 35% | -4,064 | 5 | 77.2% | 1.98 / 12.14 | -95 |
| 10 | 39.5 | 49.0 | -32.7 | -48.8 | -17.3 | 35% | -4,315 | 8 | 78.0% | 1.00 / 6.15 | -94 |
| 15 | 26.5 | 49.0 | -32.7 | -32.1 | -33.3 | 36% | -4,459 | 11 | 79.3% | 0.67 / 4.12 | -95 |
| 20 | 20.2 | 49.0 | -32.9 | -32.4 | -33.6 | 36% | -4,522 | 13 | 77.2% | 0.51 / 3.15 | -95 |
| 30 | 13.8 | 49.0 | -32.0 | -29.8 | -34.6 | 36% | -4,332 | 21 | 78.7% | 0.35 / 2.14 | -91 |
| 45 | 9.5 | 49.0 | -31.6 | -28.8 | -34.8 | 37% | -4,271 | 35 | 78.3% | 0.24 / 1.48 | -89 |
| 60 | 7.2 | 49.2 | -32.5 | -28.9 | -36.5 | 36% | -4,442 | 51 | 77.8% | 0.18 / 1.13 | -91 |
| 90 | 5.2 | 49.5 | -34.6 | -29.5 | -40.3 | 37% | -5,128 | 81 | 80.2% | 0.13 / 0.82 | -104 |
| 120 | 4.0 | 49.5 | -32.2 | -27.1 | -37.9 | 37% | -4,396 | 1055 | 78.8% | 0.10 / 0.62 | -89 |
| 180 | 3.0 | 49.0 | -37.2 | -35.9 | -38.7 | 38% | -6,109 | 1055 | 80.5% | 0.08 / 0.47 | -125 |
| 240 | 2.5 | 49.0 | -41.4 | -44.5 | -37.9 | 37% | -7,434 | 1055 | 83.5% | 0.06 / 0.39 | -152 |
| 390 (one list a day) | 1.0 | 55.0 | -52.6 | -53.2 | -51.9 | 35% | -10,199 | 1289 | 88.4% | 0.03 / 0.16 | -186 |
-> 49 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

DIRECTION BY CLAUDE (blind); business stories; every list with a new story is its own trade; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 59.0 | -10.7 | -5.8 | -15.1 | 42% | +3,051 | 1 | 57.2% | 0.00 / 0.00 | +52 |
| 5 | 78.0 | 59.0 | -12.6 | -4.8 | -19.7 | 42% | +2,194 | 4 | 59.2% | 1.98 / 12.14 | +25 |
| 10 | 39.5 | 59.0 | -12.6 | -5.3 | -19.1 | 42% | +2,168 | 7 | 58.8% | 1.00 / 6.15 | +31 |
| 15 | 26.5 | 59.0 | -12.4 | -6.2 | -18.0 | 44% | +2,047 | 8 | 59.3% | 0.67 / 4.12 | +31 |
| 20 | 20.2 | 59.0 | -12.0 | -6.0 | -17.4 | 43% | +2,198 | 11 | 58.9% | 0.51 / 3.15 | +34 |
| 30 | 13.8 | 59.0 | -11.9 | -7.1 | -16.2 | 44% | +2,082 | 15 | 58.6% | 0.35 / 2.14 | +33 |
| 45 | 9.5 | 59.0 | -11.7 | -6.1 | -16.8 | 44% | +1,925 | 23 | 58.3% | 0.24 / 1.48 | +31 |
| 60 | 7.2 | 58.0 | -13.2 | -8.6 | -17.6 | 43% | +1,485 | 27 | 62.5% | 0.18 / 1.13 | +24 |
| 90 | 5.2 | 56.8 | -16.9 | -8.2 | -25.4 | 43% | +169 | 46 | 66.8% | 0.13 / 0.82 | +2 |
| 120 | 4.0 | 54.5 | -19.6 | -11.9 | -27.8 | 43% | -573 | 66 | 68.5% | 0.10 / 0.62 | -11 |
| 180 | 3.0 | 53.2 | -23.6 | -15.3 | -32.9 | 40% | -1,761 | 97 | 72.4% | 0.08 / 0.47 | -34 |
| 240 | 2.5 | 53.2 | -21.6 | -16.1 | -27.8 | 41% | -1,446 | 128 | 71.0% | 0.06 / 0.39 | -28 |
| 390 (one list a day) | 1.0 | 49.0 | -31.0 | -25.6 | -38.1 | 37% | -1,275 | 1289 | 76.2% | 0.03 / 0.16 | -26 |
-> 42 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); business stories; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 33.0 | +53.9 | +81.9 | +30.6 | 61% | +11,304 | 1 | 8.2% | 0.00 / 0.00 | +343 |
| 5 | 78.0 | 33.0 | +47.6 | +77.7 | +22.5 | 57% | +9,993 | 5 | 10.8% | 1.98 / 12.14 | +291 |
| 10 | 39.5 | 33.0 | +47.4 | +76.2 | +23.4 | 58% | +9,931 | 8 | 10.9% | 1.00 / 6.15 | +295 |
| 15 | 26.5 | 33.2 | +45.9 | +73.1 | +23.5 | 58% | +9,592 | 12 | 12.3% | 0.67 / 4.12 | +284 |
| 20 | 20.2 | 33.2 | +46.3 | +73.9 | +23.7 | 58% | +9,706 | 16 | 12.2% | 0.51 / 3.15 | +289 |
| 30 | 13.8 | 33.5 | +44.5 | +70.7 | +23.2 | 57% | +9,354 | 24 | 12.5% | 0.35 / 2.14 | +277 |
| 45 | 9.5 | 33.8 | +43.1 | +69.5 | +22.0 | 56% | +9,122 | 36 | 12.6% | 0.24 / 1.48 | +269 |
| 60 | 7.2 | 34.0 | +40.1 | +66.2 | +19.5 | 54% | +8,737 | 52 | 12.2% | 0.18 / 1.13 | +256 |
| 90 | 5.2 | 34.2 | +37.9 | +68.0 | +14.5 | 54% | +8,424 | 80 | 13.1% | 0.13 / 0.82 | +245 |
| 120 | 4.0 | 34.8 | +34.5 | +58.7 | +15.6 | 53% | +7,987 | 117 | 17.5% | 0.10 / 0.62 | +229 |
| 180 | 3.0 | 35.0 | +32.4 | +54.3 | +14.9 | 54% | +7,460 | 1055 | 17.8% | 0.08 / 0.47 | +213 |
| 240 | 2.5 | 35.5 | +32.3 | +49.8 | +18.8 | 53% | +7,681 | 1055 | 17.4% | 0.06 / 0.39 | +216 |
| 390 (one list a day) | 1.0 | 39.0 | +31.5 | +65.0 | +5.6 | 51% | +10,595 | 1289 | 19.4% | 0.03 / 0.16 | +272 |
-> 34 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); every kind of story; one trade per share per day; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 37.0 | +55.9 | +65.5 | +47.8 | 59% | +12,738 | 1 | 6.3% | 0.00 / 0.00 | +344 |
| 5 | 78.0 | 37.2 | +48.1 | +62.5 | +35.7 | 55% | +10,752 | 6 | 8.9% | 1.98 / 12.14 | +277 |
| 10 | 39.5 | 37.8 | +47.2 | +59.3 | +36.5 | 56% | +10,620 | 10 | 9.0% | 1.00 / 6.15 | +275 |
| 15 | 26.5 | 38.0 | +44.6 | +54.9 | +35.6 | 55% | +9,966 | 16 | 9.2% | 0.67 / 4.12 | +258 |
| 20 | 20.2 | 38.0 | +45.6 | +55.9 | +36.6 | 56% | +10,201 | 18 | 10.0% | 0.51 / 3.15 | +265 |
| 30 | 13.8 | 38.0 | +43.4 | +53.1 | +35.2 | 55% | +9,564 | 542 | 9.7% | 0.35 / 2.14 | +250 |
| 45 | 9.5 | 38.0 | +42.1 | +52.0 | +33.9 | 55% | +9,172 | 1055 | 10.2% | 0.24 / 1.48 | +240 |
| 60 | 7.2 | 38.2 | +40.2 | +50.8 | +31.5 | 55% | +8,890 | 1055 | 11.7% | 0.18 / 1.13 | +231 |
| 90 | 5.2 | 38.5 | +38.1 | +51.9 | +26.9 | 55% | +8,548 | 1055 | 12.4% | 0.13 / 0.82 | +221 |
| 120 | 4.0 | 39.5 | +43.1 | +61.5 | +27.7 | 55% | +9,289 | 1060 | 10.7% | 0.10 / 0.62 | +235 |
| 180 | 3.0 | 39.8 | +42.2 | +60.8 | +26.1 | 55% | +8,910 | 1060 | 10.3% | 0.08 / 0.47 | +224 |
| 240 | 2.5 | 39.5 | +37.2 | +47.8 | +28.4 | 53% | +8,289 | 1060 | 13.0% | 0.06 / 0.39 | +209 |
| 390 (one list a day) | 1.0 | 46.0 | +32.7 | +60.1 | +7.6 | 50% | +10,643 | 1289 | 16.1% | 0.03 / 0.16 | +231 |
-> 38 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there); business stories; every list with a new story is its own trade; headlines that report a price move left out

| minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (known at once) | n/a | 51.0 | +50.6 | +73.7 | +35.6 | 55% | +17,881 | 1 | 4.9% | 0.00 / 0.00 | +351 |
| 5 | 78.0 | 51.0 | +47.4 | +73.2 | +30.8 | 54% | +16,650 | 4 | 5.9% | 1.98 / 12.14 | +314 |
| 10 | 39.5 | 51.0 | +47.8 | +73.1 | +31.5 | 55% | +16,616 | 7 | 5.9% | 1.00 / 6.15 | +320 |
| 15 | 26.5 | 51.0 | +47.4 | +71.3 | +32.0 | 57% | +16,297 | 10 | 5.5% | 0.67 / 4.12 | +315 |
| 20 | 20.2 | 51.0 | +47.2 | +71.7 | +31.5 | 56% | +16,250 | 12 | 5.5% | 0.51 / 3.15 | +315 |
| 30 | 13.8 | 50.8 | +45.4 | +70.8 | +29.2 | 57% | +15,429 | 18 | 6.2% | 0.35 / 2.14 | +302 |
| 45 | 9.5 | 50.2 | +46.3 | +74.4 | +28.8 | 57% | +15,274 | 27 | 6.0% | 0.24 / 1.48 | +302 |
| 60 | 7.2 | 49.8 | +42.8 | +70.3 | +25.4 | 56% | +14,132 | 37 | 6.8% | 0.18 / 1.13 | +283 |
| 90 | 5.2 | 48.5 | +40.4 | +68.5 | +21.9 | 57% | +13,060 | 53 | 7.6% | 0.13 / 0.82 | +268 |
| 120 | 4.0 | 46.2 | +37.1 | +61.0 | +20.4 | 57% | +11,493 | 83 | 10.2% | 0.10 / 0.62 | +248 |
| 180 | 3.0 | 45.5 | +33.2 | +52.6 | +19.0 | 54% | +10,325 | 115 | 12.3% | 0.08 / 0.47 | +226 |
| 240 | 2.5 | 44.5 | +31.4 | +51.6 | +16.7 | 54% | +9,500 | 150 | 13.6% | 0.06 / 0.39 | +213 |
| 390 (one list a day) | 1.0 | 39.0 | +31.5 | +65.0 | +5.6 | 51% | +10,595 | 1289 | 19.4% | 0.03 / 0.16 | +272 |
-> 34 share-days carry a trade. Enough share-days for a verdict by the rule of TRACK 3.171.

3b. UP ONLY AND DOWN ONLY. A trader who acts only on stories Claude read as up (long US$70,000), and one who acts only on stories read as down (short US$35,000). Business stories, one trade per share per day, Claude's direction.
'against the pool' = the same trade less what the other pool shares did over the same minutes: it takes out a day on which everything rose or fell. 'by chance' = how often a toss of that difference's sign does as well. Sureness = Claude's own number for its direction (0 to 1).

A list every 20 minutes

| Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |
|---|---|---|---|---|---|---|---|---|---|---|
| any | 31.0 | +57.3 | +36.9 | 55% | 7.0% | 28.2 | -78.0 | -5.3 | 33% | 50.7% |
| 0.5 or more | 21.0 | +68.8 | +35.4 | 62% | 14.1% | 23.2 | -42.1 | -12.0 | 40% | 56.4% |
| 0.6 or more | 14.0 | +69.2 | +16.7 | 57% | 29.3% | 16.0 | -21.0 | -38.1 | 52% | 75.0% |
| 0.7 or more | 5.0 | +41.4 | +22.3 | 60% | 38.8% | 6.0 | +12.7 | -89.8 | 50% | 75.9% |

A list every 60 minutes

| Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |
|---|---|---|---|---|---|---|---|---|---|---|
| any | 31.0 | +53.9 | +35.7 | 55% | 7.6% | 29.0 | -78.1 | -4.3 | 31% | 50.0% |
| 0.5 or more | 21.0 | +64.1 | +34.5 | 62% | 14.4% | 23.8 | -41.7 | -9.3 | 38% | 53.0% |
| 0.6 or more | 14.0 | +67.4 | +17.8 | 57% | 28.8% | 16.0 | -20.2 | -32.8 | 50% | 71.0% |
| 0.7 or more | 5.0 | +33.3 | +21.2 | 60% | 41.9% | 6.0 | +8.4 | -96.8 | 50% | 75.9% |

A list every 390 minutes (one list a day)

| Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |
|---|---|---|---|---|---|---|---|---|---|---|
| any | 34.0 | +72.9 | +38.5 | 53% | 8.9% | 33.0 | -99.4 | -18.9 | 30% | 67.0% |
| 0.5 or more | 21.0 | +50.8 | +18.7 | 52% | 30.0% | 27.0 | -74.4 | -28.5 | 33% | 72.5% |
| 0.6 or more | 13.0 | +13.5 | -36.6 | 46% | 76.4% | 18.0 | -61.4 | -47.2 | 44% | 79.3% |
| 0.7 or more | 5.0 | +52.9 | +21.9 | 60% | 38.8% | 5.0 | -47.1 | -172.5 | 40% | 90.0% |
-> Read it with the same limit: a row with fewer than 30 trades is a first look. A side 'gains' only if it is above 0 AGAINST THE POOL and does so by chance in under 5% of the tosses.

4. WHICH X IS RIGHT. No X is given. Every X from 5 to 390 minutes in steps of 5 is tried (78 values), each with 4 starting minutes. Direction: Claude, blind; business stories; one trade per share per day.
Score of an X = US$ per share-day from its trades, less what its lists cost for that share-day (tokens and searches, searches at the paid price).
Best X on all 52 share-days: X = 390 minutes, US$-24 a share-day. The five best: 390 (US$-24), 310 (US$-31), 275 (US$-34), 260 (US$-37), 265 (US$-40). The worst: X = 215 (US$-78).
Chosen on the earlier half of the days: X = 390. On the later half that X gives US$-68 a share-day; the best X of the later half is 40 with US$-33.
How sure: the share-days are drawn again 1,000 times and the best X is taken each time. The best X fell in: 5 to 30 minutes: 21%; 35 to 60 minutes: 4%; 65 to 120 minutes: 1%; 125 to 240 minutes: 1%; 245 to 390 minutes: 72%.
X changes the result on 16 of the 52 share-days. On the other 36 every X gives the same trade (the story came out while the market was closed, or the listener held it first), so they say nothing about X. The draws above count all 52 and look surer than they are (found on 29 Dec, TRACK 3.172).
-> X CANNOT BE NAMED YET: 52 share-days carry a trade (limit 30) and X matters on 16 of them (limit 20, set on 29 Dec). The numbers above are a first look.

WHAT THIS CANNOT SHOW. (1) A headline found days later can be worded with the outcome, and Google ranks what turned out to matter: read every number as the most that could be there. (2) It takes for granted that a list returns what was published up to the minute it is asked; that is not measured yet (the freshness test). (3) Gemini's times were checked on four stories only. The forward record decides.
