"""news_backtest.py -- would it have paid to trade on the news lists, and how many minutes should lie between two lists?

Founder, 28 Dec 2026: 'option A+ can now be backtested before anything happens, suppose that we enter right after option A+ scans the news and enters in
that direction being analyzed by anthropic LLM, exiting at the close of that day's session.' And: 'why couldnt we make a test to see whether 79 minutes
per check is more cost efficient than 60 minutes per check; 79 was a random number.' And: 'what i want you to do was tell me which is the correct x minutes instead of
assuming 79 was correct.' No value of X is taken as given: every X from 5 to 390 minutes is tried and the run names the best one. Fixed in TRACK 3.171 before the first run.

STORIES   every story line Gemini returned WITH a search (data_provenance/gemini/quiz_answers.jsonl, and backfill.jsonl once it exists) and every item
          the listener held for the 20 pool shares (data_provenance/live/events.jsonl). The same story is counted once.
PRICES    Yahoo's 1-minute prices kept by src.minute_moves (free).
DIRECTION Claude reads each headline once, blind (command read; Anthropic credit, cents). Gemini's own direction is shown next to it: Gemini searched
          days later and can know the outcome, so its block is the most that could be there, not a result.
LISTS     one before the open (09:25 New York), then one every K minutes of the session. K is the variable: 0 = known the minute it is published,
          390 = one list a day. A story is known at the first list after its time (or at the listener's own stamp, if the listener held it earlier).
TRADE     the first list of the day that holds a story with a direction: in at the first minute price after it, out at the session's last price.
          Long US$70,000; short in the share itself with US$35,000. Fees of the fee board and the spread allowance of src.real_cost per order.

    python -m src.news_backtest read --max-usd 1        # Claude reads the headlines not read yet (Anthropic credit; stops at the limit)
    python -m src.news_backtest run                     # free: the counts, the softer price trigger, the table of K
    python -m src.news_backtest backfill                # prints what the history of news would cost and sends NOTHING
    python -m src.news_backtest backfill --max-usd 12   # PAID (Gemini): asks it, stops at the limit, goes on where it stopped
"""
from __future__ import annotations
import argparse, json, math, os, random, re, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

NY = "America/New_York"; G = Path("data_provenance/gemini"); QUIZF = G / "quiz_answers.jsonl"; BACK = G / "backfill.jsonl"; READS = G / "story_reads.jsonl"; LOG = Path("data_provenance/live/events.jsonl"); DOC = Path("docs/news_backtest.md"); CHAT = Path("docs/quiet_news_check.md")
QTK = {"q01": "NVDA", "q02": "NVDA", "q03": "NVDA", "q05": "NVDA", "q06": "NVDA", "q07": "NVDA", "q08": "ORCL", "q09": "MU"}      # the quiz question -> the share (OpenAI has no share price; the traps and the live question are left out)
KS = [0, 5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 390]; XS = list(range(5, 391, 5)); EARLY = {"2026-11-27", "2026-12-24"}; ACCOUNT = 70_000.0; MIXES = 2000; SEED = 20261228; MIN_DAYS = 30; LIST0 = 565; LAG = 2; PHASES = 4      # the first list at 09:25 New York; 2 minutes for the answer (65 to 69 seconds measured) and the reading
Q_USD, Q_SEARCHES, Q_SECS, SEARCH_USD = 0.0254, 9.3, 67, 0.014      # one question to gemini-4-carbon as measured on 27 Dec (TRACK 3.170); Google's price for a search past the month's free 5,000
HIST_MODEL = "gemini-4-carbon"; READ_MODEL = "claude-sonnet-5"; READ_PRICE = (2.0, 10.0); READ_V = "headline-v1-2026-12-28"      # US$ per million tokens in and out (Anthropic's list, read 28 Dec 2026); the model's knowledge ends in January 2026: it cannot know December's prices
STOP = set("the a an of to in on for and or as at by with from its it is are was be has have will after amid over into than that this their new says say said report reports reported news stock stocks share shares price nvidia nvda oracle orcl micron mu openai company companies inc corp us u.s ai chip chips chipmaker maker tech big more first up down fall falls fell rise rises rose drop drops dropped jump jumps surge surges plunge plunges slide slides ceo form items".split())
MOVE = re.compile(r"\b(slide|slides|slid|fall|falls|fell|drop|drops|dropped|sink|sinks|tumble|tumbles|plunge|plunges|soar|soars|rally|rallies|climb|climbs|dip|dips|whipsaw|selloff|sell-off|shares (rise|jump|surge|gain)|stock (rises|jumps|surges|gains))\b", re.I)
ANALYST = re.compile(r"price target|downgrad|upgrad|initiates coverage|fair value|overweight|outperform|equal weight|buy rating|trims nvidia|upside for", re.I)
HAND = {"Nvidia 10-Q reveals": "business", "Board letter to Senator Booker": "business", "Nvidia proposes new business model": "business", "Leaked memo reveals CEO": "business", "Jensen Huang promises changes": "business", "Nvidia core Southeast Asia distributor": "business", "Senator Whitehouse questions": "business",
        "Oracle Files Form 8-K": "business", "Oracle Corporation Files Form 10-Q": "business", "Oracle AI cloud backlog": "business"}      # headlines my reading of 27 Dec had put under another line of the same story; used only until Claude has read them


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try: out.append(json.loads(ln))
            except Exception: pass
    return out


