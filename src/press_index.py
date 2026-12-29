"""press_index.py -- the FREE press route (TRACK 3.173, 29 Dec 2026). The founder: 'Free routes news index can be built'.

Why: the lists from Gemini cost about 18 cents each (Google bills every search of a Gemini 4 model; the bill of 29 Dec), and the listener reads
company releases and filings, not the press. The GDELT Project's news index reads news sites all over the world, lists every article's headline,
publisher, link and the time IT saw the article (in steps of 15 minutes), and is free 'for any academic, commercial, or governmental use', with credit.
The daily detector (src.missed_news) already asks it once a day. This file asks it all day, and can also ask it about the past.

    python -m src.press_index check      # free, 5 to 30 minutes: HOW LATE IS THE INDEX? Five stories whose true minute is known; one table
    python -m src.press_index watch      # free, runs until Ctrl+C (Window 4): one question every 3 minutes, every name once in 15 minutes; a line when a story reaches 2, 3, 5 publishers
    python -m src.press_index history    # free, several hours, goes on where it stopped: the press of every pool share for every session with stored minute prices
    python -m src.press_index report     # free, at once: what the watcher did (answers and refusals, stories a day, delays) -> docs/press_index.md

What it is NOT (yet): a signal. Nothing is scored, nothing goes to a paid model, nothing is on the page. A story is news only by count: how many
different publishers carried a headline with the same words. Whether 2, 3 or 5 publishers is the right number is a variable to be tested on the record.
Limits: the index gives the time it SAW an article, not the minute of publication; English only; paid sites are often missing or late; grouping is by words.
Headlines belong to their publishers. Index: the GDELT Project, https://www.gdeltproject.org/.

The watcher also keeps the two duties the Gemini watcher had in Window 4: it writes down when this computer has no network, and it puts a notice on
the screen when the listener is off during New York's trading day.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, random, re, socket, statistics, time, urllib.parse
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); TPE = ZoneInfo("Asia/Taipei"); P = Path("data_provenance/press_index"); RAW = P / "raw"; STORIES = P / "stories.jsonl"; PASSES = P / "passes.csv"; BEAT = P / "beat.json"
HIST = P / "history_stories.jsonl"; HDONE = P / "history_done.jsonl"; CHECKF = P / "check.jsonl"; DOC = Path("docs/press_index.md"); NET = Path("data_provenance/gemini/network.csv"); HOST = "api.gdeltproject.org"
EXTRA = {"AAPL": ["Apple"], "CSCO": ["Cisco"], "EMR": ["Emerson Electric"], "GE": ["GE Aerospace", "General Electric"], "IBM": ["International Business Machines", "IBM"], "QCOM": ["Qualcomm"], "TXN": ["Texas Instruments"]}      # the pool shares the daily detector does not ask about
GROUPS = [["NVDA", "OPENAI", "ANTHROPIC"], ["AMD", "MU", "INTC", "AVGO", "QCOM", "TXN"], ["SNDK", "SKHY", "ORCL", "TSM", "CRWD", "CSCO"], ["GOOG", "META", "AAPL"], ["AMZN", "MSFT", "IBM", "GE", "EMR"]]      # one question a group; the much-written-about names apart (a question returns at most 250 articles)
STEP = 180; LOOK_H = 2; LEVELS = (2, 3, 5); KEEP_H = 36; HPAUSE = 30.0; SEED = 20261229      # chosen, not tested: a question every 3 minutes (every name once in 15, the index's own step); the last 2 hours asked each time
RANGE = "https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=artlist&maxrecords=250&startdatetime={a}&enddatetime={b}&sort=dateasc&format=json"
# stories whose TRUE minute is known from another source (the quiz key of 27 Dec, TRACK 3.169): label, words asked (a second try if the first finds nothing), true time New York
KNOWN = [("S&P Global cut NVIDIA's credit rating to AA-", ['Nvidia "credit rating"', "Nvidia rating downgrade"], "2026-12-22 12:05"),
         ("Bloomberg: NVIDIA's revenue-sharing terms for overseas cloud providers", ['Nvidia "cloud providers" revenue', "Nvidia revenue sharing servers"], "2026-12-17 13:40"),
         ("Oracle's results of 14 Dec ('fully funded')", ['Oracle "fully funded"', 'Oracle "free cash flow"'], "2026-12-14 16:05"),
         ("Micron's results of 17 Dec (US$36 billion more for buybacks)", ['Micron "36 billion"', "Micron results repurchase"], "2026-12-17 16:01"),
         ("Micron and Wolfspeed: US$600 million collaboration", ["Micron Wolfspeed"], "2026-12-17 09:05")]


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
    from src import missed_news as M
    NM = names(); RAW.mkdir(parents=True, exist_ok=True); C = {tk: [] for tk in NM}; seen = set(); ann = {(r.get("key"), r.get("level")) for r in _jl(STORIES)[-5000:]}; cut = datetime.now(timezone.utc) - timedelta(hours=KEEP_H)
    for f in sorted(RAW.glob("live_*.jsonl"))[-3:]:      # what was collected before a restart: the same story is not announced twice
        for r in _jl(f):
            seen.add(r.get("url")); t = datetime.fromisoformat(r["when"])
            if t >= cut:
                for tk in r.get("tk", []):
                    if tk in C: _join(C[tk], tk, dict(title=r["title"], domain=r["domain"], url=r["url"], when=t), NM[tk])
    if not PASSES.exists(): PASSES.write_text("at_utc,group,answered,articles,new,note\n")
    print(f"Press index watcher (free): {len(NM)} names in {len(GROUPS)} questions, one question every {step} seconds, so every name once in {step * len(GROUPS) // 60} minutes. A line appears when a story reaches {', '.join(map(str, LEVELS))} different publishers. "
          f"It also writes down when there is no network and warns when the listener is off. Nothing is paid. Stop with Ctrl+C.", flush=True)
    i = 0; mem = {}; last_alarm = 0.0
    try:
        while True:
            t0 = time.time(); now = datetime.now(timezone.utc); grp = GROUPS[i % len(GROUPS)]; i += 1; ok = 0; n_new = 0; n_art = 0; note = ""; top = {}; cold = i <= len(GROUPS)      # cold: the first round after a start; its stamps say when the watcher was started, not when the story grew
            try: socket.getaddrinfo(HOST, 443); up = "up"
            except Exception: up = "down"
            if mem.get("net") != up:
                mem["net"] = up; NET.parent.mkdir(parents=True, exist_ok=True)
                with NET.open("a") as f: f.write(f"{now.isoformat(timespec='seconds')},{up}\n")
                if up == "down": print(f"  {now.astimezone(NY):%H:%M} New York: NO NETWORK (this computer cannot find an internet address); written down", flush=True)
                elif i > 1: print(f"  {now.astimezone(NY):%H:%M} New York: the network is back", flush=True)
            if up == "up":
                try: A = M._ask([n for t in grp for n in NM[t]], LOOK_H); ok = 1; n_art = len(A)
                except Exception as e: A = []; note = "too many requests" if "429" in str(e) else (type(e).__name__ + " " + str(e)[:60]).replace(",", ";").replace("\n", " ")
                for a in sorted(A, key=lambda x: x["when"]):
                    if a["url"] in seen: continue
                    seen.add(a["url"]); hit = [tk for tk in grp if _named(a["title"], NM[tk])]
                    if not hit: continue
                    n_new += 1; _add(RAW / f"live_{now.astimezone(NY):%Y-%m-%d}.jsonl", dict(got=now.isoformat(timespec="seconds"), when=a["when"].isoformat(), domain=a["domain"], title=a["title"], url=a["url"], tk=hit))
                    for tk in hit:
                        s, lvl = _join(C[tk], tk, a, NM[tk])
                        if s is None or lvl not in LEVELS or (s["key"], lvl) in ann: continue
                        ann.add((s["key"], lvl)); _add(STORIES, dict(at=now.isoformat(timespec="seconds"), ny=f"{now.astimezone(NY):%Y-%m-%d %H:%M}", tk=tk, level=lvl, key=s["key"], head=s["head"], first_seen=s["first"].isoformat(), seen_now=a["when"].isoformat(), domains=s["domains"][:5], url=s["url"], cold=cold))
                        top[s["key"]] = (lvl, tk, s)
                for lvl, tk, s in top.values(): print(f"  {now.astimezone(NY):%H:%M} New York | {tk} | {lvl} publishers | the index first saw it {s['first'].astimezone(NY):%d %b %H:%M} | {s['head'][:110]}", flush=True)      # one line a story a pass: the highest count reached
                if n_art >= 250 and not note: note = "250 returned: older articles of these 2 hours may be cut off"
            else: note = "no network"
            with PASSES.open("a") as f: f.write(f"{now.isoformat(timespec='seconds')},{'+'.join(grp)},{ok},{n_art},{n_new},{note}\n")
            try: BEAT.write_text(json.dumps({"last": now.isoformat()}))
            except Exception: pass
            if i == 1 or i % (len(GROUPS) * 4) == 0: print(f"  {now.astimezone(NY):%H:%M} New York: alive; last question ({', '.join(grp)}): " + (f"{n_art} articles, {n_new} new" if ok else note), flush=True)      # one line an hour, so that a silent window is not a dead one
            if time.time() - last_alarm > 1800:
                last_alarm = time.time()
                try:
                    from src import supervisor as SV, gemini_watch as W
                    for line in SV.alarm(): print("  ALARM: " + line, flush=True); W._notify(line)
                except Exception: pass
            old = now - timedelta(hours=KEEP_H)
            for tk in C: C[tk] = [s for s in C[tk] if s["first"] >= old]
            if len(seen) > 200000: seen = set(list(seen)[-100000:])
            time.sleep(max(1.0, step - (time.time() - t0)))
    except KeyboardInterrupt: print("\nstopped.")


# ---------------------------------------------------------------- history: the press of the past sessions
def cmd_history(pause: float, max_pages: int):
    from src import missed_news as M, news_backtest as B, gemini_watch as W
    NM = names(); print(f"Listing the sessions with stored minute prices of the {len(W.POOL)} pool shares (free; Yahoo) ...", flush=True); allq = [(tk, d, a, b) for tk in W.POOL for d, a, b in B._windows(tk)]
    allq.sort(); random.Random(SEED).shuffle(allq); done = {(r.get("tk"), r.get("day")) for r in _jl(HDONE)}; todo = [q for q in allq if (q[0], q[1]) not in done]
    print(f"\nTHE PRESS OF THE PAST, from the free index: {len(allq)} share-days (a share, from the close before to the close of the session), {len(allq) - len(todo)} done, {len(todo)} to ask. Free. At least one question a share-day, {pause:.0f} seconds apart; "
          f"more when a share has over 250 articles (up to {max_pages}); it waits when the index says 'too many requests'. At least {len(todo) * pause / 3600:.1f} hours. It goes on where it stopped; safe to stop with Ctrl+C.", flush=True)
    RAW.mkdir(parents=True, exist_ok=True); t0 = time.time(); fails = 0
    try:
        for i, (tk, d, a, b) in enumerate(todo, 1):
            ta = datetime.fromisoformat(a).replace(tzinfo=NY); tb = datetime.fromisoformat(b).replace(tzinfo=NY); arts = {}; start = ta; pages = 0; whole = False; failed = False
            while pages < max_pages:
                A = M._patient(lambda: _range(_phrase(NM[tk]), start, tb), f"{tk} {d}"); time.sleep(pause)
                if A is None: failed = True; break
                pages += 1
                for x in A: arts.setdefault(x["url"], x)
                if len(A) < 250: whole = True; break
                nxt = max(x["when"] for x in A); start = nxt if nxt > start else start + timedelta(minutes=15)      # the next 250 begin where these ended
            if failed:
                fails += 1; print(f"  {i} of {len(todo)}: {tk} {d}: no answer from the index; left for the next run", flush=True)
                if fails >= 5: print("  STOPPED: five share-days in a row got no answer. The index is busy or the network is down. Run the same command again later; it goes on where it stopped."); break
                continue
            fails = 0; L = list(arts.values()); named = [x for x in L if _named(x["title"], NM[tk])]; S = M.stories(L, NM[tk]); n2 = 0
            with (RAW / f"hist_{tk}_{d}.jsonl").open("w", encoding="utf-8") as f:
                for x in sorted(L, key=lambda x: x["when"]): f.write(json.dumps(dict(when=x["when"].isoformat(), domain=x["domain"], title=x["title"], url=x["url"]), ensure_ascii=False) + "\n")
            for s in S:
                lv, pubs = levels(s["arts"])
                if len(pubs) < 2: continue
                n2 += 1; first = min(s["arts"], key=lambda x: x["when"]); iso = lambda k: lv[k].isoformat() if k in lv else None
                _add(HIST, dict(tk=tk, day=d, head=first["title"][:160], url=first["url"], n_pub=len(pubs), n_art=len(s["arts"]), t1=iso(1), t2=iso(2), t3=iso(3), t5=iso(5), domains=pubs[:5]))
            _add(HDONE, dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), tk=tk, day=d, start=a, end=b, articles=len(L), named=len(named), stories=len(S), stories2=n2, questions=pages, whole=whole))
            print(f"  {i} of {len(todo)}: {tk} {d}: {len(L)} articles, {len(named)} name the company in the headline, {len(S)} stories, {n2} with 2 or more publishers" + ("" if whole else f" (CUT OFF after {pages * 250} articles)") + f"; about {(len(todo) - i) * (time.time() - t0) / i / 60:.0f} minutes left", flush=True)
    except KeyboardInterrupt: print("\nstopped; run the same command again to go on.")
    D = _jl(HDONE); print(f"\n{len(D)} of {len(allq)} share-days on file; {sum(r.get('stories2', 0) for r in D):,} stories with 2 or more publishers. -> {HIST} (the stories), {RAW} (every article; kept on this computer only)")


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
    S = _jl(STORIES)
    if S:
        L += ["## Stories by the number of publishers reached, by New York day (last 10 days)", "", "| day | reached 2 | reached 3 | reached 5 | middle minutes from the index's first sight to 3 publishers | middle minutes the watcher was behind the index |", "|---|---|---|---|---|---|"]; by = {}
        for r in S: by.setdefault(r["ny"][:10], []).append(r)
        mins = lambda a, b: (datetime.fromisoformat(a) - datetime.fromisoformat(b)).total_seconds() / 60.0
        for d in sorted(by)[-10:]:
            X = by[d]; t3 = [mins(r["seen_now"], r["first_seen"]) for r in X if r["level"] == 3]; lag = [mins(r["at"], r["seen_now"]) for r in X if not r.get("cold")]
            L.append(f"| {d} | {sum(r['level'] == 2 for r in X)} | {sum(r['level'] == 3 for r in X)} | {sum(r['level'] == 5 for r in X)} | {(format(statistics.median(t3), '.0f') if t3 else '')} | {(format(statistics.median(lag), '.0f') if lag else '')} |")
        week = [r for r in S if r["level"] == 3 and (now - datetime.fromisoformat(r["at"])).total_seconds() < 7 * 86400]; LI = {}; had = 0
        for r in week:
            nm = NM.get(r["tk"], [r["tk"]]); LI.setdefault(r["tk"], M._listener(r["tk"])); v, _w = M._had(dict(first=datetime.fromisoformat(r["first_seen"]), core=M._words(r["head"], nm)), LI[r["tk"]], nm); had += v != "MISSED"
        if week: L += ["", f"Of the {len(week)} stories that reached 3 publishers in the last 7 days, the listener had {had} and did not have {len(week) - had}."]
        L += ["", "### The newest 40 stories with 3 or more publishers", "", "| the watcher saw 3 publishers (New York) | company | headline of the first article | the index first saw it | first publishers |", "|---|---|---|---|---|"]
        for r in [r for r in S if r["level"] == 3][-40:][::-1]: L.append(f"| {r['ny']} | {r['tk']} | [{r['head'].replace('|', '/')[:120]}]({r['url']}) | {datetime.fromisoformat(r['first_seen']).astimezone(NY):%d %b %H:%M} | {', '.join(r['domains'][:3])} |")
        L.append("")
    H = _jl(HDONE)
    if H: L += ["## The press of the past sessions", "", f"{len(H)} share-days on file; {sum(r.get('articles', 0) for r in H):,} articles, {sum(r.get('stories2', 0) for r in H):,} stories with 2 or more publishers; {sum(1 for r in H if not r.get('whole'))} share-days cut off at the article limit.", ""]
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n", encoding="utf-8")


def cmd_report():
    write_doc(); rows = 0
    if PASSES.exists(): rows = max(0, len(PASSES.read_text().splitlines()) - 1)
    S = _jl(STORIES); b = None
    try: b = datetime.fromisoformat(json.loads(BEAT.read_text())["last"])
    except Exception: pass
    print(f"Press index (free): the watcher's last pass " + (f"{b.astimezone(TPE):%d %b %H:%M} Taipei" if b else "never (start it in Window 4: caffeinate -dims python -m src.press_index watch)") + f"; {rows:,} questions on record; {sum(r['level'] == 3 for r in S):,} stories reached 3 publishers; history {len(_jl(HDONE))} share-days. -> {DOC}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["check", "watch", "history", "report"]); ap.add_argument("--step", type=int, default=STEP); ap.add_argument("--pause", type=float, default=HPAUSE); ap.add_argument("--max-pages", type=int, default=6); a = ap.parse_args()
    cmd_check() if a.cmd == "check" else cmd_watch(max(60, a.step)) if a.cmd == "watch" else cmd_history(max(10.0, a.pause), a.max_pages) if a.cmd == "history" else cmd_report()
