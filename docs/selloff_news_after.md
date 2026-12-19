# J1: the sell-off rules and the news that arrived after the fall

Made 2026-12-19 19:15. Registered in TRACK 3.157 before the first run; plan in `docs/CONNECTED_RETESTS.md`, section 2. Every past trade of the frozen rules (`docs/selloff_rules.json`): sold at the open after the fall, closed at the rule's exit; result after 30 bp of cost. A trade is marked by what arrived between the close of the fall day and the exit. Classes are known only after the trade: they explain a result, they cannot choose a trade. The forms that can be traded are in each rule's last tables.

Files read: 38145 8-K filings to 2026-11-20; 2610 scored items of 14 companies; 134 Fed statement days; 571 large release days (CPI, PCE, payrolls, GDP). A company's own news has a direction only where the engine scored it; elsewhere it is 'direction not read'.

## SS-2a: 185 trades on 179 separate days, 2005 to 2026

All trades: +87 bp a trade against the S&P 500 after 30 bp of cost; +88 bp alone. Scored companies (direction of the news known): 148 of 185 trades.

### What arrived between the close of the fall day and the exit (dated news; limits +0.3)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| A. own good news | 0 | 0 | | | | |
| C. a peer's results read as good, none of its own | 29 | 29 | +65 | +21 | +97 | 62% |
| D. Fed statement or large release in the window, neither of the above | 36 | 36 | +45 | +100 | +26 | 56% |
| **any dated bounce-back news (A, C or D)** | 65 | 65 | +54 | +57 | +58 | 58% |
| B. own bad news only | 5 | 5 | +176 | +418 | +117 | 80% |
| U. own filing, direction not read | 11 | 11 | +20 | +151 | -42 | 64% |
| **E. nothing dated on file** | 104 | 100 | +110 | +195 | +120 | 64% |
| no positive item at all (B, U and E together) | 120 | 114 | +105 | +210 | +105 | 65% |

Share of the rule's total losses that sits in trades with dated bounce-back news: 37% (those trades are 35% of all trades). In trades where the sector fund or the S&P 500 had a strong up day: 37% (27% of all trades).

### Price moves in the window (not a cause: how much of the result was the group's or the market's own rebound)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| sector fund up 2% or more on a day | 45 | 45 | +93 | +162 | +28 | 62% |
| sector fund not | 140 | 134 | +85 | +131 | +107 | 63% |
| S&P 500 up 1.5% or more on a day | 22 | 22 | -167 | -93 | -308 | 41% |
| S&P 500 not | 163 | 157 | +121 | +174 | +142 | 66% |
| **no dated news and no strong up day** | 91 | 85 | +121 | +207 | +145 | 66% |

**Chance.** Gap at the centre limit: trades without dated bounce-back news +105 bp, with +54 bp. Labels mixed at random among this rule's own trades 2000 times, the three score limits judged together: a gap this large or larger in 52.2% of the mixes.

### The 27 combinations of the three limits: the trades with no dated bounce-back news and no strong up day

