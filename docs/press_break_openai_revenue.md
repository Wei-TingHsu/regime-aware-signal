# Test PR-1, openai_revenue: the minute prices broke, and how late each source was

Fixed in TRACK 3.153 before running. Window 2026-12-03 15:00 to 2026-12-04 09:30 New York. The break minute is the start of the largest fall over 5 minutes of the Nasdaq-100 future. Prices: Databento, 1-minute closes (licensed, not uploaded).

| market | largest 5-minute fall starts (New York) | size of that fall | whole window, start to end |
|---|---|---|---|
| Nasdaq-100 future | 2026-12-04 08:54 | -0.81% | -1.48% |
| S&P 500 future | 2026-12-04 08:54 | -0.43% | -0.52% |
| NVDA (Nasdaq exchange, 04:00-20:00 only) | 2026-12-04 08:56 | -2.85% | -5.90% |
| ORCL (Nasdaq exchange, 04:00-20:00 only) | 2026-12-04 08:55 | -1.11% | -5.85% |
| AMD (Nasdaq exchange, 04:00-20:00 only) | 2026-12-04 08:54 | -1.66% | -4.41% |
| AVGO (Nasdaq exchange, 04:00-20:00 only) | 2026-12-04 08:54 | -0.67% | -3.92% |
| MU (Nasdaq exchange, 04:00-20:00 only) | 2026-12-04 08:56 | -1.25% | -4.81% |

**BREAK MINUTE: 2026-12-04 08:54 New York.**

## The Nasdaq-100 future every 30 minutes (from the start of the window)

| New York time | move from the start |
|---|---|
| 03 Dec 15:00 | +0.00% |
| 03 Dec 15:30 | +0.25% |
| 03 Dec 16:00 | +0.28% |
| 03 Dec 16:30 | +0.33% |
| 03 Dec 17:00 | +0.26% |
| 03 Dec 18:00 | +0.40% |
| 03 Dec 18:30 | +0.05% |
| 03 Dec 19:00 | +0.13% |
| 03 Dec 19:30 | +0.11% |
| 03 Dec 20:00 | +0.44% |
| 03 Dec 20:30 | +0.40% |
| 03 Dec 21:00 | +0.20% |
| 03 Dec 21:30 | -0.63% |
| 03 Dec 22:00 | -1.37% |
| 03 Dec 22:30 | -1.53% |
| 03 Dec 23:00 | -1.66% |
| 03 Dec 23:30 | -1.41% |
| 04 Dec 00:00 | -1.79% |
| 04 Dec 00:30 | -1.91% |
| 04 Dec 01:00 | -2.31% |
| 04 Dec 01:30 | -2.11% |
| 04 Dec 02:00 | -1.94% |
| 04 Dec 02:30 | -1.94% |
| 04 Dec 03:00 | -2.23% |
| 04 Dec 03:30 | -1.99% |
| 04 Dec 04:00 | -1.78% |
| 04 Dec 04:30 | -1.81% |
| 04 Dec 05:00 | -1.89% |
| 04 Dec 05:30 | -1.50% |
| 04 Dec 06:00 | -1.72% |
| 04 Dec 06:30 | -1.53% |
| 04 Dec 07:00 | -1.57% |
| 04 Dec 07:30 | -1.38% |
| 04 Dec 08:00 | -1.37% |
| 04 Dec 08:30 | -1.10% |
| 04 Dec 09:00 | -1.72% |
| 04 Dec 09:30 | -1.48% |

Move of the future from the start of the window to the break minute: -1.13%. If this is already a large fall, the story was leaking or the fall was a slide, and the 'break minute' marks only its steepest part.

## How late each source was

| source (and where its time comes from) | its time (New York) | minutes after the break |
|---|---|---|
| Bloomberg relay (its own stamp) | 2026-12-03 23:12 | -582 |
| Business Times Singapore (first seen by the news index) | 2026-12-04 01:30 | -444 |
| Investor's Business Daily (first seen by the news index) | 2026-12-04 06:00 | -174 |

What this cannot say: the break minute is the market's reaction, which can come a minute or two after the story appeared, or before it if the story leaked. Times from the news index are in steps of 15 minutes and are the minute the index saw the page, not the minute it was published.
