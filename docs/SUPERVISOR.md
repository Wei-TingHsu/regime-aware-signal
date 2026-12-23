# The supervisor's report: is every part of the engine alive and on time?

Made 2026-12-23 23:07 Taipei (2026-12-23 10:07 New York) by `python -m src.supervisor report` (TRACK 3.161; role 11 of `docs/ROLES.md`).

**No problem found.**

| part | last sign of life | state | note |
|---|---|---|---|
| Listener (Window 1) | 1 minutes ago | OK |  |
|   its newest item of a watched company | 24 minutes ago |  | seen 23 Dec 09:43 New York |
|   its newest item of the market-wide wire | 23 minutes ago |  |  |
|   its newest item of the press file | 2 minutes ago |  |  |
| Gemini watcher (Window 4) | 1 minutes ago | OK |  |
|   its newest question to Gemini | 7 minutes ago |  |  |
| Daily block (last commit) | 24 hours ago | OK | seal of the forward records |
| Seal of the forward records | 24 hours ago | OK |  |
| Key FRED_API_KEY in this window |  | set |  |
| Key GEMINI_API_KEY in this window |  | set |  |
| Key SEC_CONTACT in this window |  | set |  |
| Key ANTHROPIC_API_KEY in this window |  | set |  |

## Did the listener run during New York's trading hours? (09:30 to 16:00, the last five weekdays; holidays are not known to this report)

| session | share of the session with the listener running |
|---|---|
| Wed 23 Dec 2026 (still open) | 97% |
| Tue 22 Dec 2026 | 97% |
| Mon 21 Dec 2026 | 100% |
| Fri 18 Dec 2026 | 0% |
| Thu 17 Dec 2026 | 0% |

## Alive but blind: the listener was passing and collected nothing (last 7 days; gaps of 6 hours or more that began on a working day)

| nothing collected from (New York) | to (New York) | hours | share of that time the listener was passing |
|---|---|---|---|
| (none found) | | | |
