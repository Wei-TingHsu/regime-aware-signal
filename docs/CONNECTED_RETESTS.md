# Connected retests: every test so far, re-run with the others as conditions

Saved copy of the Claude Doc of 5 Dec 2026 (https://claude.ai/artifact/SmHskaH4zX5FPZCas6aMpZ), kept in the repository at the founder's request of 19 Dec 2026 so that later tests can be checked against it and joined to it. Every table is complete; some of the running text is shortened. Section 10 is the log of what was decided and added afterwards.

## 1. The short answer

The founder, 5 Dec 2026: most tests measured one relation on its own; each test has to be run again with the other tested results as conditions. His example: after a sell-off of 5%, check whether bounce-back news arrived on the next sessions, and what the stock did when none arrived.

- **The count.** 115 lines of tests and measurements, about 160 runs. 59 tested one thing alone. 23 joined two results. 8 were searches over many conditions, but every condition was known at the time of the event. On single stocks, no test used the news that arrived after the event (section 4).
- **The example comes first.** The sell-off rules were never tested against the news of the following sessions. Retest J1 does that with files already on disk, at no cost. It can end in three ways: the rule is right and news is its risk; the rule itself is weak; or news nearly always arrives and the hold must be shorter (section 2).
- **One table makes every joined test possible.** One row per stock per day, every tested result as a column, each column marked with the time it became known (section 3).
- **21 joined retests, J1 to J21.** 19 need no money. Two need a reading whose cost is quoted first (section 5). One optional reading of US$35 to 53 would deepen J1 and J2 (section 6).
- **The rules of proof get stricter.** Each join is one grid with one verdict, and a pass goes to a forward record (section 7).

## 2. The example: the sell-off rule and the news that comes after the fall

The sell-off rules were tested on what was known at the close of the fall day, and on nothing that arrived afterwards.

### What the tests used and what they left out

| information | used? | where it is recorded |
|---|---|---|
| The fall and the market at the close of the fall day (12 conditions: size, gap, volume, run-up, VIX and others) | yes | TRACK 3.92 |
| Who fell and who set it off, on the fall day and the day before (own filing, peers down, sector fund) | yes | TRACK 3.97, table T2 |
| The company's condition, stress and other markets, the calendar, short selling, insiders' trades | yes | TRACK 3.97 and 3.98, tables T3 to T8 |
| The engine's reading of the company's latest results and of an event before the fall (AI-chain stocks) | yes | TRACK 3.97, table T6 |
| **Any news that arrived on the sessions after the fall, while the trade was open** | **no, in no test** | nowhere |

The registration of stage C (TRACK 3.94, 21 Nov) said: "Two sessions is a short window: most of what decides it is news that arrives after the sell-off day." The search of 4.8 million patterns that followed (TRACK 3.101) contained none of that news.

### The rule and its record at the time of writing

Rule SS-2a: an AI-chain stock closes 5% or more down, it opened with a gap under -2.94%, and few of its peers fell with it. The rule sells at the next open and exits at the close two sessions after the fall. History: +157 basis points per day with a trade, against the S&P 500, on 91 days in 2018 to 2026 (TRACK 3.106); flattered, because the rule was chosen on those years.

| stock | the fall | the trade was open | the stock in that time | the S&P 500 in that time | result |
|---|---|---|---|---|---|
| SanDisk | -11.1% on 24 Nov | 25 Nov open to 27 Nov close | +19.7% | +3.6% | -1,976 bp, US$-6,912 |
| Oracle | -5.1% on 25 Nov | 27 Nov open to 30 Nov close | +3.4% | +1.0% | -350 bp, US$-1,501 |

Source: `data_provenance/live/selloff_rules_forward.csv`. The whole market turned up on 25 Nov at about 11:17 New York time after the PCE release (TRACK 3.129 and 3.130; cause not found).

### The retest (code J1)

For every past trade of SS-2a, SS-2b and SS-2c (185, 372 and 380 trades; TRACK 3.119):

**Step 1.** Mark what arrived between the entry (the next open) and the exit.

| class | what counts | source, already on disk |
|---|---|---|
| A. Own good news | an item of the company itself that the engine read as positive (own-stock score +0.3 or more), or results above its earlier guidance | `processed/ai_earnings_scores.csv` and `ai_events_scores.csv` for the 13 scored AI-chain companies; for the other 91 companies only the fact and the type of a filing (SEC list, 38,145 filings) |
| B. Own bad news | the same, negative | the same |
| C. Good news in the group | a peer of the same sector reports results read as positive, or the sector fund rises 2% or more on a day in the window | the same score files; prices |
| D. Market-wide news | a Fed statement, a CPI, PCE or payrolls release, or the S&P 500 up 1.5% or more on a day in the window | the Fed and release calendars with their scores (from 2010); prices |
| E. Nothing on file | none of A to D | |

The three limits (+0.3, 2%, 1.5%) are grid variables, each run at three values.

**Step 2.** For each class: the number of separate days, the average result after cost, the share of trades with a gain; and the share of the rule's total losses that sits in classes A, C and D.

**Step 3.** The answer is the line of class E: with no bounce-back news, what did the stock do.

### What each outcome would mean

| outcome | meaning | what follows |
|---|---|---|
| Class E gains, and A, C, D lose | the rule is right about the stock; the losses are news risk | build the tradable forms F1 to F4 below |
| Class E does not gain either | the rule itself is weak (it came out of a search and its history is flattered) | stop showing it as a suggestion; keep only the forward count |
| Almost no trade falls in class E | in these stocks some news nearly always arrives within two sessions | shorten the hold to one session or to the same day, and test that |

### The same idea in forms that can be traded

Classes A to E are known only after the trade is over. They explain a loss; they cannot choose a trade.

| form | what is known, and when | the test |
|---|---|---|
| F1. Skip scheduled news | the dates of the company's results, its peers' results, Fed days and the large releases are known before the entry | redo the rule without the trades whose window holds one |
| F2. Read the news before the open | items that arrived between the close of the fall day and the next open | split the trades by what arrived overnight |
| F3. News exit | a positive item on the stock or its group arrives while the trade is open | close the trade 1, 5, 15 or 60 minutes after the item (1-minute prices for the 20 pool stocks from May 2018); first version: at that day's close |
| F4. Smaller size on group days | the search found the effect strongest when the stock fell alone (TRACK 3.101) | the result by the number of peers that fell |

### Two traps

1. Headlines often appear because the price moved (test SR-2, TRACK 3.76). Only sources with their own clock are used, and an item counts only when its time stamp is before the move it is meant to explain.
2. More classes give more chances of a lucky cell. The whole table is judged as one grid.

### Published research (pages read 5 Dec 2026; for the first two the abstract and the first part of the paper, for the others the abstract)

- Savor, 2012, Journal of Financial Economics, https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:635-659 . One-day moves of 10% or more: with an analyst report the price went on in the same direction, without one it turned back. After a fall, the 20-day return above normal was 0.7% with a report and 7.2% without one.
- Jiang, Li and Wang, 2021, Journal of Financial Economics, https://econpapers.repec.org/RePEc:eee:jfinec:v:141:y:2021:i:2:p:573-599 . Each day's move split into the part inside the 15 minutes around a time-stamped news item and the rest: the news part continues for days, the rest turns back.
- Chan, 2003, Journal of Financial Economics, https://econpapers.repec.org/RePEc:eee:jfinec:v:70:y:2003:i:2:p:223-260 . Prices keep sliding after bad news; extreme moves without news turn back.
- Frank and Sanati, 2018, Journal of Financial Economics, https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:1:p:136-153 . With a news story, falls continue and rises turn back.

## 3. One table that every retest reads: the state ledger

One row per stock per day, in which every result tested so far is a column, so that any test can be run again "given" any other result.

### Part A: the daily ledger (one row per stock per session)

121 securities from 2005; the 20 pool stocks also by the minute from May 2018.

| block of columns | what it holds | which test it comes from | when it is known |
|---|---|---|---|
| Market condition | the main page's four conditions; the six-state version | regime engine, R1 to R6 | the label is confirmed a middle of 6 sessions late (R2), so the ledger holds the label as it stood on that day |
| Fast state | calm type or abnormal; the day type | F1 to F4, Y1 to Y4 | at the close |
| Stress | VIX level and jump; St. Louis Fed stress index; policy uncertainty index; S&P 500 against its 200-day average; high-yield bonds against Treasuries, one day | sell-off tables T1 and T4; LI-1 | at the close; FRED series one day late |
| Fed and releases | Fed day; statement score; rate surprise; release day; the document's score; first 5 minutes against the score | T9b, D4, R3, the intraday tests E1 and E2 | at the release minute |
| State of the index | S&P 500 down 4% in 10 sessions; a day of 4% or more; oil shock; the oil chain alarm; auction day and its bid-to-cover signal | D1, N1, A3, MW-1, MW-2 | at the close or the minute |
| The stock's trend | in a rise, in a fall or sideways; sessions since the last turn; size of the run in usual daily moves; distance from the high | trend finder (TRACK 3.117) | only from the day the turn could first be seen |
| The stock's fall or rise | days of 5% or more; the 12 conditions of the fall; a match of SS-2a, SS-2b, SS-2c; how many peers fell | sell-off study | at the close |
| Positioning | share of volume sold short (FINRA); insiders' trades; CDS level and jump for the AI spenders | tables T7 and T8; CDS-1 to CDS-4 | the next day |
| The models | the stock's rank in the three forward-ledger models | Models 1 to 3 | each night |

### Part B: the news items (one row per item, with its minute)

| column | content | comes from |
|---|---|---|
| class | results; announcement by type; debt deal; late-filing flag; short report; investor's call; research release; press report; market-wide headline | AI-chain test, ET-1, DN, the listener's flag, SR-1, SR-2, EX-1, press relay, MW |
| reading | own-stock score; material; uncertainty; results against earlier guidance; severity of a short report; exposure score of a research release | the readers already used |
| clock | the first source's time, our first sight, the delay | W1, lag watch, seen-delay |
| who else | other companies the item names, with direction | AI-chain test; EX-1 shares |

### Part C: what happened next

The return from each point a user can trade: the next open; 1, 5, 15 and 60 minutes after an item; the close 1, 2, 3, 5 and 10 sessions later. Each one alone, against the S&P 500, and against the sector fund. Also: did the trend turn within 1, 3 or 5 sessions.

### Three rules of the ledger

1. Every column carries the time it became known. A retest may choose trades only with columns known before its entry. Columns known later are marked "after": they may explain a result, never select a trade.
2. Raw files are never altered. One command rebuilds the ledger from the files on disk. Licensed prices are not uploaded.
3. A joined retest is always the same three steps: pick the rows by conditions from two or more blocks; compare what happened next; judge the whole grid.

### What the ledger needs, and what is missing

| needed | state on 5 Dec 2026 |
|---|---|
| Filings with their minute for 104 companies | on disk (38,145 filings) |
| Scored news for the 13 AI-chain companies | on disk (754 results, 1,854 other events) |
| Scored news for the other 91 companies | the texts are on disk, unread; reading costs US$35 to 53 for the press releases only, US$84 to 127 for all (TRACK 3.92) |
| Trend states | built for the 20 pool stocks; the same rule runs on all 121 for free |
| Press reports with their minute, for past years | not held; collected privately only since December 2026 |
| Analysts' changes | not free |
| The listener's log after 20 Nov | on the laptop; pushed daily from 19 Dec 2026 |

## 4. The inventory: every test so far, and how it was tested

115 lines, covering about 160 tests and measurements (some lines hold several runs of one idea). The fifth column says how each was tested. **alone** = one event or one signal, compared with the average of other days. **joined** = two tested results used together. **search** = many conditions at once, all of them known at the time of the event. **measure** = a measurement with no pass or fail. The last column gives the joined retests of section 5 that the line belongs to.

Sources of every result: `docs/TRACK.md` sections 3.1 to 3.156, `docs/PROJECT_MASTER.md` section 4, `docs/TEST_BOOK.md` Part B.

### Family 1. The first problems and the three models (August to September)

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 1 | P1 | gold stops moving with shares when liquidity is short | null; the sign flips between eras | alone | J16 |
| 2 | Lead-lag | one chip stock moves before another along the chain | null | alone | J13, J14 |
| 3 | Rotation (4 runs) | a fixed order of moves along the chain, in episodes, across markets, across sectors | null | alone | J13 |
| 4 | Drift existence | prices keep drifting after events | null | alone | J17 |
| 5 | Drift after results | a stock keeps moving after its results | not met | alone | J4, J14 |
| 6 | Spill-over | one company's results move linked companies | +2.3% with hindsight, +0.01% when tradable | alone | J13 |
| 7 | Macro-event drift | drift around scheduled macro events | null | alone | J8 |
| 8 | GDELT themes | news themes line up with the regimes | no | alone | none |
| 9 | Model 1 | the analog model, long and short | Sharpe 0.51; fails the split in time | model | J19 |
| 10 | Model 4 | long the top five | fail | model | J19 |
| 11 | Kernel family | three ways of weighting the past | null | model | none |

### Family 2. The document engine and its calls

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 12 | Step 3, 45 cells | document source by market by horizon | 7 pass, 1 holds, inside chance | joined | J17 |
| 13 | FOMC to gold, later sessions | gold drifts after a Fed decision | fails the split | alone | J7, J16 |
| 14 | FOMC to gold by regime | the same inside each market condition | forward only | joined | J7 |
| 15 | Agreement | calls are better when reader and history agree | failed backwards (+0.19% against +0.41%) | alone | J17 |
| 16 | Calls beat drift | the report's calls at 3 and 2 sessions | no (59.4% against 59.1%; 54.9% against 57.5%) | alone | J17 |
| 17 | Tiers | higher tiers are right more often | no | alone | J17 |
| 18 | Minutes, contrarian | calls from Fed minutes read backwards | forward only | alone | J7 |
| 19 | Calls by era, tier, source, market | any group of calls beats its chance level | none | alone | J17 |
| 20 | Lever E4 | drop documents that were not the driver | fail | alone | J17 |
| 21 | Lever E1 | call only when past cases moved a lot | fail | alone | J17 |
| 22 | Lever E3 | call only when past cases agree | fail; the disagreeing cases paid more | alone | J17 |
| 23 | Lever E2 | count only specific documents | fail | alone | J17 |
| 24 | D7 | a learner picks the better calls | null | search | J17 |
| 25 | Political backlog | more documents improve the calls | +0.7 points, no change | measure | none |
| 26 | T1 (2 runs) | volatility targeting; regime tilt | 1 of 5 markets; 0 of 5 | alone | J18 |
| 27 | Target range | how far a price goes, by regime | 0 of 24 | joined | none |
| 28 | Instruments, oil column | the results hold on desk instruments | consistent | measure | none |

### Family 3. Fed days and gold

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 29 | T9b level 1 | gold against the rate surprise on statement days | -0.11% per basis point | alone | J7, J16 |
| 30 | T9b level 3 | the same with the published 30-minute surprise | no | alone | J7 |
| 31 | T14-A | the first 30 minutes extend to the close | null | alone | J7 |
| 32 | T9b by era | the reaction differs between eras | 2.7 times larger in the pandemic era | joined | J7 |
| 33 | D4 | the surprise in the high-volatility state | passes | joined | J7 |
| 34 | R3 | the Fed-day reaction by market condition | differs (two conditions react about 2.5 times more) | joined | J7 |
| 35 | T-K (4 runs) | chairs differ in reaction; in style | no in volatility units; style nearly | alone | J7 |
| 36 | E1(a) | where in the day gold's Fed-day move sits | 21% in the first 5 minutes, 56% later | measure | J7 |
| 37 | E1(b) | follow the 10-year note's first minutes | nothing | alone | J7 |
| 38 | E1(c), rule FA-1 | statement score into the Nasdaq future for 60 minutes | +30 bp, 74% of 101 days | alone | J6, J7 |
| 39 | E1(d), rule FA-2 | gold's move to 15:15 continues overnight | near miss | alone | J7 |

### Family 4. Data releases and the history tables

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 40 | 08:30 live reader | the first reaction continues | forward only | alone | J8 |
| 41 | E2 | the first move continues or reverses; the score gives the direction | no family passes | alone | J8 |
| 42 | E2 and E2-all | first 5 minutes against the document, then the price comes to the document | +14.6 bp (91 days); repeat +3.7 bp (144 days) | joined | J8 |
| 43 | H0 to H5 (5 tables, 72 cells) | what follows Fed days, yield shocks, dollar shocks, regime changes | no pass | alone | J9, J16 |
| 44 | H2, H6, H7 | jobs and CPI days; entries into a drawdown; volatility spikes | never run | not run | J8, J9 |

### Family 5. Oil, liquidity, factors and the unexplained part

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 45 | A3a | gold after 116 oil shocks | flat to up | alone | J16 |
| 46 | A3b | the nearest past cases give the path | fail on six markets | alone | none |
| 47 | Oil chain | oil, then the dollar, then rates, then gold | gold lower in 4 or 5 of 5 cases | joined | J16 |
| 48 | Inverse oil rule | held-out years | 47% | alone | none |
| 49 | D5, D5b, D5c | gold after oil shocks; the chain link by link | null once the timing is tradable | joined | J16 |
| 50 | T-L | liquidity to gold, week by week | unstable; a break in 2008 | alone | J16 |
| 51 | T-L5, D1, D1b | gold after a sell-off in shares | null | joined | J9, J16 |
| 52 | D2, D2b, D2c | trading gold on liquidity; by regime; daily | null | joined | J16 |
| 53 | D3 | this month's gold-to-shares link predicts next month's | passes | alone | J18 |
| 54 | D6 | extreme futures positioning | null | alone | J20 |
| 55 | D8 | 299 combinations of factors | null | search | none |
| 56 | T-A, T-B | the named factors explain gold's moves | 17.7%; dollar and oil stable | measure | J16 |
| 57 | T-E to T-J (5 runs) | window and leg rules that explain a move | causal window 53% against 31%; your two-step legs 79% | measure | J3 |
| 58 | T-H | the unexplained part continues or reverses | null on five markets | alone | J9 |

### Family 6. Regimes and day states

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 59 | R1, R2, R5, R6 | what the four conditions are; how late the label is; how many | four; 6 sessions late; no stable ranking of markets | measure | J6 |
| 60 | Y1 to Y4 | named day types predict the next sessions | no | alone | J16 |
| 61 | F1 | fast states predict the next sessions | calm type +31 bp over 5 sessions, small | alone | J6, J18 |
| 62 | F2 | calm days become rarer before a regime change | yes, 18 points fewer | alone | J18 |
| 63 | F3 | the Fed-day reaction by fast state | no | joined | J7 |
| 64 | Sub-period audit | every earlier test era by era | nothing passes by era | joined | all |
| 65 | Horizon audit (9 reruns) | every earlier test day by day | calls +16 bp on days 1 to 3; S&P 500 +128 bp after a 4% fall in 10 sessions, not passing | alone | J9, J17 |

### Family 7. Large index moves and the news (N1)

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 66 | N1 cause read | the cause of a 4% day can be read from GDELT | no cause found on about half the days | measure | J2, J9 |
| 67 | N1 reversal | prices reverse after a 4% day | after falls no; the S&P 500 falls the session after a 4% rise (42 cases) | alone | J9 |
| 68 | N1 learner | cause, size, trend and VIX together | loses to the plain rule | search | J9 |
| 69 | N1 v3a | official documents after the move change how often it reverses | no | joined | J9 |
| 70 | N1 v3c, v3d | they change how large the reversal is; on which day | on the document's own day only | joined | J9 |

### Family 8. Company news of the AI chain

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 71 | F1 | results into the Nasdaq future | +16.7 bp overnight, not passing | alone | J6, J14 |
| 72 | F2 | results into the company's own stock | +41.4 bp, just short of the limit | alone | J3, J4, J6 |
| 73 | F3 | results into the companies the reader named | null | alone | J13 |
| 74 | F4 | other events into the own stock | null | alone | J2, J3 |
| 75 | F5, F6, F7 | events into named companies; into the future; foreign filers | null | alone | J13 |
| 76 | W1 | the wire clock against the SEC stamp | the wire is first on 85%, by 4 minutes | measure | J15 |
| 77 | D1 design | larger scores earn more | yes | joined | J3 |
| 78 | S, rule FA-4 | trade only scores of 0.7 or more | +141.5 bp on 140 trades | joined | J3, J4, J6, J12, J14, J15 |
| 79 | N, D0 | several signals on one stock; opposite signals | little; 54 afternoons earn nothing | joined | J11, J12 |
| 80 | C | the real cost on a broker | 21 bp in the middle | measure | J15 |
| 81 | ET-1 | announcements by type | none passes; "trouble" news is a near miss | alone | J2, J3, J11 |
| 82 | ET-2 | the same on 100 large companies | counted, not read | not run | J1, J2 |
| 83 | EX-1 | what each company sells and buys, linked to research releases | 338 profiles and 267 releases read; no test yet | not run | J13 |

### Family 9. Third parties

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 84 | SR-2 | well-known investors' calls, close to close | day 0 +60 bp, next day +50 bp | alone | J3, J11 |
| 85 | SR-2b, SR-2c | the part a user could trade | nothing after the next open | alone | J3 |
| 86 | SR-2 clusters | two investors, same direction, two weeks | 34 cases, not supported | joined | J11 |
| 87 | SR-1 | short reports | day 0 fell 435 bp; a bounce after a gap; out during the session, then a further 232 bp the next day | alone | J1, J3, J11, J20 |
| 88 | SR-1 clusters | two publishers; a report after an investor's call | 0 cases | joined | J11 |
| 89 | TF-1 | TrendForce releases by a hand-written list | withdrawn for EX-1 | not run | J13 |

### Family 10. Sell-offs of single stocks

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 90 | Stage B | groups of sell-offs by 12 conditions | no definition passes | search | J1, J2 |
| 91 | Stage C | your two-session rebound and further slide | no skill in 16 tests | search | J1 |
| 92 | Stage C2 | price higher after 1 to 10 sessions | none of 78 | search | J1 |
| 93 | Stage D | machine search, 4.8 million pattern and outcome pairs | one group passes (153 confirmed against 18 by luck) | search | J1, J2, J3 |
| 94 | SS-1 | the plain rule described | weak, 46% against 48% | measure | J1 |
| 95 | SO-T, SO-T2 | the strong patterns from the next open, with cost | 1, then 3 of 24 pass: SS-2a, SS-2b, SS-2c | search | J1, J3, J6, J12, J19 |
| 96 | FD-1, risk, spreads | the fund way; margin risk; real spreads | fund way not shown; one margin-call trade; 3.6 bp for a stock | measure | none |

### Family 11. Leading markets, CDS and debt

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 97 | LI-1 | which market moves before chip shares | 2 of 14 pass with the opposite sign: a small rebound the next day | alone | J9 |
| 98 | LI-1b | daily stand-ins for core PCE | 0 of 4 | alone | none |
| 99 | CDS-1 | CDS moves before chip shares | 0 of 2 | alone | J21 |
| 100 | CDS-2 | the same inside the day | 0 of 32 | alone | J21 |
| 101 | CDS-3 | every situation, 160 cells | not more than luck | joined | J21 |
| 102 | CDS-4 | Oracle's share after a jump in its CDS | -1.20 points, not passing | alone | J21 |
| 103 | DN-1 | debt deals of the five AI spenders | passes on their own shares | alone | J21 |
| 104 | DN-2 | the same without the deals near results | does not pass | joined | J21 |
| 105 | DN-3 | ten other companies | does not repeat | alone | J21 |

### Family 12. Trends, turns and the pool

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 106 | Trend finder | a rule that sees trends as your eye does | fixed by your marks | measure | J3 |
| 107 | TN-1 | dated news sits at turns | own results 2.5 times more often; any news 42% against 34% | alone | J4, J5 |
| 108 | TN-2 | results inside a running trend | designed, not run | not run | J4 |
| 109 | Pool log | NVIDIA's additions and subtractions | 5 additions, 6 subtractions | measure | J10 |

### Family 13. Market-wide headlines, speed and the press

| # | test | what it asked | result | how tested | join with |
|---|---|---|---|---|---|
| 110 | MW-1 | Treasury auctions move prices | 11 of 16 pass | alone | J8 |
| 111 | MW-2 | the direction after an auction | bid-to-cover works at minute 1 only; no share cell | joined | J15 |
| 112 | SP-1 | what waiting costs | minute 1 +91 bp, minute 5 +34, minute 30 -4 | measure | J15 |
| 113 | Lag watch, seen-delay, heartbeat | how late each route is | SEC list 36 seconds; passes of 6 to 25 minutes | measure | J15 |
| 114 | PR-1 | the minute prices broke on a press story | the first definition failed | measure | J15 |
| 115 | Turn of 25 Nov | three markets turned together | not at one minute; no cause found | measure | J9 |

### The count

| how tested | lines |
|---|---|
| alone | 59 |
| joined | 23 |
| search | 8 |
| measure | 17 |
| model | 3 |
| not run | 5 |

Two things stand out. First, more than half of the lines tested one thing on its own. Second, even the searches used only conditions known at the time of the event. Only one family (N1, on index moves) ever looked at what arrived after the move, and no test on single stocks did.

## 5. The joined retests: which results to put together, and the exact question

The line numbers refer to section 4.

### The recipe every joined retest follows

1. Rows come from the state ledger (section 3).
2. Trades are chosen only with conditions known before the entry. Conditions known later may explain, never select.
3. What happened next is measured at several lengths, the shortest first.
4. Every limit is a grid variable.
5. One verdict for the whole grid. A cell counts only with 30 separate days.
6. Where the history is long enough: found on the earlier years, confirmed on the later ones.
7. A pass goes to a forward record. Nothing goes to the page from history alone.

| code | joins lines | the question, in plain words | data and cost | what a pass would give |
|---|---|---|---|---|
| **J1** News after the fall | 87, 90 to 95 with the news items (71 to 75, 81) and the Fed and release calendar | After a sell-off that meets a rule, what did the stock do when no bounce-back news arrived, and what when it did? | on disk; free. For 91 of the companies only the type of filing is known until ET-2 is read | a news exit, a skip rule for scheduled news, or the end of the rule |
| **J2** Cause of the fall | 66, 74, 81, 84, 87, 90 to 93, 102, 103 | Why did it fall: results, another announcement, a short report, an investor's call, a debt deal, a CDS jump, a research release, a peer's results, a market-wide headline, or nothing on file? Which causes bounce and which go on? The same for rises of 5% | on disk; free | every sell-off card says "this fall has a cause on file" or "has none" |
| **J3** Trend position | 57, 106 with 72, 74, 77, 78, 81, 84, 85, 87, 93, 95 | Does a rule work differently early in a rise, late in a long rise, in a fall, or sideways? | on disk for the 20 pool stocks; the trend rule runs free on all 121 | "priced in" becomes a measured condition |
| **J4** Results inside a trend (TN-2) | 5, 72, 78, 107, 108 | On a results day inside a running trend: does the trend turn or go on, depending on what the results said, how far the trend had run, and the first reaction? | 763 readings on disk; free | the pool's rule for results: add, subtract, or "priced in" |
| **J5** Turns and all news | 107 with every news class | With the content and every class: at a turn, is there news of the opposite direction more often than chance? | on disk; free | how many turns the pool can explain |
| **J6** Market condition for company rules | 59, 61 with 38, 71, 72, 78, 87, 95, 102, 103 | Does the state of the market change the strength of the results rule, the sell-off rules and the short-report lead? | on disk; free | "this rule is on or off in today's condition" |
| **J7** Fed day joined | 13, 14, 18, 29 to 39, 63 | One table for Fed days: statement score, rate surprise, market condition, volatility, the run-up into the meeting, a recent chip sell-off | on disk; free; 132 days | the size of FA-1 by state |
| **J8** Data releases joined | 7, 40 to 42, 44, 110 | "First move against the document, then the price comes to the document": in which condition, after which Fed stance, for which release? | on disk; free | a release-time line with its condition |
| **J9** Index falls joined | 43, 44, 51, 58, 65 to 70, 97, 115 | The fall, credit stress, the cause on file, policy news after: tested apart so far | on disk; free | a market-level line "rebound more or less likely" |
| **J10** Linked news pairs | 109 and the news items | An item and the later item that undoes or confirms it. How much of the first move came back? | a small reading cost, quoted first | point 7 of the pool plan |
| **J11** Piles of same-direction news | 79, 81, 84, 86, 87, 88 | A short report, an investor's call, a debt deal, a CDS jump and a bad announcement on one stock within 10 sessions | on disk; free | a "pile-up" alert |
| **J12** Rules that disagree | 9, 78, 79, 95 | Strong results say buy while a sell-off rule says sell; the ledger models hold a stock that SS-2a sells. Which was right? | on disk; free | one rule for the page when two calls collide |
| **J13** Read-across by measured exposure | 2, 3, 6, 73, 75, 83, 89 | Redo the read-across with the measured shares from annual reports | the rest of the EX-1 reading, about US$25 | the supply-chain line of the pool |
| **J14** Order inside a results season | 2, 5, 71, 72, 78 | Is the first reporter of a season worth more than the fifth? | on disk; free | the size of FA-4 by order in the season |
| **J15** Speed joined to every rule | 76, 80, 111 to 114 with 38, 78 | The gain by entry minute under the delay our routes really have | on disk; free | "what a user could really get", per company |
| **J16** Gold table | 1, 13, 29, 43, 45, 47, 49 to 52, 56, 60 | Gold on Fed, release, oil-shock and share-sell-off days, by condition, liquidity state, the direction of yields that day | on disk; free | when gold protects and when it does not |
| **J17** Document calls and "already priced" | 4, 12, 15 to 24, 65 | Join each call with the run-up before the document and the first reaction | on disk; free | a "priced in" flag on the daily report |
| **J18** Risk forecasts joined | 26, 53, 61, 62 | The gold-to-shares link, the warning before a regime change, and VIX: one hedge signal | on disk; free | the risk product |
| **J19** Ledger models with event rules | 9, 10, 95 | Does the model's rank the night before tell which sell-offs bounce? | on disk; free | no more opposite calls |
| **J20** Short selling and insiders joined | 54, 87, tables T7 and T8 | The share sold short before a short report or before results; insiders' buying before a sell-off | on disk; free | a leak or squeeze warning |
| **J21** Debt, CDS and results joined | 99 to 105 | A debt deal, a CDS jump in the same week, and what the results said about spending | on disk; few cases | the "AI debt" line |

### The exact method of the first ones

**J2, the cause of the fall.** Unit: every one-day move of 5% or more, down or up, of the 121 securities (20,776 falls on file). The cause is the first item on file between the previous close and the close of the move day, in this order: own results; own other announcement by type; short report; investor's call; debt deal; research release that touches 1% or more of the company's revenue; a peer's results on which the peer moved 3% or more; market-wide (a Fed day, a large release, the index moving 1.5% or more); none on file. What happened next: from the next open to the close 1, 2, 3 and 5 sessions later, alone, against the S&P 500 and against the sector fund.

**J3, trend position.** On the entry day each stock gets its state from the trend rule, using only turns that could already be seen that day. States: in a rise or in a fall, with a run so far of under 5, 5 to 10, or over 10 usual daily moves; or sideways. First use: the 365 results releases behind rule FA-4 (TRACK 3.68) and the trades of SS-2a, SS-2b, SS-2c.

**J4, results inside a trend.** Unit: every results release of the 13 scored companies inside a running trend (763 readings). Inputs: what the results said; the run before; the first reaction (the first 30 minutes, and the next session). What happened next: the trend turned within 1, 3 or 5 sessions, or it went on.

**J5, turns and all news.** The 947 turns of TN-1: is there an item of the opposite direction on the turn day or the session before or after, against the same share when each stock's turns are slid along its own calendar.

**J6, market condition for company rules.** Each rule's past trades split by one condition at a time; two conditions together only where every cell keeps 30 separate days.

## 6. Order of work, cost, and what is missing

| step | what is done | why it matters to the business | what the founder decides |
|---|---|---|---|
| 1 | Build the state ledger (section 3) | every later retest reads it | nothing |
| 2 | J1, news after the fall, on SS-2a, SS-2b, SS-2c | it tells whether the two losses were news risk or a weak rule | what counts as bounce-back news |
| 3 | J2, the cause of the fall | a customer who sees a 5% fall first wants to know whether it has a cause | nothing |
| 4 | J4 and J3 on the results rule FA-4 | FA-4 is the strongest rule on the page; "priced in" decides when it fails | nothing |
| 5 | J12, rules that disagree, and J19 | the page showed opposite calls on SanDisk on 24 Nov | which rule the page follows when two collide |
| 6 | J6, market condition for each rule | it says when a rule should be switched off | nothing |
| 7 | J15, speed for each rule and company | it shows which late source costs the most money | nothing |
| 8 | J5, J11, J14, J20, J21 | the pool: turns, pile-ups, order in the season, debt | the order |
| 9 | J7, J8, J9 | the Fed rule and the release line, each with its condition | nothing |
| 10 | J16, J17, J18 | the older gold and document tests; the risk product | whether these still matter |
| 11 | Paid: the ET-2 reading, US$35 to 53 | the direction of the news for every company | yes or no, after steps 2 and 3 |
| 12 | Paid: the rest of the EX-1 reading, about US$25, then J13 | the supply-chain read-across | yes or no |
| 13 | Paid, small: the reading of linked pairs for J10 | point 7 of the pool plan | after the cost is quoted |

Costs: TRACK 3.92 (ET-2) and TRACK 3.109 (EX-1). Run times are measured on the first run.

| missing | effect | stand-in |
|---|---|---|
| Analysts' changes | the published test cannot be copied exactly | our own news items, each with its clock |
| Press reports with their minute, for past years | a press-only cause shows as "none on file" | the private press relay from December 2026 onward |
| The direction of the news for 91 companies | classes A and B rest on the type of filing only | the ET-2 reading |
| Trend states for the other 101 securities | J3 is limited to 20 stocks at first | run the trend rule on all 121 |
| Short histories: CDS files from September 2024, inverse funds from 2022, minute prices from 2018 | some joins have few cases | a description only, under 30 separate days |

## 7. What joining tests can prove, and what it cannot

| risk | example from our own record | guard |
|---|---|---|
| More combinations give more lucky results | the search tried 4.8 million pairs and needed scrambled copies to tell 153 real patterns from the 18 that luck reaches | each join is one grid with one verdict |
| Fewer cases in each cell | 91 days split into five classes leave under 20 a class | under 30 separate days a cell is a description |
| A condition known only afterwards is used to pick trades | classes A to E of J1 | the "known when" mark on every column; the tradable forms are tested apart |
| News stands near a move without being its cause | headlines follow price moves (SR-2); a bond sale on a results day (DN-1, corrected by DN-2) | other events in the same window are held apart; sources must have their own clock |
| The reader knew the dates when it scored old documents | TRACK 3.47 and 3.57 | history gives candidates only; the forward record decides |
| A result that holds in one era only | P1's sign flips between 2009 to 2014 and 2022 to 2026 | both halves of the years must agree |

Published work: Harvey, Liu and Zhu (2016), https://www.nber.org/papers/w20592 (after many tests the usual limit is too easy); McWilliams and Siegel (1997), https://www.nrc.gov/docs/ML1208/ML12088A328.pdf (other events have to be kept out of an event's window). Also read: Boudoukh, Feldman, Kogan and Richardson, https://www.nber.org/papers/w18725.pdf ; Baker, Bloom, Davis and Sammon, https://www.nber.org/papers/w28687 ; Engelberg, McLean and Pontiff (2018), https://ideas.repec.org/a/bla/jfinan/v73y2018i5p1971-2001.html .

## 8. What was read for the document (5 Dec 2026)

`docs/TRACK.md` sections 1, 2 and 3.1 to 3.129 line by line, 3.130 to 3.156 by their result lines; `docs/PROJECT_MASTER.md` sections 2, 4, 5 and 8 to 11 (not Part B); `docs/TEST_BOOK.md` Part B; `docs/RESULTS_COMPENDIUM.md`; `docs/POOL_PLAN.md` Part 1; the description of each of the 157 modules in `src/`; the forward records in `data_provenance/live/`. Not read: `scripts_applied/`, the single result files in `docs/`, the data folders that are not uploaded. Left out of the inventory on purpose: the checks of the reader and of the estimator.

## 9. The points the founder checked

| # | point | proposal | founder, 19 Dec 2026 |
|---|---|---|---|
| 1 | What counts as bounce-back news in J1 | the company's own, the group's and the market's, each as its own class | agreed |
| 2 | What is a "no news" window | both lines printed: no item at all, and no positive item | agreed |
| 3 | The centre values of the limits | own-stock score +0.3; sector fund +2%; S&P 500 +1.5%; each at three values | agreed |
| 4 | Which rule J1 runs on first | SS-2a, then SS-2b and SS-2c | agreed |
| 5 | The order of work in section 6 | as written | agreed: "you may execute it according to the order of work" |
| 6 | How the page shows the three sell-off rules while J1 runs | marked "under retest" | agreed |
| 7 | Add `events.jsonl` to the daily push | yes | agreed |

### Older ideas that were already written as joined tests and never run

| idea | where | what it joins |
|---|---|---|
| S2: the run-up before a Fed meeting reverses | TRACK 3.9 | Fed day with the move before it |
| T8: the gain on announcement days, by market condition | PROJECT_MASTER section 10 | scheduled days with the regime |
| S3: trade the Fed-day reaction only where it is strong | TRACK 3.46 | covered by J7 |
| QC-1: the calls over 1 to 3 sessions with the previous day's move held fixed | TRACK 3.52 | covered by J17 |
| QC-2: the calm-state tilt at 1 to 3 sessions, with cost | TRACK 3.52 | covered by J18 |
| Lever E5: scale each call by the weight its source has earned in that regime | TRACK 3.16 | covered by J17 |
| A stop rule on the calls | TRACK 3.17 | an exit rule, like F3 of J1 |
| Implied against realised volatility after an oil shock | TRACK 3.24 | oil shock with the options market |
| Tables H2, H6, H7 | TRACK 3.25 | covered by J8 and J9 |
| "Macro stance plus company trigger" | TRACK 3.89, item 4 | covered by J6 |

## 10. Log: what was added after 5 Dec 2026

New tests are added here when they are registered, each with the joins it belongs to, so that this document stays the one place to ask "can this test be improved or joined again".

| date | test or join | what it is | joins with |
|---|---|---|---|
| 19 Dec 2026 | J1 built | `python -m src.selloff_news_after run` -> `docs/selloff_news_after.md` (TRACK 3.157) | section 2 |
| 19 Dec 2026 | **J22** Uncertainty as an open state | the reader's uncertainty score (from -1 "removes an uncertainty" to +1 "makes the future less predictable") was tested once alone (F4, ET-1). New: uncertainty that stays open on a stock until a later item settles it, and its place in the pool formula; a formula is searched by a learner on the scored items (tests U-1 to U-4, TRACK 3.157) | J3, J6, J10, the pool |
| 19 Dec 2026 | **J23** Sell-side target prices with the trend | a target price raised or cut in the direction of the stock's trend, by all firms and by the large firms only, with the VIX level (test TP-1, TRACK 3.157) | J3, J6, J11 |
| 19 Dec 2026 | Key-word pool | words that keep appearing in news titles and in the companies' filings open a temporary watch; items carrying them are read; a word leaves when its count falls under a fixed number (TRACK 3.157) | J2, J11, the missed-news list |
| 19 Dec 2026 | J13 widened | a statement about a product market inside one company's results (Micron on NAND, 17 Dec 2026) is carried to the other companies by their measured shares of that market | J13, J14 |
| 19 Dec 2026 | The seal of the forward records | `python -m src.forward_seal seal` (TRACK 3.157) | every forward record |
