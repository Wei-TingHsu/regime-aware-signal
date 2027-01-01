# The seal of the forward records

Made by `python -m src.forward_seal seal` (TRACK 3.157; version 2 in TRACK 3.158). One line per seal. Each seal holds the fingerprint of every forward record and of the seal before it; it is pushed to the public repository and stamped with OpenTimestamps (a proof file `.ots` next to the seal). From seal 2 each fingerprint is taken from the file as it stands in the commit the seal names, so anyone can recompute it: `git show <commit>:<path> | shasum -a 256`. The steps for an outside reader are in `docs/HOW_TO_VERIFY.md`.

| seal | made (UTC) | repository state (git commit) | files sealed | files changed since the seal before | new cases | fingerprint of the seal | outside stamp |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-19 11:37 | 4906a824c0 (sealed from the disk, before version 2; 3 files not as in the commit) | 32 | first seal | 2212 already there | `304a7a73912bbb0e` | OpenTimestamps, complete: Bitcoin block 980792 |
| 2 | 2026-12-22 15:23 | 96317e7f04 | 32 | 9 | 65 | `e7d72c06e2658fdd` | OpenTimestamps, complete: Bitcoin block 981196 |
| 3 | 2026-12-23 15:46 | 8732f3ac18 | 36 | 12 | 179 | `d2bf3cb83a3d6d75` | OpenTimestamps, complete: Bitcoin block 981332 |
| 4 | 2026-12-28 16:21 | 9ead5c8544 | 41 | 22 | 118 | `87e06250846a2586` | OpenTimestamps, complete: Bitcoin block 982035 |
| 5 | 2026-12-29 03:40 | 1ad226a1bf | 43 | 14 | 35 | `37e69bd68ca4d1f5` | OpenTimestamps, complete: Bitcoin block 982104 |
| 6 | 2026-12-30 04:27 | cf34451236 | 44 | 12 | 191 | `ee78b6d394207a07` | OpenTimestamps, complete: Bitcoin block 982268 |
| 7 | 2027-01-01 02:16 | 253aa79d58 | 45 | 9 | 145 | `c183c91ee0d9e012` | OpenTimestamps, complete: Bitcoin block 982560 |
| 8 | 2027-01-01 08:57 | 770cfd0b0f | 46 | 8 | 80 | `d42291bad8546cc8` | OpenTimestamps, waiting for its Bitcoin block |

## The sell-off rules, case by case: when was each case first sealed

The entry is the open (09:30 New York) of the entry day; the result is known at the close of the exit day. A case first sealed after its exit is a late record: the rule still counts it (the rule is mechanical and was frozen before), but it is not evidence of a forward call.

| case (rule, stock, day of the fall) | entry | exit | first sealed (UTC) | seal | status |
|---|---|---|---|---|---|
| SS-2a, SNDK, 2026-11-24 | 2026-11-25 | 2026-11-27 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, ORCL, 2026-11-25 | 2026-11-27 | 2026-11-30 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, SNDK, 2026-11-25 | 2026-11-27 | 2026-11-30 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, SNDK, 2026-12-07 | 2026-12-08 | 2026-12-09 | 2026-12-19 11:37 | 1 | there before sealing began (the repository's own history is the only record) |
| SS-2a, MU, 2026-12-18 | 2026-12-21 | 2026-12-22 | 2026-12-19 11:37 | 1 | recorded before the entry |
| SS-2c, MU, 2026-12-18 | 2026-12-21 | 2026-12-23 | 2026-12-19 11:37 | 1 | recorded before the entry |

## What an outsider can and cannot conclude

Can: the rule files did not change after the first seal; each case existed at the time of the seal that first lists it; no sealed record was altered later. Cannot: that no other rule was tried in private. For that, every rule is registered in this public repository before its first case and every result is kept, the nulls too.
