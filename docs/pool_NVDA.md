# The addition and subtraction pool of NVIDIA (NVDA): forward log, first version

Run 2026-12-19 06:25 New York. Method fixed in TRACK 3.155. Each news item enters the moment it is released. Its effect is the market's own measure: NVDA's move from the last close before the item to the first close after it, minus the chip-sector fund SMH over the same days. Sides come from the engine's own-stock score (or, for press stories the listener cannot see, from the direction entered by hand). 'Forward: yes' = the row was written before its effect could be measured. Nothing here is a tested rule or a trade suggestion.

**Highest close ever: 238.86 on 2026-10-06. Last close: 141.22 (-40.9% from the high).** News archive of this pool starts 2026-10-01: older information is not in it.

## SUBTRACTION pool: taken away since the high (7 items; first hours add up to +1.3% against the chip fund over 6 items with minute prices; whole sessions -12.5%)

| released (New York) | item | source | engine's score | FIRST HOUR: stock minus chip fund, % | first hour: stock alone, % | first hour measured from ... to (New York) | session | whole session: stock minus chip fund, % | whole session: stock alone, % | other items that session | forward? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-06 09:27 | The Comprehensive Guide to the Bank of Nvidia | Hunterbrook | -0.30 | +1.73 | -0.88 | 2026-11-06 09:27 to 2026-11-06 10:28 | 2026-11-06 | -0.85 | +2.78 | 0 | no (looked back) |
| 2026-11-17 17:00 | On the results call NVIDIA said its 10-Q would be filed 'in the coming weeks', later than its habit (TechCrunc | spoken on a call; press | by hand | +0.09 | +2.68 | 2026-11-17 17:00 to 2026-11-17 18:01 | 2026-11-18 | -2.77 | -2.89 | 1 | no (looked back) |
| 2026-11-20 08:00 | BREAKING: Congress Releases Confidential Files Detailing Requests by AMD and Nvidia to Export Advanced AI Chip | Hunterbrook | -0.30 | -0.02 | +1.01 | 2026-11-20 08:00 to 2026-11-20 09:01 | 2026-11-20 | -3.41 | -14.01 | 0 | no (looked back) |
| 2026-11-26 12:00 | Report: NVIDIA told partners to pause server shipments to Malaysia, Singapore, Thailand and Indonesia (Wall St | press | by hand | -0.35 | +2.55 | 2026-11-25 19:59 to 2026-11-27 05:00 | 2026-11-27 | -3.37 | +0.80 | 0 | no (looked back) |
| 2026-12-03 21:15 | Report: OpenAI's revenue is about 20% below its internal target (Wall Street Journal) -- news for the whole AI | press | by hand | +1.49 | -3.45 | 2026-12-03 19:59 to 2026-12-04 05:00 | 2026-12-04 | -1.76 | -7.81 | 1 | no (looked back) |
| 2026-12-04 08:00 | NVIDIA's 10-Q was not filed by its due date and no late notice had been seen (press of 4 Dec) | press; nothing was filed | by hand | -1.65 | -2.91 | 2026-12-04 08:00 to 2026-12-04 09:01 | 2026-12-04 | -1.76 | -7.81 | 1 | no (looked back) |
| 2026-12-09 16:39 | 8-K items 5.02 | SEC filings: NVDA | -0.60 | no minute prices yet |  |  | 2026-12-10 | -0.35 | -5.46 | 0 | no (looked back) |

## Added back since the high (5 items; first hours +3.2% against the chip fund over 5 items; whole sessions +11.2%)

| released (New York) | item | source | engine's score | FIRST HOUR: stock minus chip fund, % | first hour: stock alone, % | first hour measured from ... to (New York) | session | whole session: stock minus chip fund, % | whole session: stock alone, % | other items that session | forward? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-17 16:20 | 8-K items 2.02,9.01 | SEC filings: NVDA (rescored) | +0.70 | -0.55 | -0.55 | 2026-11-17 16:20 to 2026-11-17 17:21 | 2026-11-18 | -2.77 | -2.89 | 1 | no (looked back) |
| 2026-11-23 08:57 | 8-K items 5.02,9.01 | SEC filings: NVDA | +0.30 | +4.36 | +7.47 | 2026-11-23 08:57 to 2026-11-23 09:58 | 2026-11-23 | +16.45 | +31.48 | 0 | no (looked back) |
| 2026-11-30 12:00 | NVIDIA and Partners Power Israel’s AI Infrastructure Buildout | NVIDIA newsroom | +0.25 | -0.39 | +0.17 | 2026-11-30 12:00 to 2026-11-30 13:01 | 2026-11-30 | -0.71 | +1.37 | 0 | no (looked back) |
| 2026-12-01 13:00 | NVIDIA and AWS Bring Vera Rubin to General Availability on Amazon EC2, Advancing Agentic and Physical AI | NVIDIA newsroom | +0.40 | -0.70 | -0.31 | 2026-12-01 13:00 to 2026-12-01 14:01 | 2026-12-01 | -1.29 | +2.70 | 0 | no (looked back) |
| 2026-12-01 17:12 | NVIDIA’s Ian Buck: America’s SI Factories Are Being Built at Home, and Headed to Orbit | NVIDIA newsroom | +0.30 | +0.48 | -0.03 | 2026-12-01 17:12 to 2026-12-01 18:13 | 2026-12-02 | -0.50 | -3.00 | 0 | no (looked back) |

## ADDITION pool: up to the high (0 items in the archive)

Nothing in the archive: it starts after the high, or no valued item falls before it.

## In neither pool (54 items)

Items the engine scored under 0.25 in size or did not read (53), and second arrivals of a story already in a pool (1). Listed in `data_provenance/live/pool_NVDA.csv`.

## How to read it, and what it cannot say

- THE FIRST HOUR is the measure to read where it exists: from the last price before the item to one hour after the first minute the stock could be traded (04:00 to 20:00 New York), so two items of one day each get their own window. News released while the market is shut is measured across the gap to the next 04:00 and one hour on.
- A day's move belongs to everything that happened that day. Where 'other items that session' is not 0, the same move stands in several rows and is counted once in the totals; it cannot be split from daily prices.
- For news about the whole AI group the chip fund falls too, so 'stock minus chip fund' is near zero by construction; read 'stock alone' for those.
- The totals add market moves on news days; they are not a valuation and they leave out every day with no recorded item.
- Press stories are entered by hand in `data_provenance/pool/manual_items.csv`, with how well their time is known.
- Sources: the listener's log; Yahoo daily prices (adjusted closes); the hand list. Third-party press: claims unverified.
