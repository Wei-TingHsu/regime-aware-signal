# The supervisor's report: is every part of the engine alive and on time?

Made 2026-12-30 11:40 Taipei (2026-12-29 22:40 New York) by `python -m src.supervisor report` (TRACK 3.161; role 11 of `docs/ROLES.md`).

**No problem found.**

| part | last sign of life | state | note |
|---|---|---|---|
| Listener (Window 1) | 0 minutes ago | OK |  |
|   its newest item of a watched company | 19 minutes ago |  | seen 29 Dec 22:22 New York |
|   its newest item of the market-wide wire | 5 hours ago |  |  |
|   its newest item of the press file | 18 minutes ago |  |  |
| Press index watcher (Window 4, free) | 1 minutes ago | OK |  |
| Gemini (paid) |  |  | switched off on purpose since 29 Dec 2026: every search of a Gemini 4 model is billed at 1.4 cents, so a question costs about 18 cents (TRACK 3.173) |
| Daily block (last commit) | 24 hours ago | OK | seal of the forward records |
| Sell-off check: newest session in its prices | 2026-12-28 | OK |  |
| Seal of the forward records | 24 hours ago | OK |  |
| Key FRED_API_KEY in this window |  | set |  |
| Key GEMINI_API_KEY in this window |  | set |  |
| Key SEC_CONTACT in this window |  | set |  |
| Key ANTHROPIC_API_KEY in this window |  | set |  |

## Did the listener run during New York's trading hours? (09:30 to 16:00, the last five weekdays; holidays are not known to this report)

| session | share of the session with the listener running |
|---|---|
| Tue 29 Dec 2026 | 96% |
| Mon 28 Dec 2026 | 99% |
| Fri 25 Dec 2026 | 100% |
| Thu 24 Dec 2026 | 100% |
| Wed 23 Dec 2026 | 100% |

## Alive but blind: the listener was passing and collected nothing (last 7 days; gaps of 6 hours or more that began on a working day)

| nothing collected from (New York) | to (New York) | hours | share of that time the listener was passing |
|---|---|---|---|
| Thu 24 Dec 11:12 | Sat 26 Dec 04:36 | 41 | 100% |
| Wed 23 Dec 19:05 | Thu 24 Dec 11:10 | 16 | 100% |
| Tue 29 Dec 00:03 | Tue 29 Dec 08:46 | 9 | 100% |

## No network: the computer could not find an internet address (last 7 days; written down by the watcher of Window 4 while it runs)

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
| Tue 29 Dec 12:04 | Tue 29 Dec 12:43 | 0.7 |
| Tue 29 Dec 23:11 | Tue 29 Dec 23:44 | 0.6 |
| Wed 30 Dec 09:31 | Wed 30 Dec 11:22 | 1.9 |
