"""press_index.py -- the FREE press route (TRACK 3.173, 29 Dec 2026). The founder: 'Free routes news index can be built'.

Why: the lists from Gemini cost about 18 cents each (Google bills every search of a Gemini 4 model; the bill of 29 Dec), and the listener reads
company releases and filings, not the press. The GDELT Project's news index reads news sites all over the world, lists every article's headline,
publisher, link and the time IT saw the article (in steps of 15 minutes), and is free 'for any academic, commercial, or governmental use', with credit.
The daily detector (src.missed_news) already asks it once a day. This file asks it all day, and can also ask it about the past.

    python -m src.press_index check      # free, 5 to 30 minutes: HOW LATE IS THE INDEX? Five stories whose true minute is known; one table
    python -m src.press_index watch      # free, runs until Ctrl+C (Window 4): reads the index's plain files as they come out (every 15 minutes); a line when a story reaches 2, 3, 5 publishers
    python -m src.press_index history --days 10   # free: downloads the files of the last 10 days (about 103 MB a day; nothing of it stays on the disk but the headlines that name a watched company) and builds the stories of every pool share for every session
    python -m src.press_index report     # free, at once: what the watcher did (answers and refusals, stories a day, delays) -> docs/press_index.md
    python -m src.press_index probe      # free, 2 to 5 minutes (TRACK 3.174): a SECOND door of the same project, plain files in place of the search service that refuses
                                         # most questions: do the files exist today, how big is a day, and at which minute did they hold two stories whose true minute is known?

What it is NOT (yet): a signal. Nothing is scored, nothing goes to a paid model, nothing is on the page. A story is news only by count: how many
different publishers carried a headline with the same words. Whether 2, 3 or 5 publishers is the right number is a variable to be tested on the record.
Limits: the index gives the time it SAW an article, not the minute of publication; English only; paid sites are often missing or late; grouping is by words.
Headlines belong to their publishers. Index: the GDELT Project, https://www.gdeltproject.org/.

The watcher also keeps the two duties the Gemini watcher had in Window 4: it writes down when this computer has no network, and it puts a notice on
the screen when the listener is off during New York's trading day.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, random, re, socket, statistics, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); TPE = ZoneInfo("Asia/Taipei"); P = Path("data_provenance/press_index"); RAW = P / "raw"; STORIES = P / "stories.jsonl"; PASSES = P / "passes.csv"; BEAT = P / "beat.json"
HIST = P / "history_stories.jsonl"; HDONE = P / "history_done.jsonl"; CHECKF = P / "check.jsonl"; DOC = Path("docs/press_index.md"); NET = Path("data_provenance/gemini/network.csv"); HOST = "api.gdeltproject.org"
EXTRA = {"AAPL": ["Apple"], "CSCO": ["Cisco"], "EMR": ["Emerson Electric"], "GE": ["GE Aerospace", "General Electric"], "IBM": ["International Business Machines", "IBM"], "QCOM": ["Qualcomm"], "TXN": ["Texas Instruments"]}      # the pool shares the daily detector does not ask about
GROUPS = [["NVDA", "OPENAI", "ANTHROPIC"], ["AMD", "MU", "INTC", "AVGO", "QCOM", "TXN"], ["SNDK", "SKHY", "ORCL", "TSM", "CRWD", "CSCO"], ["GOOG", "META", "AAPL"], ["AMZN", "MSFT", "IBM", "GE", "EMR"]]      # one question a group; the much-written-about names apart (a question returns at most 250 articles)
STEP = 60; LOOK_H = 2; LEVELS = (2, 3, 5); KEEP_H = 36; HPAUSE = 30.0; SEED = 20261229      # the watcher looks once a minute; the files come out every 15 minutes
TRY_AGES = (2, 5, 10, 20); FDAYS = P / "files_days.jsonl"; FDONE = P / "files_done.json"; DAY_MB = 103      # a minute's file is asked for when it is 2, 5, 10 and 20 minutes old, then left; a day of files: about 103 MB (the middle of the first 10 whole days, 78 to 131; the 156 of 29 Dec came from 46 minutes of one busy hour)
RANGE = "https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=artlist&maxrecords=250&startdatetime={a}&enddatetime={b}&sort=dateasc&format=json"
# stories whose TRUE minute is known from another source (the quiz key of 27 Dec, TRACK 3.169): label, words asked (a second try if the first finds nothing), true time New York
KNOWN = [("S&P Global cut NVIDIA's credit rating to AA-", ['Nvidia "credit rating"', "Nvidia rating downgrade"], "2026-12-22 12:05"),
         ("Bloomberg: NVIDIA's revenue-sharing terms for overseas cloud providers", ['Nvidia "cloud providers" revenue', "Nvidia revenue sharing servers"], "2026-12-17 13:40"),
         ("Oracle's results of 14 Dec ('fully funded')", ['Oracle "fully funded"', 'Oracle "free cash flow"'], "2026-12-14 16:05"),
         ("Micron's results of 17 Dec (US$36 billion more for buybacks)", ['Micron "36 billion"', "Micron results repurchase"], "2026-12-17 16:01"),
         ("Micron and Wolfspeed: US$600 million collaboration", ["Micron Wolfspeed"], "2026-12-17 09:05")]


GAL = "https://data.gdeltproject.org/gdeltv3/gal/{t}.gal.json.gz"; GALRSS = "https://data.gdeltproject.org/gdeltv3/gal/feed.rss"; PROBEF = P / "probe.jsonl"; PROBE_CAP = 150_000_000      # the GDELT Article List: one file a minute (announced on the project's blog, 6 Dec 2021; read 29 Dec 2026)
PROBE_KNOWN = [("S&P Global cut NVIDIA's credit rating to AA-", "2026-12-22 12:05", "NVDA", ["rating", "s&p", "aa-", "downgrad"]), ("Micron and Wolfspeed: US$600 million collaboration", "2026-12-17 09:05", "MU", ["wolfspeed"])]


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try: out.append(json.loads(ln))
            except Exception: pass
    return out


def _add(p: Path, row: dict):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")


def names() -> dict:
    from src import missed_news as M
    return {**M.ASK, **EXTRA}


def _phrase(nm: list) -> str:
    q = [n for n in nm if len(n) >= 5]; return "(" + " OR ".join('"%s"' % n for n in q) + ")" if len(q) > 1 else '"%s"' % q[0]      # the index refuses phrases under 5 letters


def _range(query: str, a, b) -> list:
    """the articles the index saw between two moments, oldest first (at most 250)"""
    from src import missed_news as M
    u = lambda t: t.astimezone(timezone.utc).strftime("%Y%m%d%H%M%S"); return M._get(RANGE.format(q=urllib.parse.quote(query + " sourcelang:english"), a=u(a), b=u(b)))


def _named(title: str, nm: list) -> bool:
    return any(re.search(rf"(?<![A-Za-z0-9]){re.escape(n)}(?![A-Za-z0-9])", title, re.I if len(n) >= 6 else 0) for n in nm)      # the headline itself must name the company (the rule of src.missed_news)


TWO = {"co.uk", "org.uk", "ac.uk", "gov.uk", "com.au", "net.au", "org.au", "co.nz", "co.in", "net.in", "org.in", "com.pk", "com.sg", "com.my", "com.hk", "com.tw", "com.cn", "co.jp", "co.kr", "co.za", "com.br", "com.mx", "com.ph", "com.ng", "co.id", "com.tr", "com.bd", "com.np", "co.ke", "com.gh", "com.eg", "com.sa", "co.il", "com.ua", "com.vn", "co.th"}
def _pub(domain: str) -> str:
    """the publisher of an article: its site without sub-sites ('radionow1057.iheart.com' and 'eagle929online.iheart.com' are one publisher, iheart.com; found on 30 Dec: one how-to article counted as 223 publishers)"""
    d = str(domain).lower().strip("."); L = d.split(".")
    if len(L) <= 2: return d
    return ".".join(L[-3:]) if ".".join(L[-2:]) in TWO else ".".join(L[-2:])


FILE_MINUTES = (0, 1, 2, 3, 4, 5, 6)      # the files come out in the minutes 1, 2 and 3 after each quarter hour (every file of the probe and of the watcher's first night); asked for: 0 to 6
def _file_minutes() -> tuple:
    """which minutes after a quarter hour are asked for. Checked against the days already on this computer (downloaded with EVERY minute asked): if a single headline there came in a minute outside 0 to 6, every minute is asked, as before"""
    mm = Counter()
    for f in sorted(RAW.glob("files_*.jsonl")):
        for r in _jl(f):
            try: mm[int(str(r.get("when", ""))[14:16]) % 15] += 1
            except ValueError: pass
    _file_minutes.seen = mm
    return FILE_MINUTES if mm and not any(k not in FILE_MINUTES for k in mm) else tuple(range(15))
def _clean(title: str) -> str:
    """the headline without the outlet's name at its end ('... | The Motley Fool', '... - Daily Star')"""
    t = " ".join(str(title).split()); m = re.match(r"^(.{25,}?)\s[|\u2013\u2014-]\s[^|\u2013\u2014-]{2,40}$", t); return m.group(1) if m else t


