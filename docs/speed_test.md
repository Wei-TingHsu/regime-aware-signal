# Test SP-1: how many basis points are gone by the time the engine acts?

Fixed in TRACK 3.148 before running. The direction of every trade is the engine's own reading of the text, taken as known the instant the news is out; only the entry minute changes. Own stock, 1-minute prices of the Nasdaq exchange (04:00 to 20:00 New York), basis points (1 bp = 0.01%), BEFORE cost. Minute 0 is the last price before the news -- nobody can trade at it. After-hours trading costs more than in the day; the earlier tests assumed 10 bp for a round trip in a stock (an assumption).
**Verdict, all 35 'lost by waiting' cells together: the strongest would be matched by luck in 0.1% of draws -> WAITING COSTS MORE THAN LUCK. Cells that pass on their own after counting all cells: 14.**

| set | waited until minute | items | average bp missed |
|---|---|---|---|
| results, the news wire's minute, direction = own-stock score | 10 | 215 | +78.8 |
| results, the news wire's minute, direction = own-stock score | 30 | 215 | +95.1 |
| results, the news wire's minute, direction = market score | 10 | 197 | +78.6 |
| results, the news wire's minute, direction = market score | 30 | 197 | +99.2 |
| results, the SEC's stamp, direction = own-stock score | 30 | 393 | +48.4 |
| results, the SEC's stamp, direction = own-stock score | 60 | 390 | +61.7 |
| results, the SEC's stamp, direction = market score | 10 | 353 | +42.6 |
| results, the SEC's stamp, direction = market score | 15 | 353 | +48.7 |
| results, the SEC's stamp, direction = market score | 30 | 352 | +57.3 |
| results, the SEC's stamp, direction = market score | 60 | 349 | +69.9 |
| other company events (material 0.2+), the SEC's stamp, direction = own-stock score | 5 | 258 | +18.8 |
| other company events (material 0.2+), the SEC's stamp, direction = own-stock score | 10 | 251 | +24.6 |
| other company events (material 0.2+), the SEC's stamp, direction = own-stock score | 15 | 250 | +24.5 |
| other company events (material 0.2+), the SEC's stamp, direction = own-stock score | 30 | 258 | +23.2 |


## results, the news wire's minute, direction = own-stock score

215 news items with a price at minute 1.

**1. The path: average move in the scored direction, from the last price before the news to each minute**

| minute | -30 | -15 | -5 | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| average bp | -27.5 | -30.8 | -27.6 | +0.0 | +114.2 | +148.8 | +163.7 | +171.8 | +193.1 | +192.9 | +209.3 | +205.5 | +237.1 |
| items | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 215 | 211 |

**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)

| enter at minute | sold at minute 60 | sold at minute 120 |
|---|---|---|
| 0 (nobody can) | +205.5 (57% of 215); keeps 225% | +237.1 (60% of 211); keeps 194% |
| 1 | +91.3 (56% of 215) | +122.4 (59% of 211) |
| 2 | +56.7 (52% of 215); keeps 62% | +85.9 (57% of 211); keeps 70% |
| 3 | +41.8 (52% of 215); keeps 46% | +68.8 (55% of 211); keeps 56% |
| 5 | +33.6 (51% of 215); keeps 37% | +58.0 (55% of 211); keeps 47% |
| 10 | +12.4 (48% of 215); keeps 14% | +37.7 (52% of 211); keeps 31% |
| 15 | +12.6 (50% of 215); keeps 14% | +37.1 (54% of 211); keeps 30% |
| 30 | -3.8 (48% of 215); keeps -4% | +21.0 (53% of 211); keeps 17% |
| 60 |  | +25.4 (55% of 211); keeps 21% |

**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)

| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |
|---|---|---|---|---|
| 2 | 215 | +34.6 | 54% | 0.0230 |
| 3 | 215 | +49.5 | 58% | 0.0080 |
| 5 | 215 | +57.6 | 58% | 0.0065 |
| 10 | 215 | +78.8 | 56% | 0.0010 |
| 15 | 215 | +78.6 | 54% | 0.0050 |
| 30 | 215 | +95.1 | 54% | 0.0025 |
| 60 | 215 | +91.3 | 56% | 0.0045 |

## results, the news wire's minute, direction = market score

197 news items with a price at minute 1.

**1. The path: average move in the scored direction, from the last price before the news to each minute**

| minute | -30 | -15 | -5 | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| average bp | -14.8 | -21.5 | -17.4 | +0.0 | +82.6 | +111.2 | +121.2 | +131.3 | +161.2 | +165.3 | +181.8 | +177.6 | +179.3 |
| items | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 197 | 194 |

**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)

