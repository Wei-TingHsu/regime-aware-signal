# The supervisor's report: is every part of the engine alive and on time?

Made 2026-12-28 23:45 Taipei (2026-12-28 10:45 New York) by `python -m src.supervisor report` (TRACK 3.161; role 11 of `docs/ROLES.md`).

**2 problem(s).**

| part | last sign of life | state | note |
|---|---|---|---|
| Listener (Window 1) | 0 minutes ago | OK |  |
|   its newest item of a watched company | 30 minutes ago |  | seen 28 Dec 10:16 New York |
|   its newest item of the market-wide wire | 75 minutes ago |  |  |
|   its newest item of the press file | 38 minutes ago |  |  |
| Gemini watcher (Window 4) | 6 minutes ago | OK |  |
|   its newest question to Gemini | 4 minutes ago |  |  |
|   its newest ANSWER from Gemini | 4 minutes ago |  | 388 of its last 400 questions were answered |
| Daily block (last commit) | 34 hours ago | **LATE** | the block has not run for more than a day; last: quiz answers through the key, all sittings |
| Sell-off check: newest session in its prices | 2026-12-24 | OK |  |
| Seal of the forward records | 5 days ago | **LATE** |  |
| Key FRED_API_KEY in this window |  | set |  |
| Key GEMINI_API_KEY in this window |  | set |  |
| Key SEC_CONTACT in this window |  | set |  |
| Key ANTHROPIC_API_KEY in this window |  | set |  |

## Did the listener run during New York's trading hours? (09:30 to 16:00, the last five weekdays; holidays are not known to this report)

| session | share of the session with the listener running |
|---|---|
| Mon 28 Dec 2026 (still open) | 99% |
| Fri 25 Dec 2026 | 100% |
| Thu 24 Dec 2026 | 100% |
| Wed 23 Dec 2026 | 100% |
| Tue 22 Dec 2026 | 97% |

## Alive but blind: the listener was passing and collected nothing (last 7 days; gaps of 6 hours or more that began on a working day)

| nothing collected from (New York) | to (New York) | hours | share of that time the listener was passing |
|---|---|---|---|
| Thu 24 Dec 11:12 | Sat 26 Dec 04:36 | 41 | 100% |
| Wed 23 Dec 19:05 | Thu 24 Dec 11:10 | 16 | 100% |

## No network: the computer could not find an internet address (last 7 days; written down by the Gemini watcher while it runs)

| from (Taipei) | to (Taipei) | hours |
|---|---|---|
| Thu 24 Dec 08:06 | Fri 25 Dec 00:11 | 16.1 |
| Fri 25 Dec 00:13 | Sat 26 Dec 17:35 | 41.4 |
| Sat 26 Dec 19:37 | Sat 26 Dec 20:07 | 0.5 |
| Sun 27 Dec 10:53 | Sun 27 Dec 11:35 | 0.7 |
| Sun 27 Dec 19:45 | Sun 27 Dec 20:17 | 0.5 |
| Sun 27 Dec 23:19 | Sun 27 Dec 23:49 | 0.5 |
| Mon 28 Dec 11:17 | Mon 28 Dec 22:29 | 11.2 |
| Mon 28 Dec 22:35 | Mon 28 Dec 23:05 | 0.5 |