def stories() -> list:
    """every story line of Gemini that came with a search, and every item of the listener for the pool shares"""
    from src import gemini_watch as W
    by = {}; bk = {}
    for a in _jl(QUIZF): by.setdefault(a.get("run", ""), {})[a.get("qid")] = a      # the newest answer to a question of a sitting counts
    for a in _jl(BACK):
        if a.get("tk") and a.get("searched"): bk[(a["tk"], a.get("day"))] = a
    rows = [(QTK[q], a) for R in by.values() for q, a in R.items() if q in QTK and not (a.get("auto") and a.get("style", "v1") == "v1" and not a.get("searched"))] + [(a["tk"], a) for a in bk.values()]; S = []
    for tk, a in rows:
        for s in W.parse(a.get("answer", "")):
            t = W._when(s["when"]); tl = pd.Timestamp(t).tz_convert(NY) if t else None; m = re.search(r"\d{4}-\d\d-\d\d", s["when"])
            S.append(dict(tk=tk, t=tl, day=tl.strftime("%Y-%m-%d") if tl is not None else (m.group(0) if m else ""), clock=bool(tl is not None and tl.strftime("%H:%M") != "00:00"), pub=s["publisher"], head=s["headline"], words=s["words"], gdir=s["direction"], model=str(a.get("model", "")), seen=None, src="Gemini"))
    for r in _jl(LOG):
        tk = str(r.get("ticker", "")); t = pd.to_datetime(r.get("published"), utc=True, errors="coerce"); sn = pd.to_datetime(r.get("seen"), utc=True, errors="coerce")
        if tk not in W.POOL or pd.isna(t): continue
        title = " ".join(str(r.get("title", "")).split()); ev = " ".join(str((r.get("read") or {}).get("evidence", "")).split()); tl = t.tz_convert(NY)
        head = title if len(title) >= 40 and not re.match(r"^\d{1,2}-[A-Z]", title) else (title + ": " + ev[:170]).strip(": ")      # a bare form name ('8-K items 5.02') says nothing: the listener's own quote from the text is added
        S.append(dict(tk=tk, t=tl, day=tl.strftime("%Y-%m-%d"), clock=True, pub=str(r.get("source", ""))[:40], head=head, words="", gdir="", model="listener", seen=None if pd.isna(sn) else sn.tz_convert(NY), src="listener"))
    return S


def distinct(S: list) -> list:
    """the same story comes back many times (many sittings, windows that overlap, two collectors): one story when the share is the same, the days are at most 2 apart and the headlines have 3 key words in common (or 2 that are half of the shorter one)"""
    tok = lambda s: {w for w in re.findall(r"[a-z0-9$&\-\.]+", (s["head"] + " " + s["words"]).lower().replace("'s", "").replace("\u2019s", "")) if w not in STOP and len(w) > 2}
    far = pd.Timestamp("2099-01-01", tz=NY); C = []; BY = {}
    for s in sorted(S, key=lambda x: (x["tk"], x["t"] if x["t"] is not None else far, x["head"])):
        k = tok(s); best = None; bs = 0.0
        for c in BY.get(s["tk"], []):
            if s["t"] is not None and c["t"] is not None and abs((s["t"].date() - c["t"].date()).days) > 2: continue
            inter = len(k & c["tok"]); j = inter / max(1, min(len(k), len(c["tok"])))
            if (inter >= 3 or (inter >= 2 and j >= 0.5)) and inter + j > bs: best = c; bs = inter + j
        if best is not None: best["m"].append(s); best["tok"] |= k; best["t"] = min([x for x in (best["t"], s["t"]) if x is not None], default=None)
        else: C.append(dict(tk=s["tk"], t=s["t"], tok=set(k), m=[s])); BY.setdefault(s["tk"], []).append(C[-1])
    out = []
    for c in C:
        gm = [m for m in c["m"] if m["src"] == "Gemini"]; lm = [m for m in c["m"] if m["src"] == "listener"]; ct = Counter(m["t"].floor("min") for m in (gm or lm) if m["clock"]); gd = Counter(m["gdir"][:2] for m in gm if m["gdir"][:2] in ("up", "do")); top = gd.most_common(2)
        head = max(gm or lm, key=lambda m: len(m["head"]))["head"]; days = Counter(m["day"] for m in c["m"] if m["day"]); seen = min([m["seen"] for m in lm if m["seen"] is not None], default=None)
        out.append(dict(tk=c["tk"], t=ct.most_common(1)[0][0] if ct else None, day=days.most_common(1)[0][0] if days else "", head=head, pubs=sorted({m["pub"] for m in c["m"]})[:3], n=len(c["m"]), seen=seen, src="both" if gm and lm else "Gemini" if gm else "listener",
                        gdir=0 if not top or (len(top) > 1 and top[0][1] == top[1][1]) else (1 if top[0][0] == "up" else -1), carbon_only=bool(gm) and not lm and all("carbon" in m["model"] for m in gm)))
    return out