| enter at minute | sold at minute 60 | sold at minute 120 |
|---|---|---|
| 0 (nobody can) | +177.6 (55% of 197); keeps 187% | +179.3 (56% of 194); keeps 186% |
| 1 | +95.0 (55% of 197) | +96.7 (55% of 194) |
| 2 | +66.4 (52% of 197); keeps 70% | +65.0 (54% of 194); keeps 67% |
| 3 | +56.4 (52% of 197); keeps 59% | +53.4 (51% of 194); keeps 55% |
| 5 | +46.3 (52% of 197); keeps 49% | +40.3 (51% of 194); keeps 42% |
| 10 | +16.4 (48% of 197); keeps 17% | +10.8 (48% of 194); keeps 11% |
| 15 | +12.2 (49% of 197); keeps 13% | +6.0 (48% of 194); keeps 6% |
| 30 | -4.2 (48% of 197); keeps -4% | -10.4 (47% of 194); keeps -11% |
| 60 |  | -5.8 (48% of 194); keeps -6% |

**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)

| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |
|---|---|---|---|---|
| 2 | 197 | +28.6 | 52% | 0.0815 |
| 3 | 197 | +38.6 | 55% | 0.0590 |
| 5 | 197 | +48.7 | 58% | 0.0405 |
| 10 | 197 | +78.6 | 56% | 0.0030 |
| 15 | 197 | +82.8 | 56% | 0.0045 |
| 30 | 197 | +99.2 | 54% | 0.0025 |
| 60 | 197 | +95.0 | 55% | 0.0060 |

## results, the SEC's stamp, direction = own-stock score

396 news items with a price at minute 1.

**1. The path: average move in the scored direction, from the last price before the news to each minute**

| minute | -30 | -15 | -5 | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| average bp | -153.1 | -137.7 | -80.5 | +0.0 | -0.1 | +16.3 | +12.9 | +21.1 | +33.5 | +39.3 | +48.3 | +61.6 | +66.8 |
| items | 392 | 394 | 396 | 396 | 396 | 396 | 395 | 395 | 394 | 394 | 393 | 390 | 377 |

**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)

| enter at minute | sold at minute 60 | sold at minute 120 |
|---|---|---|
| 0 (nobody can) | +61.6 (57% of 390); keeps 100% | +66.8 (54% of 377); keeps 99% |
| 1 | +61.7 (57% of 390) | +67.5 (57% of 377) |
| 2 | +44.9 (56% of 390); keeps 73% | +50.8 (55% of 377); keeps 75% |
| 3 | +48.6 (57% of 389); keeps 78% | +54.5 (57% of 376); keeps 80% |
| 5 | +40.4 (54% of 389); keeps 65% | +45.1 (56% of 376); keeps 67% |
| 10 | +28.0 (55% of 389); keeps 45% | +32.6 (52% of 376); keeps 48% |
| 15 | +22.2 (54% of 389); keeps 36% | +26.1 (53% of 376); keeps 39% |
| 30 | +13.1 (50% of 389); keeps 21% | +17.4 (51% of 376); keeps 26% |
| 60 |  | +3.0 (49% of 377); keeps 5% |

**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)

| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |
|---|---|---|---|---|
| 2 | 396 | +16.4 | 50% | 0.0405 |
| 3 | 395 | +13.1 | 49% | 0.1809 |
| 5 | 395 | +20.9 | 51% | 0.0700 |
| 10 | 394 | +33.4 | 53% | 0.0110 |
| 15 | 394 | +39.1 | 56% | 0.0060 |
| 30 | 393 | +48.4 | 56% | 0.0010 |
| 60 | 390 | +61.7 | 57% | 0.0010 |

## results, the SEC's stamp, direction = market score

354 news items with a price at minute 1.

**1. The path: average move in the scored direction, from the last price before the news to each minute**

| minute | -30 | -15 | -5 | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| average bp | -126.4 | -112.1 | -68.5 | +0.0 | -3.9 | +16.6 | +13.1 | +20.4 | +39.1 | +45.1 | +53.4 | +66.0 | +59.1 |
| items | 350 | 352 | 354 | 354 | 354 | 354 | 353 | 353 | 353 | 353 | 352 | 349 | 340 |

**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)

