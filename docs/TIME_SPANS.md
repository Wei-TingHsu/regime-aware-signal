# Which years should judge a rule? The time span of every test, set by rule

Written 22 Dec 2026 (TRACK 3.159) on the founder's request: 'some backtest data we used are starting from 2018 but not all of my hypothesis were spotted this back over time, some hypothesis came out after trump became president in this second roll ... design a smart way to define the most suitable time span.' This page is the method. No test has been re-run with it yet.

## The short answer

A rule is judged on the days on which its CAUSE existed, not on one span for everything. The span is fixed from the cause, before the result is looked at again. Then one more check is added that lets luck choose its best span too, so that a pass means something.

Two mistakes this avoids:

| mistake | what goes wrong |
|---|---|
| one span for all rules (2018 to 2026) | a rule about tariffs under the second Trump term is judged mostly on years in which its cause did not exist; its real effect is watered down and it fails |
| trying spans until one passes (2018-, 2019-, 2020- ...) | with enough spans tried, luck alone passes; the pass would not repeat |

## Step 1. Every rule gets its cause written down

One line per rule, taken from its own registration text in `docs/TRACK.md`: what in the world makes this rule work. Examples: 'the White House sets tariffs by announcement', 'AI spending drives chip shares', 'the Fed is cutting', 'a company borrows to build data centres', or 'no dated cause: how investors behave after a fall'.

## Step 2. Four ways to turn the cause into a span

They are used together. Each answers a different question.

| way | question it answers | how the span is found | never uses |
|---|---|---|---|
| A. The cause has a birthday | from which day did the cause exist? | a calendar of dated public events (below); the rule's span starts at its event | the rule's own result |
| B. Days like today | which past days looked like the market of now? | the engine's own regime label of each past day (it was computed with the data of that day only), plus two or three plain conditions known that day (VIX level, direction of rates, trend of the chip fund); the rule is judged on the matching days, old or new | the rule's own result |
| C. Did the effect switch on at an event? | does the rule's average change at one of the calendar dates? | the rule's result before and after each calendar date; only the calendar's dates are tried (about a dozen), not every day | any date outside the calendar |
| D. Weigh, do not cut | how much should an old trade count? | every trade counts, but its weight halves every H years; H = 1, 2, 4 and 'never' are all shown | a single start date |

Way B is the one that goes beyond calendar years: it keeps an old year that resembles today and drops a recent year that does not.

### The calendar of events (draft; each date gets its public source in `docs/SOURCES.md` before it is used)

| date | event | rules it is the birthday of |
|---|---|---|
| 22 Mar 2018 to 15 Jan 2020 | first tariff actions on China to the phase-one deal | tariff and trade-policy rules: an EARLIER SIMILAR PERIOD |
| 15 Mar 2020 | rates cut to zero (Covid) | zero-rate rules |
| 16 Mar 2022 / 26 Jul 2023 / 18 Sep 2024 | first rise, last rise, first cut of the Fed | Fed-statement and rate rules, by phase |
| 7 Oct 2022 | first broad US export rule on advanced chips | export-control rules |
| 30 Nov 2022 / 24 May 2023 | ChatGPT released / NVIDIA's guidance that began the AI spending run | AI-chain rules (results, read-across, the pool) |
| 5 Nov 2024 / 20 Jan 2025 | election / start of the second Trump term | rules whose cause is this administration's way of making policy |
| 27 Jan 2025 | the DeepSeek sell-off | 'cheaper AI' rules |
| 2 Apr 2025 | the 'Liberation Day' tariffs | tariff rules, second period |
| autumn 2025 on (to be dated from our debt filings) | AI companies borrow at scale | debt, CDS and funding rules |
| 6 Oct 2026 / 11 Nov 2026 (our own files) | NVIDIA's highest close / its chief executive's resignation | the pool's subtraction side |

## Step 3. The months that gave you the idea are not proof

A rule noticed in 2025 because it worked in 2025 will pass on 2025. That is the idea checking itself. So inside a rule's span the evidence has three grades:

| grade | what it is | what it is worth |
|---|---|---|
| 1. The span that gave the idea | the days of the rule's span up to the day it was registered in TRACK | a candidate, if it also beats the luck check of Step 4 |
| 2. An earlier similar period | the same cause at another time (tariffs: 2018 to 2019; a Fed cutting phase: 2019; 'days like today' from Way B before the idea existed) | a second, independent sample: this is the proof that does not need years of waiting |
| 3. After registration | the forward record | the final proof |

A rule with grades 1 and 2 can be shown as 'passes in its period, confirmed on an earlier similar period' without waiting for grade 3. This is the answer to 'the tests should not just be all verified by forward tests'.

## Step 4. The luck check for the span

Whenever more than one span is looked at (Ways C and D do this), luck gets the same freedom: the rule's trade dates are shuffled in blocks 2,000 times, each time luck picks ITS best span among the same choices, and the rule passes only if its own best span beats 95% of luck's best spans. The same method as in J1, with the span added to what luck may choose.

## Step 5. When the span is short

The second term is 23 months old. A rare rule has few days in it. Three rules:

1. The limit of 30 separate days stays.
2. Under 30 days, rules of one family are judged together (one verdict for the family), or an earlier similar period supplies the days.
3. The number shown for a short span is mixed with the all-years number in proportion to the days the span has: weight of the span = days in the span / (days in the span + 30).

Example with made-up numbers: a rule has +20 bp a trade on all years and +90 bp on 12 days of its span. Weight = 12 / (12 + 30) = 0.29. Shown: 0.29 x 90 + 0.71 x 20 = 40 bp. With 60 days in the span the weight would be 0.67.

## Step 6. Every period-rule carries its end

A rule that passes only in its period is written with the condition that ends it: 'valid while this administration sets tariffs by announcement', 'valid while the Fed is cutting', 'valid while the regime label is the one of today'. The page shows 'valid while ...', and the rule goes quiet by itself when the condition ends. This is the answer to 'when trump resigns the effects might go away'.

## What a verdict looks like afterwards

| label | meaning |
|---|---|
| passes on all years | as today |
| passes in its period, confirmed on an earlier similar period | new; shown with the period and its end condition |
| candidate in its period | passes grade 1 only; goes to the forward record; not shown as a rule |
| fails | fails on its own span too |

Each rule has ONE home span (from Ways A and B). The other views are printed next to it and do not change the verdict.

## What this can and cannot promise

It will move verdicts both ways: some rules that failed on 2018 to 2026 will pass in their period, and some that passed will fail once the months that gave the idea are set apart. Which ones cannot be known before the re-run, and the rule for the span must be fixed before it.

## Order of work

| step | what | who |
|---|---|---|
| 1 | the calendar above as a file (`config/eras.yaml`), every date with its source | Claude; the founder checks the list and adds events he trades on |
| 2 | the cause, the birthday and the end condition for each of the 115 lines of the inventory (`docs/CONNECTED_RETESTS.md`, section 4) | Claude from the registration texts; the founder corrects the ones he remembers differently |
| 3 | `src/time_spans.py`: takes any table of trades (day, result) and prints the home span, the four ways, the three grades and the luck check | Claude |
| 4 | first run on the three sell-off rules (their 937 trades are on disk), then the AI-chain event rules, then the rest in the order of the Connected Retests | the founder's laptop |