def chat_labels() -> dict:
    """my reading of 27 Dec (docs/quiet_news_check.md): headline -> business / analyst / other"""
    out = {}; sec = ""
    if not CHAT.exists(): return out
    for ln in CHAT.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "): sec = ln; continue
        m = re.match(r"\| (NVDA|ORCL|MU) \| [^|]+ \| (.+?) \| [^|]* \| \d+ \|(.*)$", ln)
        if not m: continue
        tail = m.group(3); out[m.group(2).strip()[:150]] = "business" if ("touches the business" in tail or "and touching the business" in sec) else "analyst" if ("(analyst)" in tail or "analysts' opinions" in sec) else "other"
    return out


def label(D: list) -> str:
    """class and direction of every story: Claude's blind reading where it exists; else my reading of 27 Dec for the class, and no Claude direction"""
    R = {r.get("head", ""): r for r in _jl(READS)}; CH = chat_labels(); n = 0
    for d in D:
        h = d["head"][:150]; r = R.get(h); hand = CH.get(h) or next((v for k, v in HAND.items() if d["head"].startswith(k)), None) or ("analyst" if ANALYST.search(d["head"]) else None)
        if r is not None: n += 1; d["cls"] = r.get("cls", "other") if r.get("cls") in ("business", "analyst", "other") else "other"; d["cdir"] = {"up": 1, "down": -1}.get(str(r.get("dir", "")).lower(), 0); d["recap"] = bool(r.get("recap")); d["conf"] = r.get("conf")
        else: d["cls"] = hand or "other"; d["cdir"] = None; d["recap"] = bool(MOVE.search(d["head"])); d["conf"] = None
    return f"Claude has read {n} of {len(D)} headlines" + ("" if n == len(D) else f"; for the other {len(D) - n} the class is my reading of 27 Dec and there is no direction by Claude (run: python -m src.news_backtest read --max-usd 1)")


_B = {}; _TD = {}
def bars(tk: str) -> pd.Series:
    if tk not in _B:
        from src import minute_moves as M
        try: s = M._get(tk, quiet=True)
        except Exception as e: print(f"  {tk}: minute prices not readable ({type(e).__name__}: {str(e)[:100]})"); s = pd.Series(dtype=float)
        _B[tk] = s.resample("1min").last().dropna() if len(s) else s; print(f"  {tk}: " + (f"{len(_B[tk]):,} minute prices, {_B[tk].index.min():%d %b} to {_B[tk].index.max():%d %b %H:%M}" if len(s) else "no minute prices"), flush=True)
    return _B[tk]


def close_min(day: str) -> int: return 13 * 60 if day in EARLY else 16 * 60
def tdays(tk: str) -> list:
    """the days on which the stored minute prices of a share hold a session"""
    if tk not in _TD:
        s = bars(tk); m = s.index.hour * 60 + s.index.minute if len(s) else None; c = Counter(s[(m >= 570) & (m < 960)].index.strftime("%Y-%m-%d")) if len(s) else {}; _TD[tk] = sorted(d for d, n in c.items() if n >= 100)
    return _TD[tk]


def _base(k: int, p: int) -> int: return LIST0 + (p if p > 0 else k)      # the first list inside the session: p minutes after 09:25 (p = 0: k minutes after it)
def known(t, k: int, days: list, p: int = 0):
    """the minute at which a story of time t is known when a list is asked at 09:25 and then every k minutes, the first of them p minutes after 09:25 (k = 0: the minute after it is published)"""
    if k == 0: return t.floor("min") + pd.Timedelta(minutes=1)
    d = t.strftime("%Y-%m-%d"); m = t.hour * 60 + t.minute; L = None; b = _base(k, p)
    if d in days: L = LIST0 if m <= LIST0 else b if m <= b else b + int(math.ceil((m - b) / k)) * k; L = L if L <= close_min(d) - 10 else None
    if L is None: d = next((x for x in days if x > d), None); L = LIST0
    return None if d is None else pd.Timestamp(f"{d} 00:00", tz=NY) + pd.Timedelta(minutes=L + LAG)


def enter(kn, days: list):
    """the minute of the entry once something is known at kn: 09:31 when it is known before the open, the same minute inside the session, 09:31 of the next session otherwise"""
    d = kn.strftime("%Y-%m-%d"); m = kn.hour * 60 + kn.minute
    if d in days and m <= 571: return pd.Timestamp(f"{d} 09:31", tz=NY)
    if d in days and m < close_min(d) - 5: return kn.floor("min")
    d2 = next((x for x in days if x > d), None); return None if d2 is None else pd.Timestamp(f"{d2} 09:31", tz=NY)


