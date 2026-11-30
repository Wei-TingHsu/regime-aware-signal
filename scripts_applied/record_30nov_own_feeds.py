"""record_30nov_own_feeds.py -- TRACK 3.151: the probe's result; five own investor feeds connected to the listener. Idempotent."""
from pathlib import Path
t = Path("docs/TRACK.md"); s = t.read_text()
A = """

### 3.151 Probe result: five of the eight slow companies have a usable own feed; connected to the listener (30 Nov 21:15)
**The probe (founder, 30 Nov 20:34; `docs/own_feeds_probe.md`).** USABLE: Intel (`www.intc.com/news-events/press-releases/rss`, 12 items, time of day on all, newest 23 Nov), Amazon (`ir.aboutamazon.com/rss/pressrelease.aspx`, 10 items, newest 29 Oct), Micron (`investors.micron.com/rss/pressrelease.aspx`, newest 19 Nov), NVIDIA (`investor.nvidia.com/rss/pressrelease.aspx`, newest 23 Nov), Alphabet (`abc.xyz/rss/pressrelease.aspx`, newest 28 Oct). No usable feed at the addresses tried: CrowdStrike, SanDisk, TSMC.
**How far ahead of the SEC's stamp the feed's own time is** (results releases found both in the feed and on disk; few releases, so a first look): Intel 8 minutes (1 release), Amazon 18 minutes (middle of 4), Micron 1 minute (1). NVIDIA and Alphabet: no release matched.
**Connected.** The five feeds are added to `src/news_listener.py` as 'investor page' sources, like AMD's and Meta's. On first connection the existing items are memorised and none is scored. A results release now reaches the listener by the company's own feed for 10 of the 14 companies (Meta, Oracle, Broadcom, Microsoft, AMD, Intel, Amazon, Micron, NVIDIA, Alphabet); CrowdStrike, SanDisk, TSMC and SK Hynix still come by the SEC list or a newsroom.
**What is NOT yet known.** The time printed in a feed is the release's own time, not the minute the feed SHOWS the item: a feed can list an item minutes after its printed time. Only the listener's log (published -> seen) on the next results releases, read together with the heartbeat (3.150), will say how fast these feeds really are. Next results: Micron (about 17 Dec) is the first of the newly connected companies.
**Cost.** Each new item of these feeds is read once by the live reader, as every company item is (founder's rule of 20 Nov); about ten items per company in two months in the probe, so a few cents of Anthropic credit a week.
**Priors.** #266 (at least three of the eight have a usable own feed): RIGHT, five. New, #269: on the next results release of a newly connected company the own feed is seen before the SEC list.
"""
if "### 3.151 Probe result: five of the eight" not in s: t.write_text(s.rstrip("\n") + A); print("  TRACK.md: 3.151 added")
else: print("  TRACK.md: 3.151 already there -- skipped")
