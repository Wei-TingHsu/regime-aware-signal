# Test PR-1, openai_evening: the minute prices broke, and how late each source was

Fixed in TRACK 3.153 before running. Window 2026-12-03 20:30 to 2026-12-03 23:30 New York. The break minute is the start of the largest fall over 5 minutes of the Nasdaq-100 future. Prices: Databento, 1-minute closes (licensed, not uploaded).

| market | largest 5-minute fall starts (New York) | size of that fall | whole window, start to end |
|---|---|---|---|
| Nasdaq-100 future | 2026-12-03 21:33 | -0.47% | -1.80% |
| S&P 500 future | 2026-12-03 21:33 | -0.23% | -0.80% |

**BREAK MINUTE: 2026-12-03 21:33 New York.**

## The Nasdaq-100 future every 30 minutes (from the start of the window)

| New York time | move from the start |
|---|---|
| 03 Dec 20:30 | +0.00% |
| 03 Dec 21:00 | -0.20% |
| 03 Dec 21:30 | -1.03% |
| 03 Dec 22:00 | -1.76% |
| 03 Dec 22:30 | -1.92% |
| 03 Dec 23:00 | -2.04% |
| 03 Dec 23:30 | -1.80% |

Move of the future from the start of the window to the break minute: -1.08%. If this is already a large fall, the story was leaking or the fall was a slide, and the 'break minute' marks only its steepest part.

## How late each source was

| source (and where its time comes from) | its time (New York) | minutes after the break |
|---|---|---|
| Bloomberg relay (its own stamp) | 2026-12-03 23:12 | +99 |

What this cannot say: the break minute is the market's reaction, which can come a minute or two after the story appeared, or before it if the story leaked. Times from the news index are in steps of 15 minutes and are the minute the index saw the page, not the minute it was published.