def lists(k: int, day: str = "2026-12-22", p: int = 0) -> int:
    last = close_min(day) - 10; return 0 if k == 0 else 1 + (0 if _base(k, p) > last else (last - _base(k, p)) // k + 1)


def phases(k: int) -> list:
    """where the lists fall is luck (a list at 12:03 catches a story of 12:02, a list at 12:00 does not): each K is run with its lists started at four different minutes and the results are put together"""
    return [0] if k in (0, 390) else [int(round(k * i / PHASES)) for i in range(PHASES)]


def trades(D: list, k: int, src: str, classes: tuple, rule: str = "first", recaps: bool = False, p: int = 0) -> list:
    """rule first: one trade per share per day, at the first list that holds a story with a direction (stories of the same list are netted). rule every: every such list is its own trade"""
    from src import real_cost as RC
    sig = {}
    for d in D:
        dr = d.get("cdir") if src == "claude" else d["gdir"]
        if d["t"] is None or not dr or d["cls"] not in classes or (d["recap"] and not recaps) or not len(bars(d["tk"])): continue
        days = tdays(d["tk"]); kn = known(d["t"], k, days, p)
        if d.get("seen") is not None and (kn is None or d["seen"] + pd.Timedelta(minutes=LAG) < kn): kn = d["seen"] + pd.Timedelta(minutes=LAG)      # the listener held it earlier than any list
        e = enter(kn, days) if kn is not None else None
        if e is None or e - d["t"] > pd.Timedelta(days=4): continue      # older than 4 days at the next open: not traded
        sig.setdefault((d["tk"], e.strftime("%Y-%m-%d")), {}).setdefault(e, []).append((dr, d))
    out = []
    for (tk, day), E in sorted(sig.items()):
        for e0 in sorted(E):
            dr = int(np.sign(sum(x[0] for x in E[e0])))
            if dr == 0: continue
            s = bars(tk); cl = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(day) - 1); a = s[e0: e0 + pd.Timedelta(minutes=5)]; b = s[e0: cl]
            if not len(a) or not len(b) or b.index[-1] <= a.index[0] or b.index[-1] < cl - pd.Timedelta(minutes=10): continue      # no price at the entry, or the session is not finished in the file
            pin = float(a.iloc[0]); pout = float(b.iloc[-1]); size = ACCOUNT if dr > 0 else ACCOUNT / 2; sh = math.floor(size / pin)
            if sh <= 0: continue
            amt = sh * pin; cost = RC.round_trip(pin, pout, size, short=(dr < 0))[0] + 2 * RC.SPREAD_BP["stock"] / 1e4 * amt; raw = (pout / pin - 1.0) * 1e4; cbp = cost / amt * 1e4; first = min(E[e0], key=lambda x: x[1]["t"])[1]
            out.append(dict(tk=tk, day=day, entry=a.index[0], dr=dr, raw=raw, cbp=cbp, bp=dr * raw - cbp, usd=dr * (pout - pin) * sh - cost, wait=(a.index[0] - first["t"]).total_seconds() / 60.0, insess=_part(first, tdays(tk)) == "in the session", head=first["head"], n=len(E[e0])))
            if rule == "first": break
    return out


def mixes(T: list) -> float:
    """the share of 2,000 mixes, in which the direction of each share-day is a coin toss, whose average after cost is as good or better"""
    if not T: return float("nan")
    key = sorted({(t["tk"], t["day"]) for t in T}); ix = np.array([key.index((t["tk"], t["day"])) for t in T]); raw = np.array([t["raw"] * t["dr"] for t in T]); c = np.array([t["cbp"] for t in T]); obs = float(np.mean([t["bp"] for t in T]))
    sg = np.random.RandomState(SEED).choice((1.0, -1.0), size=(MIXES, len(key)))[:, ix]; return float(((sg * raw - c).mean(axis=1) >= obs - 1e-9).mean())