| score limit | sector fund limit % | S&P 500 limit % | trades | separate days | against the S&P 500, bp | share with a gain |
|---|---|---|---|---|---|---|
| 0.2 | 1.5 | 1 | 64 | 60 | +125 | 67% |
| 0.2 | 1.5 | 1.5 | 72 | 67 | +145 | 68% |
| 0.2 | 1.5 | 2 | 73 | 68 | +150 | 68% |
| 0.2 | 2 | 1 | 75 | 70 | +112 | 67% |
| 0.2 | 2 | 1.5 | 89 | 83 | +115 | 65% |
| 0.2 | 2 | 2 | 91 | 85 | +118 | 66% |
| 0.2 | 3 | 1 | 84 | 79 | +122 | 67% |
| 0.2 | 3 | 1.5 | 99 | 93 | +119 | 65% |
| 0.2 | 3 | 2 | 104 | 98 | +114 | 65% |
| 0.3 | 1.5 | 1 | 66 | 62 | +133 | 68% |
| 0.3 | 1.5 | 1.5 | 74 | 69 | +151 | 69% |
| 0.3 | 1.5 | 2 | 75 | 70 | +156 | 69% |
| 0.3 | 2 | 1 | 77 | 72 | +119 | 68% |
| 0.3 | 2 | 1.5 | 91 | 85 | +121 | 66% |
| 0.3 | 2 | 2 | 93 | 87 | +124 | 67% |
| 0.3 | 3 | 1 | 86 | 81 | +128 | 67% |
| 0.3 | 3 | 1.5 | 101 | 95 | +124 | 65% |
| 0.3 | 3 | 2 | 106 | 100 | +119 | 66% |
| 0.5 | 1.5 | 1 | 67 | 63 | +129 | 67% |
| 0.5 | 1.5 | 1.5 | 75 | 70 | +147 | 68% |
| 0.5 | 1.5 | 2 | 76 | 71 | +152 | 68% |
| 0.5 | 2 | 1 | 78 | 73 | +116 | 67% |
| 0.5 | 2 | 1.5 | 92 | 86 | +118 | 65% |
| 0.5 | 2 | 2 | 94 | 88 | +121 | 66% |
| 0.5 | 3 | 1 | 87 | 82 | +125 | 67% |
| 0.5 | 3 | 1.5 | 102 | 96 | +122 | 65% |
| 0.5 | 3 | 2 | 107 | 101 | +117 | 65% |

### The forms that can be traded (each uses only what is known in time)

| form | group | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|---|
| F1 skip scheduled news | no results of its own or of a peer, no Fed day, no large release in the window (the trades kept) | 101 | 97 | +119 | +205 | +118 | 67% |
| F1 | one of them in the window (the trades skipped) | 84 | 82 | +48 | +83 | +53 | 57% |
| F2 the news before the open | no filing of its own between the close and the next open | 174 | 169 | +86 | +144 | +89 | 62% |
| F2 | a filing of its own overnight, read as good | 0 | 0 | | | | |
| F2 | a filing of its own overnight, read as bad | 1 | 1 | +134 | +134 | +374 | 100% |
| F2 | a filing of its own overnight, direction not read | 10 | 10 | +94 | +68 | +42 | 70% |
| F4 peers that fell 3% or more on the fall day | none | 108 | 108 | +28 | +20 | +28 | 55% |
| F4 | one or two | 53 | 49 | +70 | +181 | +78 | 70% |
| F4 | three or more | 24 | 22 | +391 | +425 | +381 | 83% |

F3, leave at the close of the first rebound day (the stock alone, bp a trade; every trade counted, a trade with no such day keeps its normal exit):

| exit rule | all trades | 2018 on |
|---|---|---|
| the rule's own exit | +88 | +143 |
| leave on the first day with a good item of its own (score 0.2 or more) or a Fed statement | +95 | +159 |
| leave on the first day with a good item of its own (score 0.3 or more) or a Fed statement | +95 | +159 |
| leave on the first day with a good item of its own (score 0.5 or more) or a Fed statement | +95 | +159 |
| leave on the first day the sector fund closes 1.5% or more up | +78 | +113 |
| leave on the first day the sector fund closes 2% or more up | +78 | +110 |
| leave on the first day the sector fund closes 3% or more up | +91 | +134 |

## SS-2b: 372 trades on 323 separate days, 2005 to 2025

All trades: +37 bp a trade against the S&P 500 after 30 bp of cost; +44 bp alone. Scored companies (direction of the news known): 56 of 372 trades.

### What arrived between the close of the fall day and the exit (dated news; limits +0.3)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| A. own good news | 1 | 1 | -94 |  | -152 | 0% |
| C. a peer's results read as good, none of its own | 15 | 15 | +101 | +70 | +146 | 60% |
| D. Fed statement or large release in the window, neither of the above | 98 | 83 | -8 | +32 | +1 | 49% |
| **any dated bounce-back news (A, C or D)** | 114 | 95 | +6 | +38 | +19 | 50% |
| B. own bad news only | 0 | 0 | | | | |
| U. own filing, direction not read | 40 | 40 | +16 | +57 | +10 | 48% |
| **E. nothing dated on file** | 218 | 195 | +57 | +82 | +64 | 59% |
| no positive item at all (B, U and E together) | 258 | 229 | +51 | +78 | +56 | 57% |

