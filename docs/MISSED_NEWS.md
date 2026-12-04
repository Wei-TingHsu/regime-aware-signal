# News the listener missed

Every piece of news that moved (or may have moved) a watched stock or the market and that the listener did not record. Started 28 Nov 2026 (TRACK 3.144).
Rows are added by hand for now. The automatic detector (a search layer that finds what the feeds miss; founder's idea of 20 Nov, TRACK 3.73-3.74) is planned, not built; when built it adds rows here by itself.
A row here is information only. A source named in the last column is read for money only after a test shows that its items move prices (founder's rule, 20 Nov).

| date (New York) | what happened | who published it first | found how | why the listener missed it | what would have caught it |
|---|---|---|---|---|---|
| 2026-11-25, about 11:00 | Shares, gold and the 10-year note turned together in the same half hour after a hawkish PCE release | no cause identified; the 7-year auction result came at 11:33, after the turn | the founder saw it on the chart; `src/reversal_check.py` (TRACK 3.119-3.120) | nothing dated at that minute was in any connected source | unknown; market-wide headlines are collected since 26 Nov (`src/market_wire.py`) |
| 2026-11-26 | Nvidia told manufacturing partners to pause server shipments to Malaysia, Singapore, Thailand and Indonesia | Wall Street Journal (press report; repeated by TechCrunch, Forbes, Semafor). No Nvidia release or SEC filing found | the founder read it; checked 28 Nov with `python -m src.reversal_check engine` | the listener reads company newsrooms, SEC filings, PR Newswire and US-government sources; it has no newspaper source | a licensed news source, or a search layer over news headlines (test SR-3 for media is registered, not run) |
| 2026-12-03, evening | The Wall Street Journal reported that OpenAI ended November about 20% below its internal revenue target (about US$50 billion annualised, flat for two months); AI and chip shares fell worldwide on 4 Dec | Wall Street Journal (press report citing people familiar; relayed by Bloomberg, CNBC, Investing.com and many small sites). Not an announcement by OpenAI | the founder read it; web search of 4 Dec (TRACK 3.152) | no press source in the listener; OpenAI is not a listed company, so the listener drops items about it | a licensed news source, or a fast free relay if `docs/press_race.md` shows one; the detector now asks for OpenAI |

## Found by the detector

Added by `python -m src.missed_news run` (TRACK 3.145). A row = a story about a watched company carried by at least 5 different publishers, with no listener item in the same words within 36 hours. 'First seen' is the time the GDELT Project's index saw the first article (steps of 15 minutes), not the minute of publication. Headlines belong to their publishers; the link goes to the first article. Information for the founder only: not scored, not a signal, not shown on the page. Index: the GDELT Project, https://www.gdeltproject.org/.

| found (New York) | company | headline of the first article | publishers | first seen (New York) | what the listener had | link |
|---|---|---|---|---|---|---|
| 2026-12-04 09:33 | NVDA | Nvidia faces challenges despite Huang return , from congressional scrutiny to lack of successor | 6 (clickondetroit.com, dailygazette.com, goskagit.com, orissapost.com) | 2026-12-04 00:30 | other items only: NVIDIA newsroom: Jensen Huang Joins Agent Safety Panel at; NVIDIA newsroom: ‘What Matters Is Doing It’: US Departmen | [first article](http://www.goskagit.com/news/politics/nvidia-faces-challenges-despite-huangs-return-from-congressional-scrutiny-to-lack-of-successor/article_fad83cfb-8976-5c06-a842-abf0eac3b10a.html) |
