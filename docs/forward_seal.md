# The seal of the forward records

Made by `python -m src.forward_seal seal` (TRACK 3.157). One line per seal. Each seal holds the fingerprint of every forward record and of the seal before it; it is pushed to the public repository and, where the last column says so, stamped with OpenTimestamps (a proof file `.ots` next to the seal, checkable by anyone at https://opentimestamps.org). `python -m src.forward_seal verify` recomputes everything.

| seal | made (UTC) | repository state (git commit) | files sealed | files changed since the seal before | new cases | fingerprint of the seal | outside stamp |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-19 11:37 | 4906a824c0 (uncommitted changes: 3) | 32 | first seal | 2212 already there | `304a7a73912bbb0e` | OpenTimestamps, waiting for its Bitcoin block |

## The sell-off rules, case by case: when was each case first sealed

A case sealed after its exit is a late record: the rule still counts it (the rule is mechanical and was frozen before), but it is not evidence of a forward call.

| case (rule, stock, day of the fall) | entry | exit | first sealed (UTC) | seal | status |
|---|---|---|---|---|---|
| SS-2a, SNDK, 2026-11-24 | 2026-11-25 | 2026-11-27 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, ORCL, 2026-11-25 | 2026-11-27 | 2026-11-30 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, SNDK, 2026-11-25 | 2026-11-27 | 2026-11-30 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, SNDK, 2026-12-07 | 2026-12-08 | 2026-12-09 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, MU, 2026-12-18 |  |  | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2c, MU, 2026-12-18 |  |  | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |

## What an outsider can and cannot conclude

Can: the rule files did not change after the first seal; each case existed at the time of the seal that first lists it; no sealed record was altered later. Cannot: that no other rule was tried in private. For that, every rule is registered in this public repository before its first case and every result is kept, the nulls too.