Share of the rule's total losses that sits in trades with dated bounce-back news: 37% (those trades are 31% of all trades). In trades where the sector fund or the S&P 500 had a strong up day: 14% (10% of all trades).

### Price moves in the window (not a cause: how much of the result was the group's or the market's own rebound)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| sector fund up 2% or more on a day | 30 | 25 | +79 | +151 | +5 | 50% |
| sector fund not | 342 | 304 | +33 | +53 | +48 | 55% |
| S&P 500 up 1.5% or more on a day | 22 | 17 | +192 | +198 | +103 | 64% |
| S&P 500 not | 350 | 306 | +27 | +49 | +41 | 54% |
| **no dated news and no strong up day** | 237 | 213 | +55 | +81 | +67 | 57% |

**Chance.** Gap at the centre limit: trades without dated bounce-back news +51 bp, with +6 bp. Labels mixed at random among this rule's own trades 2000 times, the three score limits judged together: a gap this large or larger in 22.5% of the mixes.

### The 27 combinations of the three limits: the trades with no dated bounce-back news and no strong up day

| score limit | sector fund limit % | S&P 500 limit % | trades | separate days | against the S&P 500, bp | share with a gain |
|---|---|---|---|---|---|---|
| 0.2 | 1.5 | 1 | 200 | 183 | +70 | 58% |
| 0.2 | 1.5 | 1.5 | 221 | 202 | +63 | 58% |
| 0.2 | 1.5 | 2 | 226 | 207 | +67 | 59% |
| 0.2 | 2 | 1 | 208 | 187 | +63 | 57% |
| 0.2 | 2 | 1.5 | 236 | 212 | +53 | 57% |
| 0.2 | 2 | 2 | 243 | 218 | +56 | 58% |
| 0.2 | 3 | 1 | 213 | 190 | +60 | 57% |
| 0.2 | 3 | 1.5 | 244 | 217 | +47 | 57% |
| 0.2 | 3 | 2 | 252 | 224 | +49 | 57% |
| 0.3 | 1.5 | 1 | 201 | 184 | +72 | 58% |
| 0.3 | 1.5 | 1.5 | 222 | 203 | +65 | 59% |
| 0.3 | 1.5 | 2 | 227 | 208 | +68 | 59% |
| 0.3 | 2 | 1 | 209 | 188 | +65 | 57% |
| 0.3 | 2 | 1.5 | 237 | 213 | +55 | 57% |
| 0.3 | 2 | 2 | 244 | 219 | +58 | 58% |
| 0.3 | 3 | 1 | 214 | 191 | +62 | 57% |
| 0.3 | 3 | 1.5 | 245 | 218 | +49 | 57% |
| 0.3 | 3 | 2 | 253 | 225 | +51 | 57% |
| 0.5 | 1.5 | 1 | 201 | 184 | +72 | 58% |
| 0.5 | 1.5 | 1.5 | 222 | 203 | +65 | 59% |
| 0.5 | 1.5 | 2 | 227 | 208 | +68 | 59% |
| 0.5 | 2 | 1 | 209 | 188 | +65 | 57% |
| 0.5 | 2 | 1.5 | 237 | 213 | +55 | 57% |
| 0.5 | 2 | 2 | 244 | 219 | +58 | 58% |
| 0.5 | 3 | 1 | 214 | 191 | +62 | 57% |
| 0.5 | 3 | 1.5 | 245 | 218 | +49 | 57% |
| 0.5 | 3 | 2 | 253 | 225 | +51 | 57% |

### The forms that can be traded (each uses only what is known in time)