def best_x(D: list, P):
    """WHICH X IS RIGHT. Every X from 5 to 390 minutes in steps of 5. Score of an X = US$ per share-day from the trades, less what its lists cost (searches paid). No X is given: the run names it."""
    src = "claude" if any(d.get("cdir") for d in D) else "gemini"; rows = {}; keys = set()
    print(f"   trying {len(XS)} values of X ...", flush=True)
    for x in XS:
        PH = phases(x); acc = {}
        for p in PH:
            for t in trades(D, x, src, ("business",), "first", p=p): acc[(t["day"], t["tk"])] = acc.get((t["day"], t["tk"]), 0.0) + t["usd"] / len(PH)
        rows[x] = acc; keys |= set(acc)
    P(""); P(f"4. WHICH X IS RIGHT. No X is given. Every X from {XS[0]} to {XS[-1]} minutes in steps of 5 is tried ({len(XS)} values), each with {PHASES} starting minutes. Direction: " + ("Claude, blind" if src == "claude" else "GEMINI'S OWN (Claude has not read the headlines yet), so the most that could be there") + "; business stories; one trade per share per day.")
    P("   Score of an X = US$ per share-day from its trades, less what its lists cost for that share-day (tokens and searches, searches at the paid price).")
    keys = sorted(keys); n = len(keys)
    if n < 2: P("   Not enough trades to compare."); return
    M = np.array([[rows[x].get(k, 0.0) for k in keys] for x in XS]); cost = np.array([float(np.mean([lists(x, p=p) for p in phases(x)])) * (Q_USD + Q_SEARCHES * SEARCH_USD) for x in XS]); sc = M.mean(axis=1) - cost
    pick = lambda v: len(v) - 1 - int(np.argmax(v[::-1]))      # the best score; between equal scores the larger X (fewer lists)
    b = pick(sc); order = np.argsort(-sc)[:5]; days = sorted({k[0] for k in keys}); h = set(days[: (len(days) + 1) // 2]); m1 = np.array([k[0] in h for k in keys])
    P(f"   Best X on all {n} share-days: X = {XS[b]} minutes, US${sc[b]:+,.0f} a share-day. The five best: " + ", ".join(f"{XS[i]} (US${sc[i]:+,.0f})" for i in order) + f". The worst: X = {XS[int(np.argmin(sc))]} (US${sc.min():+,.0f}).")
    if m1.any() and (~m1).any():
        s1 = M[:, m1].mean(axis=1) - cost; s2 = M[:, ~m1].mean(axis=1) - cost; a = pick(s1); c = pick(s2)
        P(f"   Chosen on the earlier half of the days: X = {XS[a]}. On the later half that X gives US${s2[a]:+,.0f} a share-day; the best X of the later half is {XS[c]} with US${s2[c]:+,.0f}.")
    rng = np.random.RandomState(SEED); best = [XS[pick(M[:, rng.randint(0, n, n)].mean(axis=1) - cost)] for _ in range(1000)]; cut = [(5, 30), (35, 60), (65, 120), (125, 240), (245, 390)]
    P("   How sure: the share-days are drawn again 1,000 times and the best X is taken each time. The best X fell in: " + "; ".join(f"{lo} to {hi} minutes: {100.0 * sum(lo <= v <= hi for v in best) / 1000:.0f}%" for lo, hi in cut) + ".")
    top = max(cut, key=lambda r: sum(r[0] <= v <= r[1] for v in best)); share = sum(top[0] <= v <= top[1] for v in best) / 1000
    if n < MIN_DAYS: P(f"   -> X CANNOT BE NAMED YET: {n} share-days carry a trade and the limit set before the run is {MIN_DAYS}. The numbers above are a first look.")
    elif sc[b] <= 0: P(f"   -> NO X PAYS: the best X loses money after cost. The lists are then worth their cost as information, not as a trading rule.")
    elif share < 0.6: P(f"   -> X IS NOT PINNED DOWN: no range holds 60% of the draws. Inside the range where the scores are the same within luck, the largest X is taken (fewest lists). Best single value: {XS[b]}.")
    else: P(f"   -> THE ANSWER: X = {XS[b]} minutes (range {top[0]} to {top[1]} in {share:.0%} of the draws). Confirmed only by the forward record.")


def _part(d: dict, days: list) -> str:
    day = d["t"].strftime("%Y-%m-%d"); m = d["t"].hour * 60 + d["t"].minute
    return "a day without a session" if day not in days else "before the open" if m < 570 else "in the session" if m < close_min(day) else "after the close"


def cmd_run():
    from src import minute_moves as M
    S = stories()
    if not S: raise SystemExit(f"no story found in {QUIZF}, {BACK} or {LOG}")
    D = distinct(S); note = label(D); stocks = sorted({d["tk"] for d in D}); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    print(f"Reading the minute prices of {len(stocks)} shares (free; Yahoo, 4 small requests a share) ...", flush=True)
    for tk in stocks: tdays(tk)
    ng = sum(s["src"] == "Gemini" for s in S); nl = len(S) - ng
    P(""); P(f"NEWS BACKTEST, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Gemini: {ng:,} story lines that came with a search. Listener: {nl} items for the pool shares. Together, each story once: {len(D)} stories of {len(stocks)} shares "
             f"({sum(d['src'] == 'Gemini' for d in D)} from Gemini only, {sum(d['src'] == 'listener' for d in D)} from the listener only, {sum(d['src'] == 'both' for d in D)} from both). {note}.")
    # ---- 1. with and without a price jump
    TR = {tk: [t for t, _v in M.triggers(bars(tk), 2.0, 5)] if len(bars(tk)) else [] for tk in stocks}
    for d in D:
        days = tdays(d["tk"]); tr = TR[d["tk"]]
        if not days: d["j"] = "no prices stored"; continue
        if d["t"] is not None:
            t = d["t"]; end = t + pd.Timedelta(minutes=60); day = t.strftime("%Y-%m-%d")
            if t < bars(d["tk"]).index.min() - pd.Timedelta(days=1): d["j"] = "no prices stored"; continue
            if not (4 <= t.hour < 20) or day not in days:
                nd = next((x for x in days if x > day or (x == day and t.hour < 4)), None); end = max(end, pd.Timestamp(f"{nd} 09:35", tz=NY)) if nd else end
            d["j"] = "with a price jump" if any(t - pd.Timedelta(minutes=5) <= x <= end for x in tr) else "without a price jump"
        else: d["j"] = "no prices stored" if d["day"] not in days else "without a price jump" if not any(x.strftime("%Y-%m-%d") == d["day"] for x in tr) else "time unknown on a day with a jump"
    P(""); P("1. STORIES WITH AND WITHOUT A PRICE JUMP (a jump = 2% within 5 minutes, from 5 minutes before the story to 60 minutes after it)"); P("   | | stories | touch the business | analyst's opinion | other |"); P("   |---|---|---|---|---|")
    for j in ("with a price jump", "without a price jump", "time unknown on a day with a jump", "no prices stored"):
        X = [d for d in D if d.get("j") == j]
        if X: P(f"   | {j} | {len(X)} | {sum(d['cls'] == 'business' for d in X)} | {sum(d['cls'] == 'analyst' for d in X)} | {sum(d['cls'] == 'other' for d in X)} |")
    TM = [d for d in D if d["t"] is not None and d.get("j") != "no prices stored"]
    P(""); P("   When the stories with a clock time were published (New York time):"); P("   | | stories | touch the business | analyst's opinion | other |"); P("   |---|---|---|---|---|")
    for p in ("before the open", "in the session", "after the close", "a day without a session"):
        X = [d for d in TM if _part(d, tdays(d["tk"])) == p]; P(f"   | {p} | {len(X)} | {sum(d['cls'] == 'business' for d in X)} | {sum(d['cls'] == 'analyst' for d in X)} | {sum(d['cls'] == 'other' for d in X)} |")
    # ---- 2. the softer price trigger
    INS = [d for d in TM if d["cls"] == "business" and _part(d, tdays(d["tk"])) == "in the session" and d["t"].hour * 60 + d["t"].minute < close_min(d["t"].strftime("%Y-%m-%d")) - 30]; sdays = sum(len(tdays(tk)) for tk in stocks)
    P(""); P(f"2. A SOFTER PRICE TRIGGER AS A FREE ALARM. {len(INS)} business stories were published inside the session (30 minutes or more before the close). How many are followed, within 30 minutes, by a move of this size within 5 minutes; and how often that move happens anyway.")
    P("   | move within 5 minutes | stories followed by it | it fires, per share per session | extra lists a day if 20 shares are watched |"); P("   |---|---|---|---|")
    for th in (0.5, 0.75, 1.0, 1.5, 2.0):
        T2 = {tk: [t for t, _v in M.triggers(bars(tk), th, 5) if 575 <= t.hour * 60 + t.minute < 960] if len(bars(tk)) else [] for tk in stocks}
        hit = sum(any(d["t"] - pd.Timedelta(minutes=5) <= x <= d["t"] + pd.Timedelta(minutes=30) for x in T2[d["tk"]]) for d in INS); fires = sum(len(v) for v in T2.values())
        P(f"   | {th:.2f}% | {hit} of {len(INS)} | {fires / sdays if sdays else float('nan'):.2f} | {20 * fires / sdays if sdays else float('nan'):.0f} |")
    # ---- 3. trading on the lists
    P(""); P("3. TRADING ON THE LISTS. In at the first minute price after the list, out at the session's last price. Long US$70,000, short US$35,000 in the share. After fees and spread. bp = hundredths of a percent of the amount traded.")
    P(f"   Each K is run with its lists started at {PHASES} different minutes after 09:25 and the results are put together, so that no K wins by the luck of where its lists fall. Luck check: the direction of each share-day is a coin toss, {MIXES:,} times.")
    P(f"   A list = one question to {HIST_MODEL}: {Q_USD * 100:.2f} cents of tokens and {Q_SEARCHES} searches (measured, TRACK 3.170). A search is free inside the month's 5,000 and costs {SEARCH_USD * 100:.1f} cents past them.")
    both = [d for d in D if d.get("cdir") and d["gdir"]]
    if both: P(f"   Claude and Gemini both give up or down on {len(both)} stories; they agree on {sum(d['cdir'] == d['gdir'] for d in both)}.")
    BT = [d for d in TM if d["cls"] == "business"]; P(f"   Of {len(BT)} business stories with a clock time, {sum(_part(d, tdays(d['tk'])) != 'in the session' for d in BT)} were published outside the session.")
    for src, name in (("claude", "DIRECTION BY CLAUDE (blind)"), ("gemini", "DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there)")):
        if src == "claude" and not any(d.get("cdir") for d in D): P(""); P(f"   {name}: no headline is read yet. Run: python -m src.news_backtest read --max-usd 1"); continue
        for classes, rule, cn in ((("business",), "first", "business stories; one trade per share per day"), (("business", "analyst", "other"), "first", "every kind of story; one trade per share per day"), (("business",), "every", "business stories; every list with a new story is its own trade")):
            P(""); P(f"   {name}; {cn}; headlines that report a price move left out")
            P("   | minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session, US$: searches free / paid | US$ a trade, less the paid lists |"); P("   |---|---|---|---|---|---|---|---|---|---|---|---|")
            for k in KS:
                PH = phases(k); T = [t for p in PH for t in trades(D, k, src, classes, rule, p=p)]; nm = "0 (known at once)" if k == 0 else f"{k} (one list a day)" if k == 390 else str(k); n = float(np.mean([lists(k, p=p) for p in PH]))
                if not T: P(f"   | {nm} | {n:.1f} | 0 | | | | | | | | | |"); continue
                dd = sorted({t["day"] for t in T}); h = set(dd[: (len(dd) + 1) // 2]); A = [t["bp"] for t in T if t["day"] in h]; B = [t["bp"] for t in T if t["day"] not in h]; usd = sum(t["usd"] for t in T) / len(PH); W_ = [t["wait"] for t in T if t["insess"]]; c1 = n * Q_USD; c2 = n * (Q_USD + Q_SEARCHES * SEARCH_USD)
                P(f"   | {nm} | {('n/a' if k == 0 else format(n, '.1f'))} | {len(T) / len(PH):.1f} | {np.mean([t['bp'] for t in T]):+.1f} | {np.mean(A):+.1f} | {(format(np.mean(B), '+.1f') if B else 'n/a')} | {100.0 * sum(t['bp'] > 0 for t in T) / len(T):.0f}% | {usd:+,.0f} | {(format(np.median(W_), '.0f') if W_ else 'n/a')} | {mixes(T):.1%} | {c1:.2f} / {c2:.2f} | {usd / (len(T) / len(PH)) - c2:+,.0f} |")
            T0 = trades(D, 60, src, classes, "first"); nd = len({(t["tk"], t["day"]) for t in T0})
            P(f"   -> {nd} share-days carry a trade. " + (f"TOO FEW TO JUDGE: the limit set before the run is {MIN_DAYS}. This is a first look, not a verdict." if nd < MIN_DAYS else "Enough share-days for a verdict by the rule of TRACK 3.171."))
    best_x(D, P)
    P(""); P("WHAT THIS CANNOT SHOW. (1) A headline found days later can be worded with the outcome, and Google ranks what turned out to matter: read every number as the most that could be there. (2) It takes for granted that a list returns what was published up to the minute it is asked; "
             "that is not measured yet (the freshness test). (3) Gemini's times were checked on four stories only. The forward record decides.")
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("# News backtest: trading on the news lists, and the minutes between two lists\n\nFixed in TRACK 3.171 (28 Dec 2026) before the first run. Free: no question is sent to Gemini. Every run replaces this file.\n\n" + "\n".join(("\n" if x.startswith("   | ") and i and not L[i - 1].startswith("   |") and L[i - 1].strip() else "") + (x[3:] if x.startswith("   |") else x.strip()) for i, x in enumerate(L)) + "\n", encoding="utf-8"); print(f"-> {DOC}")


def cmd_read(max_usd: float):
    """Claude reads every headline once, knowing nothing of what followed"""
    from src import gemini_watch as W
    D = distinct(stories()); have = {r.get("head", "") for r in _jl(READS)}; todo = [d for d in D if d["head"][:150] not in have]; spent = 0.0; done = 0
    print(f"{len(D)} different stories; {len(todo)} headlines not read yet. Model {READ_MODEL}, 15 headlines a request, about {max(1, math.ceil(len(todo) / 15))} requests. It stops by itself; limit US${max_usd:.2f}.", flush=True)
    if not todo: return
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip(): raise SystemExit("ANTHROPIC_API_KEY is not set in this window. Type it yourself:  export ANTHROPIC_API_KEY=...   (leave that line out when you paste output). Then run the same command again.")
    from anthropic import Anthropic
    system = ("You read news headlines about listed companies for a trader. Judge every headline ONLY from its own words. You do not know what happened afterwards and you must not guess it. For each headline give: "
              "dir = the direction in which this news by itself should push that company's share during the rest of the same trading day: up, down or none; "
              "cls = business if it states a new fact or action about results, filings, customers and orders, financing, supply, credit rating, laws or government action, investigations, management, or a rival's concrete win; analyst if it is an analyst's rating, target price or fair value; "
              "other for everything else (a recap of a price move, opinion, a law firm's advert, a routine insider form, marketing, a minor update); conf = how sure you are of dir, 0 to 1; recap = true if the headline itself reports how the share price moved. "
              'Answer ONLY with a JSON list, one object per headline, in the same order: [{"n": 1, "dir": "down", "cls": "business", "conf": 0.7, "recap": false}]')
    client = Anthropic()
    for i in range(0, len(todo), 15):
        B = todo[i:i + 15]; body = "\n".join(f"{j + 1}. [{W.NAMES.get(d['tk'], d['tk'])}, ticker {d['tk']}] {d['head']}" for j, d in enumerate(B))
        try:
            r = client.messages.create(model=READ_MODEL, max_tokens=4000, system=system, messages=[{"role": "user", "content": body}]); text = "".join(b.text for b in r.content if b.type == "text"); J = json.loads(text[text.find("["): text.rfind("]") + 1])
            cost = (r.usage.input_tokens * READ_PRICE[0] + r.usage.output_tokens * READ_PRICE[1]) / 1e6; spent += cost
        except Exception as e: print(f"  request {i // 15 + 1}: not read ({type(e).__name__}: {str(e)[:160]}); run the command again to read these", flush=True); continue
        G.mkdir(parents=True, exist_ok=True)
        with READS.open("a", encoding="utf-8") as f:
            for j, d in enumerate(B):
                x = next((o for o in J if isinstance(o, dict) and str(o.get("n", "")) == str(j + 1)), None)
                if x is None: continue
                f.write(json.dumps(dict(head=d["head"][:150], tk=d["tk"], dir=str(x.get("dir", "none")).lower(), cls=str(x.get("cls", "other")).lower(), conf=x.get("conf"), recap=bool(x.get("recap")), model=READ_MODEL, prompt=READ_V, at=datetime.now(timezone.utc).isoformat(timespec="seconds")), ensure_ascii=False) + "\n"); done += 1
        print(f"  request {i // 15 + 1}: {len(B)} headlines read, US${cost:.3f}; so far US${spent:.2f}", flush=True)
        if spent > max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f}. Run again with a higher --max-usd to read the rest."); break
    print(f"{done} headlines read, US${spent:.2f} by Anthropic's list price. -> {READS}. Now: python -m src.news_backtest run")


def cmd_backfill(max_usd: float):
    """PAID (Gemini): the news of every pool share for every session with stored minute prices. One question a share a session, the watcher's list question as it passed the quiz, window = from the close before to this close"""
    from src import gemini_watch as W
    print(f"Listing the sessions with stored minute prices of the {len(W.POOL)} pool shares ...", flush=True); now = pd.Timestamp.now(tz=NY); allq = []
    for tk in W.POOL:
        days = tdays(tk)
        for i, d in enumerate(days):
            end = pd.Timestamp(f"{d} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(d))
            if end + pd.Timedelta(minutes=30) > now: continue      # a session that is not finished is not asked
            if i > 0: p = days[i - 1]; start = pd.Timestamp(f"{p} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(p))
            else: start = end - pd.Timedelta(days=3 if end.dayofweek == 0 else 1); start = start.replace(hour=16, minute=0)
            allq.append((tk, d, start.strftime("%Y-%m-%d %H:%M"), end.strftime("%Y-%m-%d %H:%M")))
    allq.sort(); random.Random(SEED).shuffle(allq); old = _jl(BACK); ok = {(a.get("tk"), a.get("day")) for a in old if a.get("searched")}; tried = Counter((a.get("tk"), a.get("day")) for a in old)
    todo = [q for q in allq if (q[0], q[1]) not in ok and tried[(q[0], q[1])] < 2]; u = W.usage(); left = max(0, W.FREE_Q - u["mon_q"])
    print(f"\nTHE HISTORY OF NEWS: {len(allq)} questions in all (one a share a session), {len(allq) - len(todo)} done, {len(todo)} to ask. Model {HIST_MODEL}.")
    print(f"  Quote for the {len(todo)}: tokens about US${len(todo) * Q_USD:.2f} ({Q_USD * 100:.2f} cents a question, measured); about {len(todo) * Q_SEARCHES:,.0f} searches ({Q_SEARCHES} a question, measured); about {len(todo) * Q_SECS / 3600:.1f} hours ({Q_SECS} seconds a question, measured).")
    print(f"  This month's searches so far: {u['mon_q']:,} of {W.FREE_Q:,} free; {left:,} left = about {left / Q_SEARCHES:.0f} questions. It never pays for a search: it stops when the free ones are used. Google allows 1,500 searches a day.")
    if max_usd <= 0: print("  NOTHING SENT. To ask, after the top-up:  caffeinate -dims python -m src.news_backtest backfill --max-usd 12   (stops by itself at the limit; goes on where it stopped; safe to stop with Ctrl+C)"); return
    if not todo: print("  Nothing left to ask."); return
    W.WAIT["s"] = 300; spent = 0.0; fails = 0; done = 0; nq = 0; t0 = time.time()
    for i, (tk, d, start, end) in enumerate(todo, 1):
        if W.usage()["mon_q"] >= W.FREE_Q - 20: print("  STOPPED: this month's free searches are used. Run the same command again after the 1st; it goes on where it stopped."); break
        text = W.quiz_text(dict(kind="sweep", name=tk, start=start, end=end)); tq = time.time(); out = W.ask(text, "test", f"HISTORY {tk} {d}", model=HIST_MODEL)
        if out is None: time.sleep(5); out = W.ask(text, "test", f"HISTORY {tk} {d}", model=HIST_MODEL)      # a time-out or a busy server: one more try
        if out is None:
            fails += 1; print(f"  {i} of {len(todo)}: {tk} {d}: NOT answered (asked twice)", flush=True)
            if fails >= 3: print("  STOPPED: three questions in a row were not answered. If the line above says 402 or 429: the credit is used or Google's limit of 1,500 searches a day is reached. Run the same command again later; it goes on where it stopped."); break
            continue
        fails = 0; ans, S, row = out; cost = float(row.get("cost_tokens_usd") or 0); spent += cost; done += 1; nq += int(row.get("n_queries") or 0)
        W._add(BACK, dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), tk=tk, day=d, start=start, end=end, model=HIST_MODEL, question=text, answer=str(ans)[:30000], searched=bool(row.get("searched")), n_queries=int(row.get("n_queries") or 0), cost_tokens_usd=round(cost, 6), secs=round(time.time() - tq, 1)))
        print(f"  {i} of {len(todo)}: {tk} {d}: {len(S)} stories, {int(row.get('n_queries') or 0)} searches" + ("" if row.get("searched") else " (NO SEARCH: kept, not used)") + f", {time.time() - tq:.0f} seconds; so far US${spent:.2f} and {nq:,} searches; about {(len(todo) - i) * (time.time() - t0) / i / 60:.0f} minutes left", flush=True)
        if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f} (--max-usd). Run again with a new limit to go on."); break
        time.sleep(1)
    print(f"\n{done} questions answered, {nq:,} searches, tokens US${spent:.2f} by this file's price table (Google's spend page shows the real charge), {(time.time() - t0) / 60:.0f} minutes. -> {BACK}")
    print("Now:  python -m src.news_backtest read --max-usd 3     then:  python -m src.news_backtest run")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run", "read", "backfill"]); ap.add_argument("--max-usd", type=float, default=None); a = ap.parse_args()
    cmd_run() if a.cmd == "run" else cmd_read(1.0 if a.max_usd is None else a.max_usd) if a.cmd == "read" else cmd_backfill(0.0 if a.max_usd is None else a.max_usd)