def _named_rows(rows: list, NM: dict) -> list:
    """of one file's lines: the English ones whose headline names a watched company"""
    out = []
    for r in rows:
        if not _eng(r): continue
        ti = _clean(r.get("title", ""))
        if len(ti) < 15: continue
        hit = [tk for tk, nm in NM.items() if _named(ti, nm)]
        if not hit: continue
        url = str(r.get("url", "")); dom = str(r.get("domain") or urllib.parse.urlparse(url).netloc).lower()
        out.append(dict(title=ti, domain=_pub(dom), url=url, pub=str(r.get("date", ""))[:19], tk=hit))
    return out


def levels(arts: list) -> tuple:
    """the moment the index saw the 1st, 2nd, 3rd and 5th different publisher of a story"""
    seen = []; out = {}
    for a in sorted(arts, key=lambda x: x["when"]):
        if a["domain"] not in seen:
            seen.append(a["domain"])
            if len(seen) in (1,) + LEVELS: out[len(seen)] = a["when"]
    return out, seen


# ---------------------------------------------------------------- check: how late is the index?
def cmd_check():
    from src import missed_news as M
    print(f"HOW LATE IS THE FREE INDEX? {len(KNOWN)} stories whose true minute is known. One question a story (two when the first words find nothing), {int(M.PAUSE)} seconds apart; it waits when the index says 'too many requests'. Free. 5 to 30 minutes. Safe to stop with Ctrl+C.", flush=True)
    R = []
    for i, (label, words, true) in enumerate(KNOWN):
        t = datetime.fromisoformat(true).replace(tzinfo=NY); A = None; used = ""
        for w in words:
            if i or used: time.sleep(M.PAUSE)
            A = M._patient(lambda: _range(w, t - timedelta(hours=6), t + timedelta(hours=24)), label[:40]); used = w
            if A is None or [x for x in A if x["when"] >= t - timedelta(minutes=5)]: break
        if A is None: R.append(dict(label=label, true=true, words=used, answered=False)); print(f"  {label[:60]}: no answer from the index", flush=True); continue
        after = sorted([x for x in A if x["when"] >= t - timedelta(minutes=5)], key=lambda x: x["when"]); before = len(A) - len(after); lv, pubs = levels(after)
        row = dict(label=label, true=true, words=used, answered=True, articles=len(A), before=before, found=bool(after), first=after[0]["when"].isoformat() if after else None, first_pub=after[0]["domain"] if after else "", first_head=after[0]["title"][:120] if after else "",
                   delay=(after[0]["when"] - t).total_seconds() / 60.0 if after else None, pubs30=len({x["domain"] for x in after if x["when"] <= t + timedelta(minutes=30)}), pubs60=len({x["domain"] for x in after if x["when"] <= t + timedelta(minutes=60)}),
                   d2=(lv[2] - t).total_seconds() / 60.0 if 2 in lv else None, d3=(lv[3] - t).total_seconds() / 60.0 if 3 in lv else None, capped=len(A) >= 250)
        R.append(row); print(f"  {label[:60]}: " + (f"first seen {after[0]['when'].astimezone(NY):%H:%M} New York by {after[0]['domain']}, {row['delay']:.0f} minutes after the true {t:%H:%M}" if after else f"NOT FOUND with these words ({len(A)} articles, all before the true time)"), flush=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for r in R: _add(CHECKF, dict(run=stamp, **r))
    for ln in check_text(R, stamp): print(ln)
    write_doc(); print(f"-> {DOC}")


def check_text(R: list, stamp: str) -> list:
    f = lambda v: "" if v is None else f"{v:.0f}"; L = ["", f"HOW LATE IS THE FREE INDEX? (asked {stamp} UTC)", "| story | true time, New York | the index first saw it | minutes late | first publisher | 2 publishers after, minutes | 3 publishers after, minutes | publishers within 30 / 60 minutes |", "|---|---|---|---|---|---|---|---|"]
    for r in R:
        if not r.get("answered"): L.append(f"| {r['label']} | {r['true'][5:]} | no answer from the index | | | | | |"); continue
        if not r.get("found"): L.append(f"| {r['label']} | {r['true'][5:]} | NOT FOUND with the words [{r['words']}] | | | | | |"); continue
        L.append(f"| {r['label']} | {r['true'][5:]} | {datetime.fromisoformat(r['first']).astimezone(NY):%d %b %H:%M} | {f(r['delay'])} | {r['first_pub']} | {f(r['d2'])} | {f(r['d3'])} | {r['pubs30']} / {r['pubs60']} |")
    D = [r["delay"] for r in R if r.get("found")]; n = len(D); ans = sum(1 for r in R if r.get("answered"))
    if ans < len(R): L.append(f"-> {len(R) - ans} of {len(R)} questions got no answer (the index was busy): run the check again later for those.")
    if n: L.append(f"-> Found {n} of {len(R)}. Minutes late: middle {statistics.median(D):.0f}, least {min(D):.0f}, most {max(D):.0f}. The index works in steps of 15 minutes, so under 15 is as fast as it can be.")
    if n >= 4 and statistics.median(D) <= 30: L.append("-> FAST ENOUGH FOR A TRADER INSIDE THE DAY by the limit set before the run (4 of 5 found, middle delay 30 minutes or less). The watcher's stories are worth testing against prices.")
    elif ans == len(R): L.append("-> NOT FAST ENOUGH FOR A TRADER INSIDE THE DAY by the limit set before the run (4 of 5 found AND a middle delay of 30 minutes or less). The index is then a route for the list before the open and for finding what the listener missed, not for the minutes after a story.")
    L.append("Read with care: 'minutes late' is the index's own clock in steps of 15 minutes; a story 'not found' can be the words asked, not the index; five stories are a first look.")
    return L


# ---------------------------------------------------------------- watch: the live route
def _join(S: list, tk: str, a: dict, nm: list):
    """put one article into the stories of a company; -> (story, the publisher count it has just reached, or 0)"""
    from src import missed_news as M
    w = M._words(a["title"], nm)
    if len(w) < 3: return None, 0
    best = None; bs = 0.0
    for s in S:
        k = len(w & s["words"]); sh = k / len(w)
        if k >= 2 and sh >= M.SHARE and sh > bs: best, bs = s, sh
    if best is None:
        best = dict(tk=tk, words=set(w), core=set(w), head=a["title"][:160], url=a["url"], first=a["when"], domains=[], key=tk + "|" + hashlib.md5(" ".join(sorted(w)).encode()).hexdigest()[:12]); S.append(best)
    else: best["words"] |= w
    if a["domain"] in best["domains"]: return best, 0
    best["domains"].append(a["domain"]); return best, len(best["domains"])


def cmd_watch(step: int):
    """THE WATCHER ON THE FILES (TRACK 3.175). Every minute it asks for the files of the last 30 minutes it does not hold yet; a file is asked for when it is 2, 5, 10 and 20 minutes old. Nothing can answer 'too many requests': these are plain downloads"""
    NM = names(); RAW.mkdir(parents=True, exist_ok=True); C = {tk: [] for tk in NM}; seen = set(); ann = {(r.get("key"), r.get("level")) for r in _jl(STORIES)[-5000:]}; cut = datetime.now(timezone.utc) - timedelta(hours=KEEP_H)
    for f in sorted(RAW.glob("live_*.jsonl"))[-3:]:      # what was collected before a restart: the same story is not announced twice
        for r in _jl(f):
            seen.add(r.get("url")); t = datetime.fromisoformat(r["when"])
            if t >= cut:
                for tk in r.get("tk", []):
                    if tk in C: _join(C[tk], tk, dict(title=r["title"], domain=_pub(r["domain"]), url=r["url"], when=t), NM[tk])
    try: done = set(json.loads(FDONE.read_text()))
    except Exception: done = set()
    if not PASSES.exists(): PASSES.write_text("at_utc,group,answered,articles,new,note\n")
    try: beat0 = datetime.fromisoformat(json.loads(BEAT.read_text())["last"])      # when the watcher last looked before this start: the files since then are fetched first, so that a stop loses nothing (up to 24 hours)
    except Exception: beat0 = None
    print(f"Press index watcher on the files (free): {len(NM)} names. It looks once every {step} seconds; the index puts out new files every 15 minutes, about {DAY_MB} MB a day. A line appears when a story reaches {', '.join(map(str, LEVELS))} different publishers. "
          f"It also writes down when there is no network and warns when the listener is off. Nothing is paid. Stop with Ctrl+C.", flush=True)
    i = 0; mem = {}; last_alarm = 0.0; tried = {}; last_row = 0.0; mb = 0.0; last_good = beat0; FM = _file_minutes()
    print("   " + ("It asks only for the minutes 0 to 6 after each quarter hour: every file of the days on this computer came in those minutes." if len(FM) < 15 else "It asks for every minute (the days on this computer do not yet show that the files keep to fixed minutes)."), flush=True)
    try:
        while True:
            t0 = time.time(); now = datetime.now(timezone.utc); nowm = now.replace(second=0, microsecond=0); i += 1; cold = i == 1; top = {}; nfiles = 0; nart = 0; n_new = 0; errs = 0; note = ""
            try: socket.getaddrinfo("data.gdeltproject.org", 443); up = "up"
            except Exception: up = "down"
            if mem.get("net") != up:
                mem["net"] = up; NET.parent.mkdir(parents=True, exist_ok=True)
                with NET.open("a") as f: f.write(f"{now.isoformat(timespec='seconds')},{up}\n")
                if up == "down": print(f"  {now.astimezone(NY):%H:%M} New York: NO NETWORK (this computer cannot find an internet address); written down", flush=True)
                elif i > 1: print(f"  {now.astimezone(NY):%H:%M} New York: the network is back", flush=True)
            if up == "up":
                back = 30 if last_good is None else int(min(1440, max(30, (now - last_good).total_seconds() / 60 + 25)))      # after a time without network: back to the last good pass, so that no batch is lost (found on 30 Dec: about five batches lost in an outage of 1.9 hours)
                if back > 30: print(f"  {now.astimezone(NY):%H:%M} New York: catching up: the files of the last {back / 60:.1f} hours that this computer does not hold yet (about {back / 1440 * DAY_MB:.0f} MB, free)", flush=True)
                for age in range(back, 0, -1):      # oldest first, so that a story's publishers are counted in the order the index saw them
                    t = nowm - timedelta(minutes=age); key = t.strftime("%Y%m%d%H%M"); n = tried.get(key, 0)
                    if t.minute % 15 not in FM or key in done or n >= len(TRY_AGES) or (age < TRY_AGES[min(n, len(TRY_AGES) - 1)] and not cold and age <= 30): continue
                    st, rows, nb = _galfile(t)
                    if st.startswith("error"):
                        errs += 1; note = st
                        if errs >= 3: break
                        continue
                    tried[key] = n + 1
                    if st != "ok": continue
                    done.add(key); nfiles += 1; nart += len(rows); mb += nb / 1e6
                    for a in _named_rows(rows, NM):
                        if a["url"] in seen: continue
                        seen.add(a["url"]); n_new += 1; _add(RAW / f"live_{now.astimezone(NY):%Y-%m-%d}.jsonl", dict(got=now.isoformat(timespec="seconds"), when=t.isoformat(), pub=a["pub"], domain=a["domain"], title=a["title"], url=a["url"], tk=a["tk"]))
                        for tk in a["tk"]:
                            s, lvl = _join(C[tk], tk, dict(title=a["title"], domain=a["domain"], url=a["url"], when=t), NM[tk])
                            if s is None or lvl not in LEVELS or (s["key"], lvl) in ann: continue
                            ann.add((s["key"], lvl)); _add(STORIES, dict(at=now.isoformat(timespec="seconds"), ny=f"{now.astimezone(NY):%Y-%m-%d %H:%M}", tk=tk, level=lvl, key=s["key"], head=s["head"], first_seen=s["first"].isoformat(), seen_now=t.isoformat(), domains=s["domains"][:5], url=s["url"], cold=cold or age > 30, src="files"))      # cold: seen late (first round after a start, or a file older than 30 minutes fetched after a time without network)
                            top[s["key"]] = (lvl, tk, s)
                if errs < 3: last_good = now
                for lvl, tk, s in top.values(): print(f"  {now.astimezone(NY):%H:%M} New York | {tk} | {lvl} publishers | the index first saw it {s['first'].astimezone(NY):%d %b %H:%M} | {s['head'][:110]}", flush=True)      # one line a story a pass: the highest count reached
            else: note = "no network"
            if nfiles or errs or (up == "down" and mem.get("row_down") != True) or time.time() - last_row > 900:      # a row when something happened (one when an outage begins), and one every 15 minutes
                last_row = time.time(); mem["row_down"] = up == "down"; what = (f"{nfiles} files" if nfiles else "") + ((" " + note) if note else "")
                with PASSES.open("a") as f: f.write(f"{now.isoformat(timespec='seconds')},files,{0 if (errs or up == 'down') else 1},{nart},{n_new},{what.strip()}\n")
            try: BEAT.write_text(json.dumps({"last": now.isoformat()})); FDONE.write_text(json.dumps(sorted(done)[-400:]))
            except Exception: pass
            if nfiles: print(f"  {now.astimezone(NY):%H:%M} New York: {nfiles} new file{'s' if nfiles > 1 else ''}, {nart:,} articles, {n_new} new headlines that name a watched company" + (" (first round after the start)" if cold else ""), flush=True)
            elif i % max(1, 3600 // step) == 0: print(f"  {now.astimezone(NY):%H:%M} New York: alive; no new file in this minute; {mb:.0f} MB downloaded since the start", flush=True)
            if time.time() - last_alarm > 1800:
                last_alarm = time.time()
                try:
                    from src import supervisor as SV, gemini_watch as W
                    for line in SV.alarm(): print("  ALARM: " + line, flush=True); W._notify(line)
                except Exception: pass
            old = now - timedelta(hours=KEEP_H); lim = (nowm - timedelta(minutes=45)).strftime("%Y%m%d%H%M"); lim6 = (nowm - timedelta(hours=6)).strftime("%Y%m%d%H%M")
            for tk in C: C[tk] = [s for s in C[tk] if s["first"] >= old]
            tried = {k: v for k, v in tried.items() if k >= lim}; done = {k for k in done if k >= (nowm - timedelta(hours=26)).strftime("%Y%m%d%H%M")}
            if len(seen) > 300000: seen = set(list(seen)[-150000:])
            time.sleep(max(1.0, step - (time.time() - t0)))
    except KeyboardInterrupt: print("\nstopped.")


# ---------------------------------------------------------------- history: the press of the past sessions
def _day_minute(t):
    """one minute's file, reduced at once to what is kept (a whole day of lines would not fit in memory)"""
    if _day_minute.stop: return t, "error stopped", 0, 0, 0, []
    st, rows, nb = _galfile(t)
    if st.startswith("error"):
        _day_minute.errs += 1
        if _day_minute.errs >= 40: _day_minute.stop = True      # the host does not answer: the rest of the day is not hammered
    return t, st, nb, len(rows), sum(1 for r in rows if _eng(r)), (_named_rows(rows, _day_minute.NM) if st == "ok" else [])


def cmd_history(days: int, workers: int):
    """THE PRESS OF THE PAST FROM THE FILES (TRACK 3.175). For each of the last `days` days (UTC): every minute's file is asked for (most minutes have none), and the English headlines that name a watched company are kept on this computer. Then the stories of every pool share and session are built"""
    from concurrent.futures import ThreadPoolExecutor
    NM = names(); _day_minute.NM = NM; RAW.mkdir(parents=True, exist_ok=True); today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0); have = {r["day"] for r in _jl(FDAYS) if r.get("complete")}
    want = [today - timedelta(days=k) for k in range(1, days + 1)]; todo = [d for d in want if f"{d:%Y-%m-%d}" not in have]
    FM = _file_minutes(); sm = _file_minutes.seen
    print(f"THE PRESS OF THE PAST, from the index's plain files: the last {days} days, {len(want) - len(todo)} on this computer, {len(todo)} to download, the newest first. Free. About {DAY_MB} MB a day (measured on 10 whole days), so about {len(todo) * DAY_MB / 1000:.1f} GB now; nothing of it stays on the disk but the headlines that name a watched company. "
          f"The time left is printed after the first day (not measured before). It goes on where it stopped; safe to stop with Ctrl+C.", flush=True)
    print("   Minute after the quarter hour in which the files of the days on this computer came: " + (", ".join(f"{k}: {v:,}" for k, v in sorted(sm.items())) or "no day on this computer yet") + ". -> " + (f"only the minutes 0 to 6 are asked for ({len(FM) * 96} requests a day, not 1,440), {workers} at a time." if len(FM) < 15 else f"every minute is asked for, {workers} at a time."), flush=True)
    t00 = time.time()
    try:
        for k, d in enumerate(todo, 1):
            t0 = time.time(); mins = [d + timedelta(minutes=m) for m in range(1440) if m % 15 in FM]; _day_minute.errs = 0; _day_minute.stop = False
            with ThreadPoolExecutor(max_workers=workers) as ex: R = list(ex.map(_day_minute, mins))
            bad = [r[0] for r in R if r[1].startswith("error")]; why = Counter(r[1] for r in R if r[1].startswith("error") and r[1] != "error stopped").most_common(1)
            if bad and not _day_minute.stop: time.sleep(5); _day_minute.errs = 0; R = [r for r in R if not r[1].startswith("error")] + [_day_minute(t) for t in bad]      # a second, slow try for what failed
            bad = [r for r in R if r[1].startswith("error")]; ok = [r for r in R if r[1] == "ok"]; rows = sorted(((r[0], a) for r in ok for a in r[5]), key=lambda x: x[0])
            if _day_minute.stop or (bad and not ok):
                print(f"  {k} of {len(todo)}: {d:%d %b}: STOPPED. The file host did not answer ({why[0][0] if why else 'error'}; {len(bad)} of {len(mins)} minutes). Nothing of this day is kept. Check the network (is Window 4 still printing new files?), wait some minutes, and run the same command again; it goes on where it stopped.", flush=True); break
            with (RAW / f"files_{d:%Y-%m-%d}.jsonl").open("w", encoding="utf-8") as f:
                for t, a in rows: f.write(json.dumps(dict(when=t.isoformat(), pub=a["pub"], domain=a["domain"], title=a["title"], url=a["url"], tk=a["tk"]), ensure_ascii=False) + "\n")
            _add(FDAYS, dict(day=f"{d:%Y-%m-%d}", at=datetime.now(timezone.utc).isoformat(timespec="seconds"), files=len(ok), mb=round(sum(r[2] for r in ok) / 1e6, 1), articles=sum(r[3] for r in ok), english=sum(r[4] for r in ok), named=len(rows), errors=len(bad), complete=not bad and len(ok) > 0))
            print(f"  {k} of {len(todo)}: {d:%d %b}: {len(ok)} files, {sum(r[2] for r in ok) / 1e6:.0f} MB, {sum(r[3] for r in ok):,} articles, {len(rows):,} English headlines name a watched company" + (f"; {len(bad)} minutes FAILED ({why[0][0] if why else 'error'}; the day is asked again at the next run)" if bad else "") + ("; NO FILE AT ALL for this day" if not ok else "")
                  + f"; {time.time() - t0:.0f} seconds; about {(len(todo) - k) * (time.time() - t00) / k / 60:.0f} minutes left", flush=True)
    except KeyboardInterrupt: print("\nstopped; run the same command again to go on.")
    build_stories()


def build_stories():
    """from the headlines on this computer: the stories of every pool share for every session with stored minute prices, with the minute the index saw the 1st, 2nd, 3rd and 5th publisher"""
    from src import missed_news as M, news_backtest as B, gemini_watch as W
    NM = names(); days = {r["day"] for r in _jl(FDAYS) if r.get("complete")}; A = {tk: [] for tk in W.POOL}; seen = set(); mm = Counter()
    for f in sorted(RAW.glob("files_*.jsonl")):
        if f.stem[6:] not in days: continue
        for r in _jl(f):
            if r["url"] in seen: continue
            seen.add(r["url"])
            for tk in r.get("tk", []):
                if tk in A: A[tk].append(dict(title=r["title"], domain=_pub(r["domain"]), url=r["url"], when=datetime.fromisoformat(r["when"])))
            mm[datetime.fromisoformat(r["when"]).minute % 15] += 1
    odd = sum(v for k, v in mm.items() if k not in FILE_MINUTES)
    print(f"Building the stories: {len(days)} whole days of files on this computer, {len(seen):,} headlines. Minute after the quarter hour in which the files came: " + ", ".join(f"{k}: {v:,}" for k, v in sorted(mm.items())) + (f". NOTE: {odd:,} headlines came in minutes outside 0 to 6; tell Claude." if odd else ".") + " Listing the sessions (free; Yahoo) ...", flush=True); H = []; D = []
    for tk in W.POOL:
        for d, a, b in B._windows(tk):
            ta = datetime.fromisoformat(a).replace(tzinfo=NY); tb = datetime.fromisoformat(b).replace(tzinfo=NY); u = ta.astimezone(timezone.utc); need = set()
            while u.date() <= tb.astimezone(timezone.utc).date(): need.add(f"{u:%Y-%m-%d}"); u += timedelta(days=1)
            if not need <= days: continue      # a session counts only when every day of its window is on this computer
            L = [x for x in A[tk] if ta <= x["when"] < tb]; S = M.stories(L, NM[tk]); n2 = 0
            for s in S:
                lv, pubs = levels(s["arts"])
                if len(pubs) < 2: continue
                n2 += 1; first = min(s["arts"], key=lambda x: x["when"]); iso = lambda k: lv[k].isoformat() if k in lv else None
                H.append(dict(tk=tk, day=d, head=first["title"][:160], url=first["url"], n_pub=len(pubs), n_art=len(s["arts"]), t1=iso(1), t2=iso(2), t3=iso(3), t5=iso(5), domains=pubs[:5], src="files", v=2))      # v 2: sub-sites of one site are one publisher
            D.append(dict(tk=tk, day=d, start=a, end=b, articles=len(L), named=len(L), stories=len(S), stories2=n2, whole=True, src="files"))
    P.mkdir(parents=True, exist_ok=True)
    for f, X in ((HIST, H), (HDONE, D)): f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in X), encoding="utf-8")
    n3 = sum(1 for r in H if r["n_pub"] >= 3); print(f"{len(D)} share-days covered; {sum(r['articles'] for r in D):,} headlines; {len(H):,} stories with 2 or more publishers, {n3:,} with 3 or more. -> {HIST} (the stories), {RAW} (every headline; kept on this computer only)")