| form | group | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|---|
| F1 skip scheduled news | no results of its own or of a peer, no Fed day, no large release in the window (the trades kept) | 199 | 179 | +67 | +89 | +70 | 59% |
| F1 | one of them in the window (the trades skipped) | 173 | 152 | +3 | +39 | +15 | 50% |
| F2 the news before the open | no filing of its own between the close and the next open | 339 | 296 | +41 | +67 | +51 | 55% |
| F2 | a filing of its own overnight, read as good | 1 | 1 | -94 |  | -152 | 0% |
| F2 | a filing of its own overnight, read as bad | 0 | 0 | | | | |
| F2 | a filing of its own overnight, direction not read | 33 | 33 | -6 | +33 | -22 | 48% |
| F4 peers that fell 3% or more on the fall day | none | 260 | 241 | +23 | +12 | +28 | 53% |
| F4 | one or two | 83 | 79 | +51 | +129 | +65 | 64% |
| F4 | three or more | 29 | 23 | +123 | +212 | +131 | 41% |

F3, leave at the close of the first rebound day (the stock alone, bp a trade; every trade counted, a trade with no such day keeps its normal exit):

| exit rule | all trades | 2018 on |
|---|---|---|
| the rule's own exit | +44 | +74 |
| leave on the first day with a good item of its own (score 0.2 or more) or a Fed statement | +43 | +71 |
| leave on the first day with a good item of its own (score 0.3 or more) or a Fed statement | +43 | +71 |
| leave on the first day with a good item of its own (score 0.5 or more) or a Fed statement | +43 | +71 |
| leave on the first day the sector fund closes 1.5% or more up | +41 | +63 |
| leave on the first day the sector fund closes 2% or more up | +39 | +61 |
| leave on the first day the sector fund closes 3% or more up | +43 | +70 |

## SS-2c: 380 trades on 351 separate days, 2005 to 2026

All trades: +64 bp a trade against the S&P 500 after 30 bp of cost; +40 bp alone. Scored companies (direction of the news known): 130 of 380 trades.

### What arrived between the close of the fall day and the exit (dated news; limits +0.3)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| A. own good news | 0 | 0 | | | | |
| C. a peer's results read as good, none of its own | 48 | 46 | +104 | +66 | +81 | 60% |
| D. Fed statement or large release in the window, neither of the above | 120 | 110 | +76 | +39 | +29 | 59% |
| **any dated bounce-back news (A, C or D)** | 168 | 154 | +84 | +50 | +44 | 60% |
| B. own bad news only | 0 | 0 | | | | |
| U. own filing, direction not read | 27 | 27 | -307 | -238 | -323 | 52% |
| **E. nothing dated on file** | 185 | 175 | +100 | +88 | +89 | 59% |
| no positive item at all (B, U and E together) | 212 | 199 | +48 | +62 | +37 | 58% |

Share of the rule's total losses that sits in trades with dated bounce-back news: 41% (those trades are 44% of all trades). In trades where the sector fund or the S&P 500 had a strong up day: 49% (34% of all trades).

### Price moves in the window (not a cause: how much of the result was the group's or the market's own rebound)

| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|
| sector fund up 2% or more on a day | 109 | 101 | +19 | +25 | -108 | 54% |
| sector fund not | 271 | 253 | +82 | +71 | +99 | 61% |
| S&P 500 up 1.5% or more on a day | 92 | 83 | +21 | -5 | -140 | 50% |
| S&P 500 not | 288 | 268 | +77 | +77 | +97 | 61% |
| **no dated news and no strong up day** | 146 | 136 | +78 | +85 | +109 | 60% |

**Chance.** Gap at the centre limit: trades without dated bounce-back news +48 bp, with +84 bp. Labels mixed at random among this rule's own trades 2000 times, the three score limits judged together: a gap this large or larger in 37.6% of the mixes.

### The 27 combinations of the three limits: the trades with no dated bounce-back news and no strong up day