| enter at minute | sold at minute 60 | sold at minute 120 |
|---|---|---|
| 0 (nobody can) | +66.0 (57% of 349); keeps 94% | +59.1 (54% of 340); keeps 93% |
| 1 | +69.9 (58% of 349) | +63.3 (57% of 340) |
| 2 | +48.9 (54% of 349); keeps 70% | +42.6 (54% of 340); keeps 67% |
| 3 | +52.9 (55% of 348); keeps 75% | +46.4 (55% of 339); keeps 73% |
| 5 | +45.6 (54% of 348); keeps 65% | +38.0 (56% of 339); keeps 60% |
| 10 | +26.7 (55% of 348); keeps 38% | +19.1 (51% of 339); keeps 30% |
| 15 | +20.6 (53% of 348); keeps 29% | +12.6 (52% of 339); keeps 20% |
| 30 | +12.2 (50% of 348); keeps 17% | +4.6 (49% of 339); keeps 7% |
| 60 |  | -9.0 (46% of 340); keeps -14% |

**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)

| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |
|---|---|---|---|---|
| 2 | 354 | +20.5 | 52% | 0.0210 |
| 3 | 353 | +17.0 | 50% | 0.1134 |
| 5 | 353 | +24.0 | 52% | 0.0460 |
| 10 | 353 | +42.6 | 54% | 0.0035 |
| 15 | 353 | +48.7 | 56% | 0.0015 |
| 30 | 352 | +57.3 | 56% | 0.0005 |
| 60 | 349 | +69.9 | 58% | 0.0005 |

## other company events (material 0.2+), the SEC's stamp, direction = own-stock score

274 news items with a price at minute 1.

**1. The path: average move in the scored direction, from the last price before the news to each minute**

| minute | -30 | -15 | -5 | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| average bp | -19.9 | -20.2 | -11.0 | +0.0 | +2.9 | +8.5 | +13.3 | +21.6 | +27.0 | +25.9 | +24.7 | +25.7 | +31.8 |
| items | 264 | 269 | 268 | 281 | 274 | 269 | 264 | 261 | 256 | 255 | 263 | 252 | 246 |

**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)

| enter at minute | sold at minute 60 | sold at minute 120 |
|---|---|---|
| 0 (nobody can) | +26.7 (51% of 247); keeps 113% | +32.8 (56% of 243); keeps 111% |
| 1 | +23.6 (49% of 247) | +29.5 (57% of 243) |
| 2 | +16.6 (52% of 244); keeps 73% | +21.8 (55% of 240); keeps 77% |
| 3 | +11.8 (49% of 241); keeps 52% | +18.3 (54% of 236); keeps 62% |
| 5 | +3.0 (48% of 242); keeps 13% | +9.1 (51% of 236); keeps 30% |
| 10 | -0.6 (48% of 234); keeps -2% | +5.6 (52% of 233); keeps 18% |
| 15 | +0.0 (48% of 235); keeps 0% | +7.6 (54% of 227); keeps 22% |
| 30 | +0.0 (47% of 240); keeps 0% | +4.6 (55% of 233); keeps 15% |
| 60 |  | +6.0 (55% of 229); keeps 19% |

**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)

| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |
|---|---|---|---|---|
| 2 | 268 | +5.6 | 35% | 0.0365 |
| 3 | 262 | +10.3 | 43% | 0.0010 |
| 5 | 258 | +18.8 | 49% | 0.0005 |
| 10 | 251 | +24.6 | 51% | 0.0005 |
| 15 | 250 | +24.5 | 50% | 0.0005 |
| 30 | 258 | +23.2 | 52% | 0.0020 |
| 60 | 247 | +23.6 | 49% | 0.0040 |

## Where the listener stands today (its own log, `docs/live_news_log.md`)

48 live items. From publication to the listener SEEING the item: middle 173 minutes; within 2 minutes on 15%, within 10 minutes on 23%, later than an hour on 71%. From seeing it to the score being READY: middle 6 seconds, longest 37 seconds.

So the reading is not what takes the time; SEEING the item is. An item seen after an hour is past every entry in the tables above.

| first source | items | published -> seen, middle, minutes | within 2 minutes | later than an hour |
|---|---|---|---|---|
| SEC filings | 14 | 51 | 36% | 50% |
| SK Hynix newsroom | 10 | 169 | 0% | 100% |
| SemiAnalysis | 8 | 646802 | 0% | 100% |
| NVIDIA newsroom | 6 | 283 | 0% | 67% |
| Hunterbrook | 6 | 46730 | 0% | 83% |
| PR Newswire | 4 | 2 | 50% | 0% |

What this cannot say: prices are 1-minute closes on one exchange; after hours there are few trades, so a real order of size would move the price and pay a wide spread; the wire's minute is exact to one minute, so 'minute 1' can be up to 119 seconds after the true release. The direction is the engine's reading of the FULL text; whether a headline alone gives the same direction is a separate test (it needs reading, which costs Anthropic credit).
Sources: SEC EDGAR and the news-wire times of TRACK 3.66 (public); Databento XNAS.ITCH 1-minute prices (licensed, not uploaded); the engine's scores (`processed/`, not uploaded).
