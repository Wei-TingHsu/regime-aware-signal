# Live outcomes: the forward record of the candidate rules

Each row is one live event seen and scored by `src/news_listener.py`, priced afterwards. The rules and their cells were fixed before any row existed (TRACK 3.64). Returns in bp (1 bp = 0.01%) in the direction of the trade, before cost. None of these is yet a confirmed signal.

## Running totals

| rule | what | trades with a price | average, before cost | assumed cost | right on | backtest said |
|---|---|---|---|---|---|---|
| Fed-statement rule (FA-1) | Fed statement score -> Nasdaq future, 1 min after the release, hold 60 min | 1 | +13.8 bp | 2 bp | 100% | +30.0 bp, 74% of 101 |
| Fed-day gold rule (FA-2) | Fed day: gold's move from the release to 15:15 -> held to the next 09:30 | 1 | +18.7 bp | 2 bp | 100% | +40.3 bp, 67% of 132 |
| Sector-reading rule (FA-3) | results: market score -> own stock, 5 min after, hold 30 min | 4 | -49.5 bp | 10 bp | 0% | +41.4 bp, 58% of 330 |
| Strong-results rule (FA-4) | results, step rule: own-stock score of 0.7 or more in size -> own stock, 1 min after, hold 60 min | 2 | +74.8 bp | 10 bp | 100% | +141.5 bp per trade on 140 trades, 2020-2026, thresholds fitted on earlier years |
| Overnight Nasdaq rule (QC-3) | results after the close: results against prior guidance -> Nasdaq future, 5 min after, to the next 09:35 | 3 | +7.7 bp | 2 bp | 67% | +16.7 bp, 61% of 294 |
| What a user could have done (CV-1) | customer view: own-stock score -> own stock, 1 min after the score was ready, hold 60 min | 4 | -68.4 bp | 10 bp | 25% | no backtest at this clock (own-stock score from the SEC stamp + 1 min: +64.9 bp, 58% of 365) |

A verdict needs at least 30 trades per rule; before that the totals are only a record.

## Every event

| date (New York) | who | rule | direction | entry | result, before cost | note |
|---|---|---|---|---|---|---|
| 2026-11-17 | NVDA | FA-3 | buy | 16:26 | -87.9 bp |  |
| 2026-11-17 | NVDA | FA-4 | buy | 16:22 | +118.9 bp |  |
| 2026-11-17 | NVDA | QC-3 | buy | 16:26 | +16.4 bp |  |
| 2026-11-17 | NVDA | CV-1 | not counted |  |  | the live read failed; the score was made after the fact, so no user could have acted on it |
| 2026-11-23 | CRWD | FA-3 | buy | 06:10 | -50.4 bp |  |
| 2026-11-23 | CRWD | FA-4 | no position (score 0) |  |  | own-stock score 0.3 is under 0.7 |
| 2026-11-23 | CRWD | CV-1 | buy | 10:12 | -194.9 bp | seen 14711 s after the source's time; score ready 37 s later |
| 2026-12-02 | MSFT | FA-3 | no position (score 0) |  |  |  |
| 2026-12-02 | MSFT | FA-4 | no position (score 0) |  |  | own-stock score 0.05 is under 0.7 |
| 2026-12-02 | MSFT | CV-1 | buy | 17:44 | -6.9 bp | seen 313 s after the source's time; score ready 3 s later |
| 2026-12-09 | FED | FA-1 | sell | 14:01 | +13.8 bp | score ready 80904 s after the release |
| 2026-12-09 | FED | FA-2 | buy | 15:15 | +18.7 bp | direction = gold's own move from the release to 15:15 |
| 2026-12-09 | AVGO | FA-3 | buy | 16:23 | -4.7 bp |  |
| 2026-12-09 | AVGO | FA-4 | buy | 16:19 | +30.6 bp |  |
| 2026-12-09 | AVGO | QC-3 | buy | 16:23 | -44.8 bp |  |
| 2026-12-09 | AVGO | CV-1 | buy | 12:31 | +22.3 bp | seen 72650 s after the source's time; score ready 15 s later |
| 2026-12-14 | ORCL | FA-3 | buy | 16:10 | -55.2 bp |  |
| 2026-12-14 | ORCL | FA-4 | no position (score 0) |  |  | own-stock score 0.5 is under 0.7 |
| 2026-12-14 | ORCL | QC-3 | buy | 16:10 | +51.5 bp |  |
| 2026-12-14 | ORCL | CV-1 | buy | 16:58 | -94.1 bp | seen 3099 s after the source's time; score ready 17 s later |