| score limit | sector fund limit % | S&P 500 limit % | trades | separate days | against the S&P 500, bp | share with a gain |
|---|---|---|---|---|---|---|
| 0.2 | 1.5 | 1 | 110 | 104 | +89 | 63% |
| 0.2 | 1.5 | 1.5 | 127 | 120 | +84 | 61% |
| 0.2 | 1.5 | 2 | 131 | 124 | +94 | 62% |
| 0.2 | 2 | 1 | 123 | 114 | +82 | 62% |
| 0.2 | 2 | 1.5 | 145 | 135 | +77 | 60% |
| 0.2 | 2 | 2 | 154 | 144 | +80 | 60% |
| 0.2 | 3 | 1 | 128 | 119 | +82 | 62% |
| 0.2 | 3 | 1.5 | 153 | 143 | +78 | 60% |
| 0.2 | 3 | 2 | 168 | 158 | +70 | 60% |
| 0.3 | 1.5 | 1 | 111 | 105 | +91 | 63% |
| 0.3 | 1.5 | 1.5 | 128 | 121 | +86 | 61% |
| 0.3 | 1.5 | 2 | 132 | 125 | +96 | 62% |
| 0.3 | 2 | 1 | 124 | 115 | +83 | 62% |
| 0.3 | 2 | 1.5 | 146 | 136 | +78 | 60% |
| 0.3 | 2 | 2 | 155 | 145 | +82 | 61% |
| 0.3 | 3 | 1 | 130 | 121 | +88 | 63% |
| 0.3 | 3 | 1.5 | 155 | 145 | +83 | 61% |
| 0.3 | 3 | 2 | 170 | 160 | +75 | 61% |
| 0.5 | 1.5 | 1 | 111 | 105 | +91 | 63% |
| 0.5 | 1.5 | 1.5 | 128 | 121 | +86 | 61% |
| 0.5 | 1.5 | 2 | 132 | 125 | +96 | 62% |
| 0.5 | 2 | 1 | 124 | 115 | +83 | 62% |
| 0.5 | 2 | 1.5 | 146 | 136 | +78 | 60% |
| 0.5 | 2 | 2 | 155 | 145 | +82 | 61% |
| 0.5 | 3 | 1 | 131 | 122 | +87 | 63% |
| 0.5 | 3 | 1.5 | 156 | 146 | +82 | 60% |
| 0.5 | 3 | 2 | 171 | 161 | +75 | 60% |

### The forms that can be traded (each uses only what is known in time)

| form | group | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |
|---|---|---|---|---|---|---|---|
| F1 skip scheduled news | no results of its own or of a peer, no Fed day, no large release in the window (the trades kept) | 128 | 123 | +26 | +41 | +21 | 56% |
| F1 | one of them in the window (the trades skipped) | 252 | 230 | +83 | +65 | +49 | 60% |
| F2 the news before the open | no filing of its own between the close and the next open | 363 | 336 | +75 | +62 | +50 | 59% |
| F2 | a filing of its own overnight, read as good | 0 | 0 | | | | |
| F2 | a filing of its own overnight, read as bad | 0 | 0 | | | | |
| F2 | a filing of its own overnight, direction not read | 17 | 17 | -182 | -111 | -172 | 53% |
| F4 peers that fell 3% or more on the fall day | none | 195 | 192 | +52 | +36 | +24 | 56% |
| F4 | one or two | 98 | 93 | +90 | +102 | +90 | 64% |
| F4 | three or more | 87 | 77 | +62 | +46 | +20 | 57% |

F3, leave at the close of the first rebound day (the stock alone, bp a trade; every trade counted, a trade with no such day keeps its normal exit):

| exit rule | all trades | 2018 on |
|---|---|---|
| the rule's own exit | +40 | +31 |
| leave on the first day with a good item of its own (score 0.2 or more) or a Fed statement | +37 | +31 |
| leave on the first day with a good item of its own (score 0.3 or more) or a Fed statement | +37 | +31 |
| leave on the first day with a good item of its own (score 0.5 or more) or a Fed statement | +37 | +31 |
| leave on the first day the sector fund closes 1.5% or more up | +27 | +43 |
| leave on the first day the sector fund closes 2% or more up | +25 | +37 |
| leave on the first day the sector fund closes 3% or more up | +24 | +23 |
