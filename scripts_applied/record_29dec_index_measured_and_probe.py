"""record_29dec_index_measured_and_probe.py -- TRACK 3.174: the free index as measured on 29 Dec (the search refuses most questions; two of five known stories found, late), and the probe of a second free door (plain files) fixed BEFORE its run; priors #321, #322. Safe to run twice."""
from pathlib import Path
t = Path("docs/TRACK.md"); s = t.read_text()
A = """

### 3.174 The free index measured: its search refuses most questions and found two of five stories, late; a second free door (plain files) probed before anything is rebuilt (29 Dec 2026)
**The lateness check (29 Dec 11:07 Taipei, commit 1ad226a1, `docs/press_index.md`).**
| story | true time, New York | the index first saw it | minutes late | note |
|---|---|---|---|---|
| S&P's cut of NVIDIA's rating | 22 Dec 12:05 | 22 Dec 13:15 | 70 | 2 articles matched the words in 30 hours; the first from a small site |
| Bloomberg on NVIDIA's revenue-sharing terms | 17 Dec 13:40 | no answer | | the service was busy |
| Oracle's results | 14 Dec 16:05 | 14 Dec 22:30 | 385 | 2 articles matched |
| Micron's results | 17 Dec 16:01 | no answer | | the service was busy |
| Micron and Wolfspeed | 17 Dec 09:05 | not found | | no article with both words |
Two questions got no answer, so the verdict fixed in 3.173 cannot be given yet. What was found points to NOT FAST ENOUGH: the search by words returns few articles, and late ones. #319 stays open until the two are answered.
**The watcher's first half hour (29 Dec 11:10 to 11:37 Taipei).** 10 questions, 3 answered, 7 'too many requests'. At that rate a name is asked about once in 50 minutes, not once in 15.
**Why.** The search service slows everyone down. Two third-party pages (read 29 Dec 2026; claims unverified) report the same refusal, 'Please limit requests to one every 5 seconds'; one of them got it for two questions 25 seconds apart on 20 Nov 2026. It is not the founder's connection. The press of the past through this service (a question every 30 seconds for hours) would mostly be refused; the founder is told not to wait for it.
**A second free door of the same project (candidate).** The GDELT Article List: one file a minute holding every article the project saw, with the title, the publisher, the link, the language, a one-line description, and for about 30% of the articles the publisher's own time (the project's blog, 6 Dec 2021, read 29 Dec 2026; the files go back to January 2020). These are plain downloads, not the search service, so nothing answers 'too many requests'. Not known: whether the files are still made, how large a day is, how late a story appears.
**The probe, fixed before its run (`python -m src.press_index probe`; free; about 150 downloads; it stops at 150 MB).** A: the files of the last 50 minutes: how many exist, the age of the newest, the megabytes, the English headlines that name a watched company. B: the feed address of the same list. C: the 50 minutes around two stories whose true minute is known (S&P's cut, 22 Dec 12:05 New York; Micron and Wolfspeed, 17 Dec 09:05): the minute of the first file that holds the story. THE FILE ROUTE WORKS = files of today no older than 30 minutes AND one of the two stories in a file within 30 minutes of its true time. If it works, the watcher and the press of the past are rebuilt on the files. If it does not, the free route stays what it is today: a daily list of what the listener missed.
**Priors.** #321: files of today exist (the list is still made). #322: S&P's cut is in a file within 30 minutes of 12:05. #320 (the watcher is answered less than 70% of the time on its first day) stands at 30% after half an hour and is read after a full day. Open: #290, #315, #316, #319.
"""
if "### 3.174 The free index measured" not in s: t.write_text(s.rstrip("\n") + A); print("  TRACK.md: 3.174 added")
else: print("  TRACK.md: 3.174 already there -- skipped")
c = Path("docs/SOURCE_CANDIDATES.md"); x = c.read_text()
row = "| GDELT Article List (one file a minute, and a feed), CANDIDATE 29 Dec 2026 | every article the GDELT Project saw: title, publisher, link, language, a one-line description | `python -m src.press_index probe` (TRACK 3.174): do the files exist today, how large is a day, how late were two known stories | the project's terms: free for commercial use with credit (read 28 Nov 2026); announced 6 Dec 2021 on blog.gdeltproject.org (read 29 Dec 2026); not used yet |"
if "GDELT Article List (one file a minute" not in x: c.write_text(x.rstrip("\n") + "\n" + row + "\n"); print("  SOURCE_CANDIDATES.md: 1 row added")
else: print("  SOURCE_CANDIDATES.md: row already there -- skipped")
so = Path("docs/SOURCES.md"); x = so.read_text()
row = "| apiserpent.com, 'GDELT vs a Google News API', and jentic.com's page on the GDELT DOC 2.0 API, read 29 Dec 2026 | that the index's search service refuses fast questions for everyone ('one every 5 seconds'), not only on the founder's connection, TRACK 3.174 | third parties; claims unverified |"
if "that the index's search service refuses fast questions for everyone" not in x: so.write_text(x.rstrip("\n") + "\n" + row + "\n"); print("  SOURCES.md: 1 row added")
else: print("  SOURCES.md: row already there -- skipped")
p = Path("src/press_index.py"); x = p.read_text() if p.exists() else ""; print("  src/press_index.py: " + ("the version with the probe in place" if "def cmd_probe" in x else "MISSING OR OLD -- unzip again"))