# ---------------------------------------------------------------- probe: the files, a second free door
def _galfile(t):
    """one minute's file of the article list -> (state, rows, bytes). state: ok / none (no file for that minute) / error ..."""
    from src import news_listener as N
    url = GAL.format(t=t.astimezone(timezone.utc).strftime("%Y%m%d%H%M00"))
    try: body = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": N.UA, "Accept": "*/*"}), timeout=60).read(40_000_000)
    except urllib.error.HTTPError as e: return ("none" if e.code in (403, 404) else f"error {e.code}"), [], 0
    except Exception as e: return f"error {type(e).__name__}", [], 0
    try: text = gzip.decompress(body).decode("utf-8", "replace")
    except Exception: text = body.decode("utf-8", "replace")
    rows = []
    for ln in text.splitlines():
        try: r = json.loads(ln)
        except Exception: continue
        if isinstance(r, dict): rows.append(r)
    return "ok", rows, len(body)


def _eng(r: dict) -> bool: return str(r.get("lang", "")).strip().lower() in ("en", "eng", "english")


def cmd_probe():
    from src import news_listener as N
    NM = names(); now = datetime.now(timezone.utc).replace(second=0, microsecond=0); stamp = now.isoformat(timespec="minutes"); got = 0; L = []
    def Pn(x=""): print(x, flush=True); L.append(x)
    def scan(a, n, label):
        nonlocal got
        out = []; print(f"  {label}: trying {n} minutes ...", flush=True)
        for k in range(n):
            if got > PROBE_CAP: print("  STOPPED: 150 MB downloaded; the probe goes no further."); break
            t = a + timedelta(minutes=k); st, rows, nb = _galfile(t); got += nb; en = [r for r in rows if _eng(r)]; nm = [r for r in en if any(_named(str(r.get("title", "")), v) for v in NM.values())]
            _add(PROBEF, dict(run=stamp, part=label, minute=t.isoformat(timespec="minutes"), state=st, bytes=nb, articles=len(rows), english=len(en), named=len(nm)))
            if st == "ok": out.append((t, rows, nb))
            elif st.startswith("error"): print(f"    {t:%H:%M} UTC: {st}", flush=True)
            time.sleep(0.2)
        return out
    print("A SECOND FREE DOOR: the GDELT Project's article list, one plain file a minute (no search service, so nobody answers 'too many requests'). About 150 small downloads, 2 to 5 minutes, free; it stops by itself. Safe to stop with Ctrl+C.", flush=True)
    # ---- A. today
    A = scan(now - timedelta(minutes=50), 46, "A. the last 50 minutes"); Pn(""); Pn(f"THE FILES, probe of {now.astimezone(TPE):%d %b %H:%M} Taipei")
    if A:
        nb = sum(x[2] for x in A); na = sum(len(x[1]) for x in A); langs = Counter(str(r.get("lang", "")).lower() for x in A for r in x[1]).most_common(4); en = [r for x in A for r in x[1] if _eng(r)]; nm = [(x[0], r) for x in A for r in x[1] if _eng(r) and any(_named(str(r.get("title", "")), v) for v in NM.values())]
        Pn(f"A. TODAY: {len(A)} files in the last 50 minutes; the newest is {(now - A[-1][0]).total_seconds() / 60:.0f} minutes old. {na:,} articles, {len(en):,} in English, {len(nm)} whose headline names a watched company. Downloaded {nb / 1e6:.1f} MB: a whole day would be about {nb / 1e6 * 1440 / 46:.0f} MB. Languages: {', '.join(f'{k or chr(63)} {v:,}' for k, v in langs)}.")
        Pn(f"   Fields of a line: {', '.join(sorted(A[-1][1][0].keys())) if A[-1][1] else 'none'}.")
        for t, r in nm[-6:]: Pn(f"   {t.astimezone(NY):%H:%M} New York | {str(r.get('domain', ''))[:28]} | {str(r.get('title', ''))[:110]}")
    else: Pn("A. TODAY: NO FILE for any of the last 50 minutes. Either the article list is no longer made, or it has moved.")
    # ---- B. the feed
    try: body = urllib.request.urlopen(urllib.request.Request(GALRSS, headers={"User-Agent": N.UA}), timeout=60).read(40_000_000); got += len(body); tt = re.findall(r"<title>(.*?)</title>", body.decode("utf-8", "replace"), re.S); hit = [x for x in tt if any(_named(x, v) for v in NM.values())]; Pn(f"B. THE FEED (one address, the articles of the last 15 minutes): answered, {len(body) / 1e6:.1f} MB, {len(tt):,} titles, {len(hit)} name a watched company.")
    except Exception as e: Pn(f"B. THE FEED: no answer ({type(e).__name__}: {str(e)[:80]}).")
    # ---- C. two stories whose true minute is known
    D = []
    for label, true, tk, keys in PROBE_KNOWN:
        t = datetime.fromisoformat(true).replace(tzinfo=NY); F = scan(t - timedelta(minutes=5), 51, "C. " + label[:40]); hits = []; named = 0
        for ft, rows, nb in F:
            for r in rows:
                ti = str(r.get("title", ""))
                if not _eng(r) or not _named(ti, NM[tk]): continue
                named += 1
                if any(k in ti.lower() for k in keys): hits.append((ft, r))
        if not F: Pn(f"C. {label} (true {t:%d %b %H:%M} New York): NO FILE for those 50 minutes."); continue
        if not hits: Pn(f"C. {label} (true {t:%d %b %H:%M} New York): {len(F)} files, {named} English headlines name the company, NONE of them is this story within 45 minutes."); continue
        d = (hits[0][0] - t).total_seconds() / 60.0; D.append(d); Pn(f"C. {label} (true {t:%d %b %H:%M} New York): first in the file of {hits[0][0].astimezone(NY):%H:%M}, {d:.0f} minutes after the true time; {len({str(r.get('domain')) for _f, r in hits})} publishers within 45 minutes ({named} English headlines name the company).")
        for ft, r in hits[:4]: Pn(f"   file {ft.astimezone(NY):%H:%M} | the line's own time {str(r.get('date', ''))[:19]} | {str(r.get('domain', ''))[:28]} | {str(r.get('title', ''))[:100]}")
    ok = bool(A) and (now - A[-1][0]).total_seconds() <= 1800 and any(d <= 30 for d in D)
    Pn(f"-> {'THE FILE ROUTE WORKS' if ok else 'THE FILE ROUTE DOES NOT WORK'} by the limit set before the run (files of today no older than 30 minutes AND one of the two known stories in a file within 30 minutes of its true time). Downloaded in all: {got / 1e6:.1f} MB.")
    if ok: Pn("   Next: the watcher and the press of the past are rebuilt on these files; then nothing can refuse a question.")
    _add(PROBEF, dict(run=stamp, part="result", works=ok, files_today=len(A), delays=D, bytes=got, text=L[1:]))


# ---------------------------------------------------------------- report
def write_doc():
    from src import missed_news as M
    NM = names(); now = datetime.now(timezone.utc); L = ["# The free press route: the GDELT Project's news index", "",
         "Written by `python -m src.press_index` (TRACK 3.173). Information only: nothing here is scored, sent to a paid model, or shown on the page. A story is counted by how many different publishers carried a headline with the same words. "
         "Times are the index's own (the minute it SAW an article, in steps of 15 minutes), not the minute of publication. Headlines belong to their publishers. Index: the GDELT Project, https://www.gdeltproject.org/.", ""]
    CH = _jl(CHECKF)
    if CH: last = CH[-1]["run"]; L += ["## How late is the index?"] + check_text([r for r in CH if r["run"] == last], last) + [""]
    rows = []
    if PASSES.exists():
        with PASSES.open(newline="") as f: rows = list(csv.DictReader(f))
    if rows:
        L += ["## The watcher: questions and answers, by New York day (last 10 days)", "", "| day | questions | answered | 'too many requests' | no network | other | answered in % |", "|---|---|---|---|---|---|---|"]; by = {}
        for r in rows:
            try: d = datetime.fromisoformat(r["at_utc"]).astimezone(NY).strftime("%Y-%m-%d")
            except Exception: continue
            x = by.setdefault(d, Counter()); x["n"] += 1; nt = r.get("note") or ""
            x["ok" if r.get("answered") == "1" else "busy" if "too many" in nt else "net" if "no network" in nt else "other"] += 1
        for d in sorted(by)[-10:]: x = by[d]; L.append(f"| {d} | {x['n']} | {x['ok']} | {x['busy']} | {x['net']} | {x['other']} | {100.0 * x['ok'] / x['n']:.0f}% |")
        L.append("")
    S = [r for r in _jl(STORIES) if r.get("src") == "files"]      # 30 Dec: the 16 rows of the search-based watcher of 29 Dec (before 09:00 New York) are left out; they were counted in by mistake
    if S:
        L += ["## Stories by the number of publishers reached, by New York day (last 10 days; the watcher on the files only)", "", "| day | reached 2 | reached 3 | reached 5 | middle minutes from the index's first sight to 2 publishers | to 3 publishers | middle minutes the watcher was behind the index |", "|---|---|---|---|---|---|---|"]; by = {}
        for r in S: by.setdefault(r["ny"][:10], []).append(r)
        mins = lambda a, b: (datetime.fromisoformat(a) - datetime.fromisoformat(b)).total_seconds() / 60.0
        for d in sorted(by)[-10:]:
            X = by[d]; t2 = [mins(r["seen_now"], r["first_seen"]) for r in X if r["level"] == 2]; t3 = [mins(r["seen_now"], r["first_seen"]) for r in X if r["level"] == 3]; lag = [mins(r["at"], r["seen_now"]) for r in X if not r.get("cold")]
            L.append(f"| {d} | {sum(r['level'] == 2 for r in X)} | {sum(r['level'] == 3 for r in X)} | {sum(r['level'] == 5 for r in X)} | {(format(statistics.median(t2), '.0f') if t2 else '')} | {(format(statistics.median(t3), '.0f') if t3 else '')} | {(format(statistics.median(lag), '.0f') if lag else '')} |")
        week = [r for r in S if r["level"] == 3 and (now - datetime.fromisoformat(r["at"])).total_seconds() < 7 * 86400]; LI = {}; had = 0
        for r in week:
            nm = NM.get(r["tk"], [r["tk"]]); LI.setdefault(r["tk"], M._listener(r["tk"])); v, _w = M._had(dict(first=datetime.fromisoformat(r["first_seen"]), core=M._words(r["head"], nm)), LI[r["tk"]], nm); had += v != "MISSED"
        if week: L += ["", f"Of the {len(week)} stories that reached 3 publishers in the last 7 days, the listener had {had} and did not have {len(week) - had}."]
        L += ["", "### The newest 40 stories with 3 or more publishers", "", "| the watcher saw 3 publishers (New York) | company | headline of the first article | the index first saw it | first publishers |", "|---|---|---|---|---|"]
        for r in [r for r in S if r["level"] == 3][-40:][::-1]: L.append(f"| {r['ny']} | {r['tk']} | [{r['head'].replace('|', '/')[:120]}]({r['url']}) | {datetime.fromisoformat(r['first_seen']).astimezone(NY):%d %b %H:%M} | {', '.join(r['domains'][:3])} |")
        L.append("")
    H = _jl(HDONE)
    FD = [r for r in _jl(FDAYS) if r.get("complete")]
    if H or FD: L += ["## The press of the past sessions", "", f"Files of {len(FD)} whole days on this computer ({sum(r.get('mb', 0) for r in FD) / 1000:.1f} GB downloaded). {len(H)} share-days covered; {sum(r.get('articles', 0) for r in H):,} headlines that name the company, {sum(r.get('stories2', 0) for r in H):,} stories with 2 or more publishers.", ""]
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n", encoding="utf-8")


def cmd_report():
    write_doc(); rows = 0
    if PASSES.exists(): rows = max(0, len(PASSES.read_text().splitlines()) - 1)
    S = [r for r in _jl(STORIES) if r.get("src") == "files"]; b = None
    try: b = datetime.fromisoformat(json.loads(BEAT.read_text())["last"])
    except Exception: pass
    print(f"Press index (free): the watcher's last pass " + (f"{b.astimezone(TPE):%d %b %H:%M} Taipei" if b else "never (start it in Window 4: caffeinate -dims python -m src.press_index watch)") + f"; {rows:,} rows on record; {sum(r['level'] == 3 for r in S):,} stories reached 3 publishers; history {len(_jl(HDONE))} share-days. -> {DOC}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["check", "watch", "history", "report", "probe", "stories"]); ap.add_argument("--step", type=int, default=STEP); ap.add_argument("--days", type=int, default=10); ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    build_stories() if a.cmd == "stories" else cmd_probe() if a.cmd == "probe" else cmd_check() if a.cmd == "check" else cmd_watch(max(30, a.step)) if a.cmd == "watch" else cmd_history(max(1, min(a.days, 120)), max(1, min(a.workers, 8))) if a.cmd == "history" else cmd_report()
