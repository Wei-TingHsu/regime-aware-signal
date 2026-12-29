# The free press route: the GDELT Project's news index

Written by `python -m src.press_index` (TRACK 3.173). Information only: nothing here is scored, sent to a paid model, or shown on the page. A story is counted by how many different publishers carried a headline with the same words. Times are the index's own (the minute it SAW an article, in steps of 15 minutes), not the minute of publication. Headlines belong to their publishers. Index: the GDELT Project, https://www.gdeltproject.org/.

## How late is the index?

HOW LATE IS THE FREE INDEX? (asked 2026-12-29T03:07:40+00:00 UTC)
| story | true time, New York | the index first saw it | minutes late | first publisher | 2 publishers after, minutes | 3 publishers after, minutes | publishers within 30 / 60 minutes |
|---|---|---|---|---|---|---|---|
| S&P Global cut NVIDIA's credit rating to AA- | 12-22 12:05 | 22 Dec 13:15 | 70 | reflector.com | 1285 |  | 0 / 0 |
| Bloomberg: NVIDIA's revenue-sharing terms for overseas cloud providers | 12-17 13:40 | no answer from the index | | | | | |
| Oracle's results of 14 Dec ('fully funded') | 12-14 16:05 | 14 Dec 22:30 | 385 | aol.com |  |  | 0 / 0 |
| Micron's results of 17 Dec (US$36 billion more for buybacks) | 12-17 16:01 | no answer from the index | | | | | |
| Micron and Wolfspeed: US$600 million collaboration | 12-17 09:05 | NOT FOUND with the words [Micron Wolfspeed] | | | | | |
-> 2 of 5 questions got no answer (the index was busy): run the check again later for those.
-> Found 2 of 5. Minutes late: middle 228, least 70, most 385. The index works in steps of 15 minutes, so under 15 is as fast as it can be.
Read with care: 'minutes late' is the index's own clock in steps of 15 minutes; a story 'not found' can be the words asked, not the index; five stories are a first look.

## The watcher: questions and answers, by New York day (last 10 days)

| day | questions | answered | 'too many requests' | no network | other | answered in % |
|---|---|---|---|---|---|---|
| 2026-12-28 | 10 | 3 | 7 | 0 | 0 | 30% |

