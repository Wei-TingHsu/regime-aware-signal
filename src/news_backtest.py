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
    python -m src.news_backtest backfill --max-usd 12   # PAID (Gemini): asks it, stops at the limit, goes on where it stopped; --keep 550 leaves that many of the month's free searches
    python -m src.news_backtest fresh --max-usd 0.7     # PAID (Gemini): during a US session, the live list for three names every 60 minutes until the close
    python -m src.news_backtest fresh --check --max-usd 0.7   # PAID (Gemini), 20 hours or more later: the same windows asked again, and the verdict FRESH / NOT FRESH
    python -m src.news_backtest group --max-usd 0.8     # PAID (Gemini): several companies in one question against one company a question
    python -m src.news_backtest press                   # free: the press of the past from the index's files: what is on file, what is missing; no result
    python -m src.news_backtest press --read --max-usd 6   # Claude reads the stories' headlines once, blind (Anthropic credit; about 0.12 cent a headline)
    python -m src.news_backtest press --verdict         # free: THE TEST THAT IS READ ONCE (direction, long only, kind of news, size of the effect)
    python -m src.news_backtest readers                 # free: THE PRICE EXAM of the readers (which model's 'fundamental' marks news that moves a share) and of the 13 kinds
"""
from __future__ import annotations
import argparse, json, math, os, random, re, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

NY = "America/New_York"; G = Path("data_provenance/gemini"); QUIZF = G / "quiz_answers.jsonl"; BACK = G / "backfill.jsonl"; READS = G / "story_reads.jsonl"; FRESHF = G / "fresh.jsonl"; GROUPF = G / "group.jsonl"; LOG = Path("data_provenance/live/events.jsonl"); DOC = Path("docs/news_backtest.md"); CHAT = Path("docs/quiet_news_check.md")
QTK = {"q01": "NVDA", "q02": "NVDA", "q03": "NVDA", "q05": "NVDA", "q06": "NVDA", "q07": "NVDA", "q08": "ORCL", "q09": "MU"}      # the quiz question -> the share (OpenAI has no share price; the traps and the live question are left out)
KS = [0, 5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 390]; XS = list(range(5, 391, 5)); EARLY = {"2026-11-27", "2026-12-24"}; ACCOUNT = 70_000.0; MIXES = 2000; SEED = 20261228; MIN_DAYS = 30; LIST0 = 565; LAG = 2; PHASES = 4      # the first list at 09:25 New York; 2 minutes for the answer (65 to 69 seconds measured) and the reading
Q_USD, Q_SEARCHES, Q_SECS, SEARCH_USD = 0.044, 9.5, 84, 0.014      # one question to gemini-4-carbon as measured on the 32 history questions of 29 Dec; EVERY search of a Gemini 4 model is billed at 1.4 cents (the founder's bill of 29 Dec, TRACK 3.173): about 18 cents a question
KEEP = 550; FRESH_HOURS = 2; FRESH_NAMES = "NVDA,MU,ORCL"; GROUP_SHARES = ["NVDA", "MU", "ORCL", "AMD", "AVGO", "TSM", "MSFT", "GOOG"]; HOLIDAYS = {"2026-12-25", "2027-01-01", "2027-01-18"}
HIST_MODEL = "gemini-4-carbon"; READ_MODEL = "claude-sonnet-5"; READ_PRICE = (2.0, 10.0); READ_V = "headline-v1-2026-12-28"      # US$ per million tokens in and out (Anthropic's list, read 28 Dec 2026); the model's knowledge ends in January 2026: it cannot know December's prices
STOP = set("the a an of to in on for and or as at by with from its it is are was be has have will after amid over into than that this their new says say said report reports reported news stock stocks share shares price nvidia nvda oracle orcl micron mu openai company companies inc corp us u.s ai chip chips chipmaker maker tech big more first up down fall falls fell rise rises rose drop drops dropped jump jumps surge surges plunge plunges slide slides ceo form items".split())
MOVE = re.compile(r"\b(slide|slides|slid|fall|falls|fell|drop|drops|dropped|sink|sinks|tumble|tumbles|plunge|plunges|soar|soars|rally|rallies|climb|climbs|dip|dips|whipsaw|selloff|sell-off|shares (rise|jump|surge|gain)|stock (rises|jumps|surges|gains))\b", re.I)
ANALYST = re.compile(r"price target|downgrad|upgrad|initiates coverage|fair value|overweight|outperform|equal weight|buy rating|trims nvidia|upside for", re.I)
HAND = {"Nvidia 10-Q reveals": "business", "Board letter to Senator Booker": "business", "Nvidia proposes new business model": "business", "Leaked memo reveals CEO": "business", "Jensen Huang promises changes": "business", "Nvidia core Southeast Asia distributor": "business", "Senator Whitehouse questions": "business",
        "Oracle Files Form 8-K": "business", "Oracle Corporation Files Form 10-Q": "business", "Oracle AI cloud backlog": "business"}      # headlines my reading of 27 Dec had put under another line of the same story; used only until Claude has read them


def _nowny(): return pd.Timestamp.now(tz=NY)
def gemini_off() -> bool:
    """29 Dec 2026 (TRACK 3.173): Gemini is switched off on purpose (the file data_provenance/gemini/off.json). While it is, no paid Gemini command sends anything"""
    f = G / "off.json"
    if not f.exists(): return False
    try: o = json.loads(f.read_text())
    except Exception: o = {}
    print(f"SWITCHED OFF since {o.get('since', '29 Dec 2026')}: {o.get('why', 'every search of a Gemini 4 model is billed')}. Nothing is sent to Gemini. (To switch it on again the founder deletes {f}; the spending limits must first count the searches.)"); return True


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try: out.append(json.loads(ln))
            except Exception: pass
    return out


_SW = {}
def _stopwords() -> set:
    """words that do not tell one story from another: the joining words, and every word of a watched company's own name ('Texas Instruments' in two headlines does not make them the same story; found on 29 Dec, TRACK 3.172)"""
    if "s" not in _SW:
        from src import gemini_watch as W
        _SW["s"] = STOP | {w for k, v in W.NAMES.items() for w in re.findall(r"[a-z0-9]+", (str(v) + " " + str(k)).lower())}
    return _SW["s"]
def _tok(text: str) -> set: return {w for w in re.findall(r"[a-z0-9$&\-\.]+", str(text).lower().replace("'s", "").replace("\u2019s", "")) if w not in _stopwords() and len(w) > 2}
def _same(a: set, b: set) -> bool:
    """two headlines are the same story: 3 key words in common, or 2 that are half of the shorter one (the rule of distinct())"""
    i = len(a & b); return i >= 3 or (i >= 2 and i / max(1, min(len(a), len(b))) >= 0.5)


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
    tok = lambda s: _tok(s["head"] + " " + s["words"])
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


def trades(D: list, k: int, src: str, classes: tuple, rule: str = "first", recaps: bool = False, p: int = 0, conf: float = 0.0, side: int = 0, pool: bool = False, hold: int = 0) -> list:
    """rule first: one trade per share per day, at the first list that holds a story with a direction (stories of the same list are netted). rule every: every such list is its own trade"""
    from src import real_cost as RC
    sig = {}
    for d in D:
        dr = d.get("cdir") if src == "claude" else d["gdir"]
        if d["t"] is None or not dr or d["cls"] not in classes or (d["recap"] and not recaps) or not len(bars(d["tk"])): continue
        if side and dr != side: continue      # a trader who takes one side only does not see the other side's stories
        if conf and src == "claude" and not (isinstance(d.get("conf"), (int, float)) and d["conf"] >= conf): continue      # Claude's own sureness of the direction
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
            s = bars(tk); cl = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(day) - 1); a = s[e0: e0 + pd.Timedelta(minutes=5)]; end = min(cl, e0 + pd.Timedelta(minutes=hold)) if hold else cl; b = s[e0: end]      # hold: out after that many minutes (at the close if it comes first)
            if not len(a) or not len(b) or b.index[-1] <= a.index[0] or b.index[-1] < end - pd.Timedelta(minutes=10): continue      # no price at the entry, or the session is not finished in the file
            pin = float(a.iloc[0]); pout = float(b.iloc[-1]); size = ACCOUNT if dr > 0 else ACCOUNT / 2; sh = math.floor(size / pin)
            if sh <= 0: continue
            amt = sh * pin; cost = RC.round_trip(pin, pout, size, short=(dr < 0))[0] + 2 * RC.SPREAD_BP["stock"] / 1e4 * amt; raw = (pout / pin - 1.0) * 1e4; cbp = cost / amt * 1e4; first = min(E[e0], key=lambda x: x[1]["t"])[1]
            out.append(dict(tk=tk, day=day, entry=a.index[0], dr=dr, raw=raw, cbp=cbp, bp=dr * raw - cbp, usd=dr * (pout - pin) * sh - cost, wait=(a.index[0] - first["t"]).total_seconds() / 60.0, insess=_part(first, tdays(tk)) == "in the session", head=first["head"], n=len(E[e0])))
            if pool:      # what the other pool shares did over the same minutes
                px = pool_px(); oth = [c for c in px.columns if c != tk]; r0 = px.loc[a.index[0], oth] if a.index[0] in px.index else None; r1 = px.loc[b.index[-1], oth] if b.index[-1] in px.index else None
                pm = float((r1 / r0 - 1.0).mean() * 1e4) if r0 is not None and r1 is not None else float("nan"); out[-1]["pool"] = pm; out[-1]["xbp"] = dr * (raw - pm) - cbp
            if rule == "first": break
    return out


_PX = {}
def pool_px() -> pd.DataFrame:
    """the minute prices of all pool shares side by side (a gap of up to 5 minutes takes the last price)"""
    if "px" not in _PX:
        from src import gemini_watch as W
        _PX["px"] = pd.DataFrame({tk: bars(tk) for tk in W.POOL if len(bars(tk))}).sort_index().ffill(limit=5)
    return _PX["px"]


def flips(T: list) -> float:
    """for trades of ONE side a coin toss on the direction says nothing. The question is whether the share beat the other pool shares over the same minutes: the sign of each share-day's difference is tossed 2,000 times; the share of tosses as good or better"""
    T = [t for t in T if t.get("pool") == t.get("pool") and t.get("pool") is not None]
    if not T: return float("nan")
    key = sorted({(t["tk"], t["day"]) for t in T}); ix = np.array([key.index((t["tk"], t["day"])) for t in T]); x = np.array([t["dr"] * (t["raw"] - t["pool"]) for t in T]); c = np.array([t["cbp"] for t in T]); obs = float(np.mean(x - c))
    sg = np.random.RandomState(SEED).choice((1.0, -1.0), size=(MIXES, len(key)))[:, ix]; return float(((sg * x - c).mean(axis=1) >= obs - 1e-9).mean())


def mixes(T: list) -> float:
    """the share of 2,000 mixes, in which the direction of each share-day is a coin toss, whose average after cost is as good or better"""
    if not T: return float("nan")
    key = sorted({(t["tk"], t["day"]) for t in T}); ix = np.array([key.index((t["tk"], t["day"])) for t in T]); raw = np.array([t["raw"] * t["dr"] for t in T]); c = np.array([t["cbp"] for t in T]); obs = float(np.mean([t["bp"] for t in T]))
    sg = np.random.RandomState(SEED).choice((1.0, -1.0), size=(MIXES, len(key)))[:, ix]; return float(((sg * raw - c).mean(axis=1) >= obs - 1e-9).mean())


def sides(D: list, P):
    """the founder, 29 Dec: 'does this suggest that subjective traders only do the long positions can have a good chance of rolling up the snow ball?' Fixed in TRACK 3.172 before its first run"""
    if not any(d.get("cdir") for d in D): return
    print("   reading the minute prices of all pool shares for the comparison ...", flush=True); pool_px()
    P(""); P("3b. UP ONLY AND DOWN ONLY. A trader who acts only on stories Claude read as up (long US$70,000), and one who acts only on stories read as down (short US$35,000). Business stories, one trade per share per day, Claude's direction.")
    P("   'against the pool' = the same trade less what the other pool shares did over the same minutes: it takes out a day on which everything rose or fell. 'by chance' = how often a toss of that difference's sign does as well. Sureness = Claude's own number for its direction (0 to 1).")
    for k in (20, 60, 390):
        P(""); P(f"   A list every {k} minutes" + (" (one list a day)" if k == 390 else ""))
        P("   | Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |"); P("   |---|---|---|---|---|---|---|---|---|---|---|")
        for cf in (0.0, 0.5, 0.6, 0.7):
            cells = []
            for sd in (1, -1):
                PH = phases(k); T = [t for p in PH for t in trades(D, k, "claude", ("business",), "first", p=p, conf=cf, side=sd, pool=True)]; X = [t["xbp"] for t in T if t.get("xbp") == t.get("xbp")]
                cells.append(f"{len(T) / len(PH):.1f} | {np.mean([t['bp'] for t in T]):+.1f} | {(format(np.mean(X), '+.1f') if X else 'n/a')} | {100.0 * sum(t['bp'] > 0 for t in T) / len(T):.0f}% | {flips(T):.1%}" if T else "0 | | | | ")
            P(f"   | {'any' if not cf else format(cf, '.1f') + ' or more'} | {cells[0]} | {cells[1]} |")
    P(f"   -> Read it with the same limit: a row with fewer than {MIN_DAYS} trades is a first look. A side 'gains' only if it is above 0 AGAINST THE POOL and does so by chance in under 5% of the tosses.")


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
    P("   Score of an X = US$ per share-day from its trades, less what its lists cost for that share-day (tokens and searches at the billed price).")
    keys = sorted(keys); n = len(keys)
    if n < 2: P("   Not enough trades to compare."); return
    M = np.array([[rows[x].get(k, 0.0) for k in keys] for x in XS]); cost = np.array([float(np.mean([lists(x, p=p) for p in phases(x)])) * (Q_USD + Q_SEARCHES * SEARCH_USD) for x in XS]); sc = M.mean(axis=1) - cost
    pick = lambda v: len(v) - 1 - int(np.argmax(v[::-1]))      # the best score; between equal scores the larger X (fewer lists)
    nd = int(((M.max(axis=0) - M.min(axis=0)) > 1.0).sum())      # share-days on which the trade's result depends on X at all (more than US$1 between the best and the worst X)
    b = pick(sc); order = np.argsort(-sc)[:5]; days = sorted({k[0] for k in keys}); h = set(days[: (len(days) + 1) // 2]); m1 = np.array([k[0] in h for k in keys])
    P(f"   Best X on all {n} share-days: X = {XS[b]} minutes, US${sc[b]:+,.0f} a share-day. The five best: " + ", ".join(f"{XS[i]} (US${sc[i]:+,.0f})" for i in order) + f". The worst: X = {XS[int(np.argmin(sc))]} (US${sc.min():+,.0f}).")
    if m1.any() and (~m1).any():
        s1 = M[:, m1].mean(axis=1) - cost; s2 = M[:, ~m1].mean(axis=1) - cost; a = pick(s1); c = pick(s2)
        P(f"   Chosen on the earlier half of the days: X = {XS[a]}. On the later half that X gives US${s2[a]:+,.0f} a share-day; the best X of the later half is {XS[c]} with US${s2[c]:+,.0f}.")
    rng = np.random.RandomState(SEED); best = [XS[pick(M[:, rng.randint(0, n, n)].mean(axis=1) - cost)] for _ in range(1000)]; cut = [(5, 30), (35, 60), (65, 120), (125, 240), (245, 390)]
    P("   How sure: the share-days are drawn again 1,000 times and the best X is taken each time. The best X fell in: " + "; ".join(f"{lo} to {hi} minutes: {100.0 * sum(lo <= v <= hi for v in best) / 1000:.0f}%" for lo, hi in cut) + ".")
    top = max(cut, key=lambda r: sum(r[0] <= v <= r[1] for v in best)); share = sum(top[0] <= v <= top[1] for v in best) / 1000
    P(f"   X changes the result on {nd} of the {n} share-days. On the other {n - nd} every X gives the same trade (the story came out while the market was closed, or the listener held it first), so they say nothing about X. The draws above count all {n} and look surer than they are (found on 29 Dec, TRACK 3.172).")
    if n < MIN_DAYS or nd < 20: P(f"   -> X CANNOT BE NAMED YET: {n} share-days carry a trade (limit {MIN_DAYS}) and X matters on {nd} of them (limit 20, set on 29 Dec). The numbers above are a first look.")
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
    P(f"   A list = one question to {HIST_MODEL}: about {Q_USD * 100:.1f} cents of tokens and {Q_SEARCHES} searches at {SEARCH_USD * 100:.1f} cents each = about {(Q_USD + Q_SEARCHES * SEARCH_USD) * 100:.0f} cents. Every search of a Gemini 4 model is billed (the bill of 29 Dec, TRACK 3.173).")
    both = [d for d in D if d.get("cdir") and d["gdir"]]
    if both: P(f"   Claude and Gemini both give up or down on {len(both)} stories; they agree on {sum(d['cdir'] == d['gdir'] for d in both)}.")
    BT = [d for d in TM if d["cls"] == "business"]; P(f"   Of {len(BT)} business stories with a clock time, {sum(_part(d, tdays(d['tk'])) != 'in the session' for d in BT)} were published outside the session.")
    for src, name in (("claude", "DIRECTION BY CLAUDE (blind)"), ("gemini", "DIRECTION AS GEMINI WROTE IT (it searched days later: read this block as the most that could be there)")):
        if src == "claude" and not any(d.get("cdir") for d in D): P(""); P(f"   {name}: no headline is read yet. Run: python -m src.news_backtest read --max-usd 1"); continue
        for classes, rule, cn in ((("business",), "first", "business stories; one trade per share per day"), (("business", "analyst", "other"), "first", "every kind of story; one trade per share per day"), (("business",), "every", "business stories; every list with a new story is its own trade")):
            P(""); P(f"   {name}; {cn}; headlines that report a price move left out")
            P("   | minutes between two lists | lists a session | trades | average after cost, bp | earlier half of the days | later half | trades won | US$ in all | middle wait from story to entry, stories published in the session, minutes | as good or better in the mixes | lists' cost per share per session at the billed price, US$ | US$ a trade, less the lists |"); P("   |---|---|---|---|---|---|---|---|---|---|---|---|")
            for k in KS:
                PH = phases(k); T = [t for p in PH for t in trades(D, k, src, classes, rule, p=p)]; nm = "0 (known at once)" if k == 0 else f"{k} (one list a day)" if k == 390 else str(k); n = float(np.mean([lists(k, p=p) for p in PH]))
                if not T: P(f"   | {nm} | {n:.1f} | 0 | | | | | | | | | |"); continue
                dd = sorted({t["day"] for t in T}); h = set(dd[: (len(dd) + 1) // 2]); A = [t["bp"] for t in T if t["day"] in h]; B = [t["bp"] for t in T if t["day"] not in h]; usd = sum(t["usd"] for t in T) / len(PH); W_ = [t["wait"] for t in T if t["insess"]]; c1 = n * Q_USD; c2 = n * (Q_USD + Q_SEARCHES * SEARCH_USD)
                P(f"   | {nm} | {('n/a' if k == 0 else format(n, '.1f'))} | {len(T) / len(PH):.1f} | {np.mean([t['bp'] for t in T]):+.1f} | {np.mean(A):+.1f} | {(format(np.mean(B), '+.1f') if B else 'n/a')} | {100.0 * sum(t['bp'] > 0 for t in T) / len(T):.0f}% | {usd:+,.0f} | {(format(np.median(W_), '.0f') if W_ else 'n/a')} | {mixes(T):.1%} | {c2:.2f} | {usd / (len(T) / len(PH)) - c2:+,.0f} |")
            T0 = trades(D, 60, src, classes, "first"); nd = len({(t["tk"], t["day"]) for t in T0})
            P(f"   -> {nd} share-days carry a trade. " + (f"TOO FEW TO JUDGE: the limit set before the run is {MIN_DAYS}. This is a first look, not a verdict." if nd < MIN_DAYS else "Enough share-days by the count, but still a FIRST LOOK: the verdict is read once, on the first run with the complete record (TRACK 3.172, 3.173)."))
    sides(D, P); best_x(D, P)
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
            r = client.messages.create(model=READ_MODEL, max_tokens=4000, system=system, messages=[{"role": "user", "content": body}]); text = "".join(b.text for b in r.content if b.type == "text"); J = json.JSONDecoder().raw_decode(text[text.find("["):])[0]      # the first list in the answer; text after it is ignored (1 of 253 requests failed on 31 Dec because the answer went on after the list)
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


def _windows(tk: str) -> list:
    """the finished sessions of a share with stored minute prices: (day, from the close before, to this close)"""
    now = _nowny(); days = tdays(tk); out = []
    for i, d in enumerate(days):
        end = pd.Timestamp(f"{d} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(d))
        if end + pd.Timedelta(minutes=30) > now: continue      # a session that is not finished is not asked
        if i > 0: p = days[i - 1]; start = pd.Timestamp(f"{p} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(p))
        else: start = end - pd.Timedelta(days=3 if end.dayofweek == 0 else 1); start = start.replace(hour=16, minute=0)
        out.append((d, start.strftime("%Y-%m-%d %H:%M"), end.strftime("%Y-%m-%d %H:%M")))
    return out


def _hist_ask(W, tk: str, d: str, start: str, end: str):
    """one question of the history: asked (once more after a failure), saved, returned. None when it was not answered"""
    text = W.quiz_text(dict(kind="sweep", name=tk, start=start, end=end)); tq = time.time(); out = W.ask(text, "test", f"HISTORY {tk} {d}", model=HIST_MODEL)
    if out is None: time.sleep(5); out = W.ask(text, "test", f"HISTORY {tk} {d}", model=HIST_MODEL)      # a time-out or a busy server: one more try
    if out is None: return None
    ans, S, row = out; r = dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), tk=tk, day=d, start=start, end=end, model=HIST_MODEL, question=text, answer=str(ans)[:30000], searched=bool(row.get("searched")), n_queries=int(row.get("n_queries") or 0), cost_tokens_usd=round(float(row.get("cost_tokens_usd") or 0), 6), secs=round(time.time() - tq, 1), n_stories=len(S))
    W._add(BACK, r); return r


def cmd_backfill(max_usd: float, keep: int = KEEP):
    """PAID (Gemini): the news of every pool share for every session with stored minute prices. One question a share a session, the watcher's list question as it passed the quiz, window = from the close before to this close"""
    from src import gemini_watch as W
    if gemini_off(): return
    print(f"Listing the sessions with stored minute prices of the {len(W.POOL)} pool shares ...", flush=True); allq = [(tk, d, a, b) for tk in W.POOL for d, a, b in _windows(tk)]
    allq.sort(); random.Random(SEED).shuffle(allq); old = _jl(BACK); ok = {(a.get("tk"), a.get("day")) for a in old if a.get("searched")}; tried = Counter((a.get("tk"), a.get("day")) for a in old)
    todo = [q for q in allq if (q[0], q[1]) not in ok and tried[(q[0], q[1])] < 2]; u = W.usage(); left = max(0, W.FREE_Q - u["mon_q"])
    print(f"\nTHE HISTORY OF NEWS: {len(allq)} questions in all (one a share a session), {len(allq) - len(todo)} done, {len(todo)} to ask. Model {HIST_MODEL}.")
    print(f"  Quote for the {len(todo)}: tokens about US${len(todo) * Q_USD:.2f} ({Q_USD * 100:.2f} cents a question, measured); about {len(todo) * Q_SEARCHES:,.0f} searches ({Q_SEARCHES} a question, measured); about {len(todo) * Q_SECS / 3600:.1f} hours ({Q_SECS} seconds a question, measured).")
    print(f"  This month's searches so far: {u['mon_q']:,} of {W.FREE_Q:,} free; {left:,} left. It stops when {keep} of them are left (--keep; they are for the freshness test and the several-companies test): room for about {max(0, left - keep) / Q_SEARCHES:.0f} questions. It never pays for a search. Google allows 1,500 searches a day.")
    if max_usd <= 0: print("  NOTHING SENT. To ask, after the top-up:  caffeinate -dims python -m src.news_backtest backfill --max-usd 12   (stops by itself at the limit; goes on where it stopped; safe to stop with Ctrl+C)"); return
    if not todo: print("  Nothing left to ask."); return
    W.WAIT["s"] = 300; spent = 0.0; fails = 0; done = 0; nq = 0; t0 = time.time()
    for i, (tk, d, start, end) in enumerate(todo, 1):
        if W.usage()["mon_q"] >= W.FREE_Q - max(20, keep): print(f"  STOPPED: {max(20, keep)} or fewer of this month's free searches are left, and they are kept (--keep). Run the same command again after the 1st, or now with --keep 20; it goes on where it stopped."); break
        tq = time.time(); r = _hist_ask(W, tk, d, start, end)
        if r is None:
            fails += 1; print(f"  {i} of {len(todo)}: {tk} {d}: NOT answered (asked twice)", flush=True)
            if fails >= 3: print("  STOPPED: three questions in a row were not answered. If the line above says 402 or 429: the credit is used or Google's limit of 1,500 searches a day is reached. Run the same command again later; it goes on where it stopped."); break
            continue
        fails = 0; cost = r["cost_tokens_usd"]; spent += cost; done += 1; nq += r["n_queries"]
        print(f"  {i} of {len(todo)}: {tk} {d}: {r['n_stories']} stories, {r['n_queries']} searches" + ("" if r["searched"] else " (NO SEARCH: kept, not used)") + f", {time.time() - tq:.0f} seconds; so far US${spent:.2f} and {nq:,} searches; about {(len(todo) - i) * (time.time() - t0) / i / 60:.0f} minutes left", flush=True)
        if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f} (--max-usd). Run again with a new limit to go on."); break
        time.sleep(1)
    print(f"\n{done} questions answered, {nq:,} searches, tokens US${spent:.2f} by this file's price table (Google's spend page shows the real charge), {(time.time() - t0) / 60:.0f} minutes. -> {BACK}")
    print("Now:  python -m src.news_backtest read --max-usd 3     then:  python -m src.news_backtest run")


def _lines(tk: str, text: str) -> list:
    """the story lines of one answer as rows with a time and key words"""
    from src import gemini_watch as W
    out = []
    for x in W.parse(text):
        t = W._when(x["when"]); tl = pd.Timestamp(t).tz_convert(NY) if t else None
        out.append(dict(tk=tk, t=tl if (tl is not None and tl.strftime("%H:%M") != "00:00") else None, head=x["headline"], tok=_tok(x["headline"] + " " + x["words"])))
    return out


def _merge(L: list) -> list:
    """the same story once (earliest time, all key words)"""
    out = []
    for x in L:
        c = next((c for c in out if _same(c["tok"], x["tok"])), None)
        if c is None: out.append(dict(tk=x["tk"], t=x["t"], head=x["head"], tok=set(x["tok"])))
        else: c["tok"] |= x["tok"]; c["t"] = min([v for v in (c["t"], x["t"]) if v is not None], default=None)
    return out


def cmd_fresh(names: list, every: int, max_usd: float, check: bool):
    """PAID (Gemini). THE FRESHNESS TEST (fixed in TRACK 3.171): does a list asked at a minute hold what was published shortly before it? Live: the watcher's own question ('the news of the last 2 hours') for three names, every 60 minutes of one session.
    Check, 20 hours or more later: the same windows as fixed-date questions. FRESH = the live lists hold 70% or more of the timed stories the later lists hold for the same windows AND the middle age of a story when a list first returned it is 60 minutes or less"""
    from src import gemini_watch as W
    if gemini_off(): return
    if check: return _fresh_check(max_usd)
    now = _nowny(); day = now.strftime("%Y-%m-%d"); m = now.hour * 60 + now.minute; last = close_min(day) - 10
    if now.dayofweek >= 5 or day in HOLIDAYS or m > last: raise SystemExit(f"It is {now:%A %H:%M} in New York: no US session is open or about to open today. The session runs 09:30 to 16:00 New York (22:30 to 05:00 Taipei). Start this command on a session day, before or during the session.")
    times = list(range(max(m, 575), last + 1, every)); n = len(times) * len(names); u = W.usage(); left = max(0, W.FREE_Q - u["mon_q"])
    print(f"THE FRESHNESS TEST, live part. {', '.join(names)}; a list every {every} minutes from {times[0] // 60:02d}:{times[0] % 60:02d} to {times[-1] // 60:02d}:{times[-1] % 60:02d} New York: {len(times)} lists x {len(names)} names = {n} questions. Model {HIST_MODEL}.")
    print(f"  Quote: tokens about US${n * Q_USD:.2f}; about {n * Q_SEARCHES:.0f} searches (this month {u['mon_q']:,} of {W.FREE_Q:,} used, {left:,} left). It ends by itself a few minutes after the last list.")
    if max_usd <= 0: print("  NOTHING SENT. To run it:  caffeinate -dims python -m src.news_backtest fresh --max-usd 0.7"); return
    W.WAIT["s"] = 300; spent = 0.0; fails = 0; done = 0
    for li, tm in enumerate(times, 1):
        target = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=tm); wait = (target - _nowny()).total_seconds()
        if wait > 0: print(f"  waiting until {target:%H:%M} New York for list {li} of {len(times)} ...", flush=True); time.sleep(wait)
        for tk in names:
            asked = _nowny(); text = W.q_sweep(tk, FRESH_HOURS); tq = time.time(); out = W.ask(text, "test", f"FRESH {tk} {asked:%H:%M}", model=HIST_MODEL)
            if out is None: time.sleep(5); asked = _nowny(); text = W.q_sweep(tk, FRESH_HOURS); out = W.ask(text, "test", f"FRESH {tk} {asked:%H:%M}", model=HIST_MODEL)
            if out is None:
                fails += 1; print(f"  list {li}, {tk}: NOT answered (asked twice)", flush=True)
                if fails >= 3: print("  STOPPED: three questions in a row were not answered (402 = the credit is used; 429 = Google's limit). What was collected stays; the check works with it."); return
                continue
            fails = 0; ans, S, row = out; cost = float(row.get("cost_tokens_usd") or 0); spent += cost; done += 1
            W._add(FRESHF, dict(phase="live", at=datetime.now(timezone.utc).isoformat(timespec="seconds"), tk=tk, day=day, list=li, asked=asked.strftime("%Y-%m-%d %H:%M"), start=(asked - pd.Timedelta(hours=FRESH_HOURS)).strftime("%Y-%m-%d %H:%M"), end=asked.strftime("%Y-%m-%d %H:%M"), model=HIST_MODEL, question=text, answer=str(ans)[:30000],
                                searched=bool(row.get("searched")), n_queries=int(row.get("n_queries") or 0), cost_tokens_usd=round(cost, 6), secs=round(time.time() - tq, 1)))
            print(f"  list {li} of {len(times)}, {tk}, asked {asked:%H:%M} New York: {len(S)} stories, {int(row.get('n_queries') or 0)} searches" + ("" if row.get("searched") else " (NO SEARCH)") + f", {time.time() - tq:.0f} seconds; so far US${spent:.2f}", flush=True)
            if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f} (--max-usd)."); return
    print(f"\n{done} live questions answered, tokens US${spent:.2f} by this file's price table. -> {FRESHF}\nThe second part, 20 hours or more from now:  python -m src.news_backtest fresh --check --max-usd 0.7")


def _fresh_check(max_usd: float):
    from src import gemini_watch as W
    rows = _jl(FRESHF); live = [r for r in rows if r.get("phase") == "live"]; later = {(r["tk"], r["asked"]): r for r in rows if r.get("phase") == "later"}
    if not live: raise SystemExit(f"No live list in {FRESHF} yet. First, during a US session:  caffeinate -dims python -m src.news_backtest fresh --max-usd 0.7")
    T = lambda x: pd.Timestamp(x, tz=NY); now = _nowny(); todo = [r for r in live if (r["tk"], r["asked"]) not in later]; newest = max(T(r["asked"]) for r in live)
    print(f"THE FRESHNESS TEST, check. {len(live)} live lists on file, {len(live) - len(todo)} already asked again, {len(todo)} to ask again. Quote for them: tokens about US${len(todo) * Q_USD:.2f}, about {len(todo) * Q_SEARCHES:.0f} searches, about {len(todo) * Q_SECS / 60:.0f} minutes.")
    if todo and now - newest < pd.Timedelta(hours=20): print(f"  TOO EARLY: the last live list was asked {newest:%d %b %H:%M} New York. The lists are asked again 20 hours or more later, so that Google's search has had time to hold every story. Run this again after {newest + pd.Timedelta(hours=20):%d %b %H:%M} New York ({(newest + pd.Timedelta(hours=20)).tz_convert('Asia/Taipei'):%d %b %H:%M} Taipei)."); todo = []
    elif todo and max_usd <= 0: print("  NOTHING SENT. To ask:  python -m src.news_backtest fresh --check --max-usd 0.7"); todo = []
    W.WAIT["s"] = 300; spent = 0.0; fails = 0
    for i, r in enumerate(todo, 1):
        text = W.quiz_text(dict(kind="sweep", name=r["tk"], start=r["start"], end=r["end"])); tq = time.time(); out = W.ask(text, "test", f"FRESH-LATER {r['tk']} {r['asked'][11:]}", model=HIST_MODEL)
        if out is None: time.sleep(5); out = W.ask(text, "test", f"FRESH-LATER {r['tk']} {r['asked'][11:]}", model=HIST_MODEL)
        if out is None:
            fails += 1; print(f"  {i} of {len(todo)}: {r['tk']} {r['asked']}: NOT answered (asked twice)", flush=True)
            if fails >= 3: print("  STOPPED: three questions in a row were not answered. Run the same command again later; it goes on where it stopped."); break
            continue
        fails = 0; ans, S, row = out; cost = float(row.get("cost_tokens_usd") or 0); spent += cost
        x = dict(phase="later", at=datetime.now(timezone.utc).isoformat(timespec="seconds"), tk=r["tk"], day=r["day"], list=r["list"], asked=r["asked"], start=r["start"], end=r["end"], model=HIST_MODEL, question=text, answer=str(ans)[:30000], searched=bool(row.get("searched")), n_queries=int(row.get("n_queries") or 0), cost_tokens_usd=round(cost, 6), secs=round(time.time() - tq, 1))
        W._add(FRESHF, x); later[(r["tk"], r["asked"])] = x
        print(f"  {i} of {len(todo)}: {r['tk']}, window to {r['asked'][11:]}: {len(S)} stories, {int(row.get('n_queries') or 0)} searches, {time.time() - tq:.0f} seconds; so far US${spent:.2f}", flush=True)
        if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f} (--max-usd). Run again to go on."); break
    pairs = [(r, later[(r["tk"], r["asked"])]) for r in live if (r["tk"], r["asked"]) in later]
    if not pairs: print("  No list has been asked again yet: nothing to compare."); return
    L = []
    def P(x=""): print(x, flush=True); L.append(x)
    hold = caught_next = caught_later = never = 0; ages = []; extra = 0; young = 0; nlive = 0; rowsout = []; gap = []      # gap: (age of the story at the first list after it, held by that list)
    for tk in sorted({r["tk"] for r, _ in pairs}):
        PR = sorted([(r, z) for r, z in pairs if r["tk"] == tk], key=lambda x: x[0]["asked"]); LV = [(T(r["asked"]), T(r["start"]), _lines(tk, r["answer"]) if r.get("searched") else []) for r, _ in PR]
        ref = _merge([x for r, z in PR if z.get("searched") for x in _lines(tk, z["answer"]) if x["t"] is not None and T(z["start"]) <= x["t"] <= T(z["end"])])      # what the later lists say was published inside the windows
        for asked, start, S in LV:
            for x in S:
                nlive += 1
                if x["t"] is not None and 0 <= (asked - x["t"]).total_seconds() <= 7200: young += 1
        for c in ref:
            cover = [(asked, S) for asked, start, S in LV if start <= c["t"] <= asked]      # the live lists that could have held it
            if not cover: continue
            hold += 1; got = [asked for asked, S in cover if any(_same(c["tok"], x["tok"]) for x in S)]; gap.append(((cover[0][0] - c["t"]).total_seconds() / 60.0, bool(got and got[0] == cover[0][0])))
            if got and got[0] == cover[0][0]: caught_next += 1
            elif got: caught_later += 1
            else: never += 1
            if got: ages.append((got[0] - c["t"]).total_seconds() / 60.0)
            rowsout.append(f"| {tk} | {c['t']:%H:%M} | {c['head'][:90]} | {cover[0][0]:%H:%M} | {(format(got[0], '%H:%M') if got else 'never')} | {(format((got[0] - c['t']).total_seconds() / 60.0, '.0f') if got else '')} |")
        allref = _merge([x for r, z in PR if z.get("searched") for x in _lines(tk, z["answer"])])
        extra += sum(1 for c in _merge([x for asked, start, S in LV for x in S]) if not any(_same(c["tok"], y["tok"]) for y in allref))
    P(""); P(f"THE FRESHNESS TEST, result, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. {len(pairs)} live lists compared with the same windows asked again later.")
    P(f"  Stories the later lists place inside the windows (with a clock time), which a live list could have held: {hold}.")
    if hold:
        P(f"  Held by the first live list after their time: {caught_next} ({100.0 * caught_next / hold:.0f}%). Held only by a later live list: {caught_later}. Never held by a live list: {never}.")
        P(f"  Middle age of a story when a live list first returned it: " + (f"{np.median(ages):.0f} minutes (youngest {min(ages):.0f}, oldest {max(ages):.0f})" if ages else "n/a") + ".")
    P(f"  The live lists held {nlive} story lines; {young} of them were under 2 hours old by their own time when asked (prior #308). Stories of the live lists that the later lists do not have at all: {extra}.")
    cov = (caught_next + caught_later) / hold if hold else float("nan")
    if hold < 10: P(f"  -> TOO FEW TO JUDGE: {hold} stories; the limit is 10. Run the live part on one more session.")
    elif cov >= 0.70 and ages and np.median(ages) <= 60: P(f"  -> FRESH: the live lists held {cov:.0%} of the stories (limit 70%) and the middle age was {np.median(ages):.0f} minutes (limit 60). Lists inside the session make sense. How small X may be: the table by age below.")
    else: P(f"  -> NOT FRESH: the live lists held {cov:.0%} of the stories (limit 70%)" + (f" and the middle age was {np.median(ages):.0f} minutes (limit 60)" if ages else "") + ". A list inside the session misses too much of what was just published; a small X is not worth its cost.")
    if gap:
        P(""); P("How fast Google's search holds a story: the age of a story at the first live list after it, and whether that list held it."); P("| age of the story at that list | stories | held by that list |"); P("|---|---|---|")
        for lo, hi in ((0, 15), (15, 30), (30, 60), (60, 121)):
            X = [h for a, h in gap if lo <= a < hi]; P(f"| {lo} to {min(hi, 120)} minutes | {len(X)} | " + (f"{sum(X)} ({100.0 * sum(X) / len(X):.0f}%)" if X else "") + " |")
        P("A row with fewer than 10 stories is a first look. An X smaller than the youngest age that is mostly held buys nothing.")
    if rowsout: P(""); P("| share | published (later list) | story | first live list after it | first live list that held it | age then, minutes |"); P("|---|---|---|---|---|---|"); [P(x) for x in rowsout]
    Path("docs/news_fresh.md").write_text("# The freshness test: does a list hold what was just published?\n\nFixed in TRACK 3.171 before its run. Every run of the check replaces this file.\n\n" + "\n".join(x.strip() if not x.startswith("|") else x for x in L) + "\n", encoding="utf-8"); print("-> docs/news_fresh.md")


def _gparse(text: str, shares: list) -> dict:
    """an answer for several companies: a line 'COMPANY | TICKER', then that company's STORY lines"""
    out = {t: [] for t in shares}; cur = None
    for ln in str(text).splitlines():
        x = ln.strip().lstrip("-*#0123456789. ").strip()
        if x.upper().startswith("COMPANY"):
            f = re.findall(r"[A-Z]{2,5}", x.upper().replace("COMPANY", " ")); cur = next((t for t in f if t in out), None); continue
        if cur and x.upper().startswith("STORY"): out[cur] += _lines(cur, x)
    return out


def cmd_group(max_usd: float):
    """PAID (Gemini). SEVERAL COMPANIES IN ONE QUESTION (fixed in TRACK 3.172): 8 shares, 2 sessions. One company a question (these are questions of the history, saved there, nothing is asked twice) against 4 companies and 8 companies a question.
    A size PASSES when it finds 80% or more of the stories the single questions found AND the middle difference of the times is 30 minutes or less"""
    from src import gemini_watch as W
    if gemini_off(): return
    print("Listing the sessions ...", flush=True); win = {tk: {d: (a, b) for d, a, b in _windows(tk)} for tk in GROUP_SHARES}; common = sorted(set.intersection(*[set(v) for v in win.values()]))
    if len(common) < 2: raise SystemExit("Fewer than two finished sessions with stored minute prices for the eight shares.")
    days = random.Random(SEED + 1).sample(common, 2); ok = {(a.get("tk"), a.get("day")): a for a in _jl(BACK) if a.get("searched")}; need = [(tk, d) for d in days for tk in GROUP_SHARES if (tk, d) not in ok]
    sets = [(d, g) for d in days for g in (GROUP_SHARES[:4], GROUP_SHARES[4:], GROUP_SHARES)]; have = {(r["day"], ",".join(r["shares"])) for r in _jl(GROUPF) if r.get("searched")}; gtodo = [(d, g) for d, g in sets if (d, ",".join(g)) not in have]
    print(f"SEVERAL COMPANIES IN ONE QUESTION. Shares: {', '.join(GROUP_SHARES)}. Sessions (drawn with a fixed seed): {', '.join(days)}.")
    print(f"  To ask: {len(need)} single questions (they belong to the history and are saved there) and {len(gtodo)} questions for several companies. Quote: tokens about US${len(need) * Q_USD + len(gtodo) * 3 * Q_USD:.2f} (a question for several companies is taken as three single ones; not measured yet), about {(len(need) + 3 * len(gtodo)) * Q_SEARCHES:.0f} searches.")
    if max_usd <= 0 and (need or gtodo): print("  NOTHING SENT. To ask:  python -m src.news_backtest group --max-usd 0.8"); return
    W.WAIT["s"] = 300; spent = 0.0; fails = 0
    for i, (tk, d) in enumerate(need, 1):
        r = _hist_ask(W, tk, d, *win[tk][d])
        if r is None:
            fails += 1; print(f"  single {i} of {len(need)}: {tk} {d}: NOT answered", flush=True)
            if fails >= 3: print("  STOPPED: three questions in a row were not answered. Run the same command again later."); return
            continue
        fails = 0; spent += r["cost_tokens_usd"]; print(f"  single {i} of {len(need)}: {tk} {d}: {r['n_stories']} stories, {r['n_queries']} searches; so far US${spent:.2f}", flush=True)
        if r["searched"]: ok[(tk, d)] = r
        if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f}. Run again to go on."); return
    GF = W.FORM.replace("at most 8 lines", "at most 8 lines for each company").replace("If there is no such news, answer with the single word NONE.", "If a company has no such news, write the single word NONE under its COMPANY line.")
    for i, (d, g) in enumerate(gtodo, 1):
        a, b = win[g[0]][d]; text = (f"Search the web. For EACH of these {len(g)} companies separately, list the news published between {a} and {b} (New York time) that could move its share price: its own announcements and filings, press reports about it, actions of governments, regulators, Congress or courts, "
                                     f"news of its large customers, suppliers and rivals, and rating or target-price changes by large banks. The companies: " + "; ".join(f"{W.NAMES.get(t, t)} (ticker {t})" for t in g) + ". For each company first write one line 'COMPANY | <its ticker>' and under it that company's stories. " + GF)
        tq = time.time(); out = W.ask(text, "test", f"GROUP{len(g)} {d}", model=HIST_MODEL)
        if out is None: time.sleep(5); out = W.ask(text, "test", f"GROUP{len(g)} {d}", model=HIST_MODEL)
        if out is None:
            fails += 1; print(f"  {len(g)} companies, {d}: NOT answered", flush=True)
            if fails >= 3: print("  STOPPED: three questions in a row were not answered. Run the same command again later."); return
            continue
        fails = 0; ans, S, row = out; cost = float(row.get("cost_tokens_usd") or 0); spent += cost
        W._add(GROUPF, dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), day=d, shares=g, size=len(g), start=a, end=b, model=HIST_MODEL, question=text, answer=str(ans)[:60000], searched=bool(row.get("searched")), n_queries=int(row.get("n_queries") or 0), cost_tokens_usd=round(cost, 6), secs=round(time.time() - tq, 1)))
        print(f"  {len(g)} companies, {d}: {len(S)} story lines, {int(row.get('n_queries') or 0)} searches, {time.time() - tq:.0f} seconds; so far US${spent:.2f}", flush=True)
        if spent >= max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f}. Run again to go on."); break
    GR = [r for r in _jl(GROUPF) if r.get("searched") and r.get("day") in days]; L = []
    def P(x=""): print(x, flush=True); L.append(x)
    P(""); P(f"SEVERAL COMPANIES IN ONE QUESTION, result, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Sessions {', '.join(days)}; shares {', '.join(GROUP_SHARES)}.")
    sing = [ok[(tk, d)] for d in days for tk in GROUP_SHARES if (tk, d) in ok]
    if not sing or not GR: P("  Not enough answers to compare yet."); return
    c1 = float(np.mean([r["cost_tokens_usd"] for r in sing])); q1 = float(np.mean([r["n_queries"] for r in sing]))
    P("  | question | share-days compared | stories of the single questions | found again | the same in % | middle difference of the times, minutes | stories only this form has | tokens a share-day, cents | searches a share-day | verdict |"); P("  |---|---|---|---|---|---|---|---|---|---|")
    P(f"  | one company (the reference) | {len(sing)} | {sum(len(_merge(_lines(r['tk'], r['answer']))) for r in sing)} | | | | | {c1 * 100:.2f} | {q1:.1f} | |")
    for size in (4, 8):
        X = [r for r in GR if r["size"] == size]; nref = found = more = nsd = 0; dts = []
        for r in X:
            G2 = _gparse(r["answer"], r["shares"])
            for tk in r["shares"]:
                if (tk, r["day"]) not in ok: continue
                nsd += 1; A = _merge(_lines(tk, ok[(tk, r["day"])]["answer"])); B = _merge(G2.get(tk, [])); nref += len(A)
                for c in A:
                    m = next((y for y in B if _same(c["tok"], y["tok"])), None)
                    if m is not None:
                        found += 1
                        if c["t"] is not None and m["t"] is not None: dts.append(abs((c["t"] - m["t"]).total_seconds()) / 60.0)
                more += sum(1 for y in B if not any(_same(c["tok"], y["tok"]) for c in A))
        if not X or not nsd: P(f"  | {size} companies | 0 | | | | | | | | not asked yet |"); continue
        cg = sum(r["cost_tokens_usd"] for r in X) / sum(len(r["shares"]) for r in X); qg = sum(r["n_queries"] for r in X) / sum(len(r["shares"]) for r in X); cov = found / nref if nref else float("nan"); md = float(np.median(dts)) if dts else float("nan")
        v = "TOO FEW stories to judge" if nref < 10 else "PASSES" if cov >= 0.80 and (not dts or md <= 30) else "FAILS"
        P(f"  | {size} companies | {nsd} | {nref} | {found} | {100.0 * cov:.0f}% | {(format(md, '.0f') if dts else 'n/a')} | {more} | {cg * 100:.2f} | {qg:.1f} | {v} |")
    P("  PASSES = 80% or more of the single questions' stories found again AND a middle difference of the times of 30 minutes or less (fixed in TRACK 3.172). A size that passes may be used for the list before the open; the lists inside the session stay one company a question until that is tested too.")
    Path("docs/news_group.md").write_text("# Several companies in one question\n\nFixed in TRACK 3.172 before its run. Every run replaces this file.\n\n" + "\n".join(x.strip() for x in L) + "\n", encoding="utf-8"); print("-> docs/news_group.md")


# ================================================================ the press of the past: the test that is read once (TRACK 3.176)
PRESS = Path("data_provenance/press_index"); PHIST = PRESS / "history_stories.jsonl"; PDONE = PRESS / "history_done.jsonl"; PREADS = G / "press_reads.jsonl"; PDOC = Path("docs/news_press_test.md"); PVERDICT = PRESS / "verdict.jsonl"
PRESS_LAST = "2026-12-31"      # the press test is read on the sessions up to this day (25 Nov to 31 Dec 2026 = 25 sessions); later sessions belong to the forward record. Fixed on 1 Jan 2027 before any result was seen (TRACK 3.177): the command counted every new session as 'missing' and would never have run
READ_V2 = "headline-v2-2026-12-30"; PLEVELS = (2, 3, 5); MAIN_LEVEL = 3; LAG_FILES = 5; READ2_USD = 0.0012      # 5 minutes from a file's minute to the entry (the watcher holds a file a middle 2.4 minutes after its minute, measured 30 Dec; then the reading); 0.12 cent a headline: 0.10 measured on 372 headlines, and two more fields to answer
READ2_SYSTEM = ("You read news headlines for a trader in shares. Each line gives a listed company and a headline that names it. Judge every headline ONLY from its own words. You do not know what happened afterwards and you must not guess it. For each headline give: "
                "about = true if the headline is about this company itself or about something that bears on its business; false if the name is only a word in it (another company or thing with a similar name, a person, a film, a shopping tip, a how-to, a programme on its streaming service, a local event). "
                "cls = business if it states a new fact or action that can change the company's sales, costs, financing, legal position, regulation, large customers or suppliers, or its management; analyst if it is an analyst's rating, a target price or a commentator's view of the share; "
                "other for everything else (product marketing, consumer deals, reviews, entertainment, a recap of a price move, routine notices). "
                "dir = the direction in which this news by itself should push the company's share during the rest of the same trading day: up, down or none. "
                "size = how large the effect on the company's value could be: 0 none, 1 small, 2 medium, 3 large. conf = how sure you are of dir, 0 to 1. recap = true if the headline itself reports how the share price moved. "
                'Answer ONLY with a JSON list, one object per headline, in the same order: [{"n": 1, "about": true, "cls": "business", "dir": "down", "size": 2, "conf": 0.7, "recap": false}]')


def _press_load():
    H = [h for h in _jl(PHIST) if h.get("v") == 2 and h.get("day", "") <= PRESS_LAST]; R = {(r.get("tk"), r.get("head")): r for r in _jl(PREADS) if r.get("prompt") == READ_V2}; return H, R


def cmd_press_read(max_usd: float):
    """Claude reads each story's first headline once, blind (prompt headline-v2: is it about the company at all, kind, direction, size)"""
    from src import gemini_watch as W
    H, R = _press_load(); todo = []; seen = set()
    for h in H:
        k = (h["tk"], h["head"][:150])
        if k not in R and k not in seen: seen.add(k); todo.append(h)
    print(f"{len(H):,} stories of the press of the past (2 or more publishers); {len(todo):,} headlines not read yet. Model {READ_MODEL}, 15 headlines a request, {math.ceil(len(todo) / 15)} requests. Quote: about US${len(todo) * READ2_USD:.2f} (0.12 cent a headline). It stops by itself; limit US${max_usd:.2f}.", flush=True)
    if not H: raise SystemExit("No story of the new kind on file. Run first:  python -m src.press_index stories")
    if not todo: return
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip(): raise SystemExit("ANTHROPIC_API_KEY is not set in this window. Type it yourself:  export ANTHROPIC_API_KEY=...   (leave that line out when you paste output). Then run the same command again.")
    from anthropic import Anthropic
    client = Anthropic(); spent = 0.0; done = 0; t0 = time.time()
    for i in range(0, len(todo), 15):
        B = todo[i:i + 15]; body = "\n".join(f"{j + 1}. [{W.NAMES.get(h['tk'], h['tk'])}, ticker {h['tk']}] {h['head']}" for j, h in enumerate(B))
        try:
            r = client.messages.create(model=READ_MODEL, max_tokens=4000, system=READ2_SYSTEM, messages=[{"role": "user", "content": body}]); text = "".join(b.text for b in r.content if b.type == "text"); J = json.JSONDecoder().raw_decode(text[text.find("["):])[0]      # the first list in the answer; text after it is ignored (1 of 253 requests failed on 31 Dec because the answer went on after the list)
            cost = (r.usage.input_tokens * READ_PRICE[0] + r.usage.output_tokens * READ_PRICE[1]) / 1e6; spent += cost
        except Exception as e: print(f"  request {i // 15 + 1}: not read ({type(e).__name__}: {str(e)[:160]}); run the command again to read these", flush=True); continue
        G.mkdir(parents=True, exist_ok=True)
        with PREADS.open("a", encoding="utf-8") as f:
            for j, h in enumerate(B):
                x = next((o for o in J if isinstance(o, dict) and str(o.get("n", "")) == str(j + 1)), None)
                if x is None: continue
                f.write(json.dumps(dict(tk=h["tk"], head=h["head"][:150], about=bool(x.get("about")), cls=str(x.get("cls", "other")).lower(), dir=str(x.get("dir", "none")).lower(), size=x.get("size"), conf=x.get("conf"), recap=bool(x.get("recap")), model=READ_MODEL, prompt=READ_V2, at=datetime.now(timezone.utc).isoformat(timespec="seconds")), ensure_ascii=False) + "\n"); done += 1
        if (i // 15) % 10 == 0 or i + 15 >= len(todo): print(f"  request {i // 15 + 1} of {math.ceil(len(todo) / 15)}: {done:,} headlines read; so far US${spent:.2f}; about {(len(todo) - i - 15) / 15 * (time.time() - t0) / (i // 15 + 1) / 60:.0f} minutes left", flush=True)
        if spent > max_usd: print(f"  STOPPED at the limit of US${max_usd:.2f}. Run again with a higher --max-usd to read the rest."); break
    print(f"{done:,} headlines read, US${spent:.2f} by Anthropic's list price. -> {PREADS}")


def _press_D(H: list, R: dict, level: int) -> list:
    """the stories as the trader would know them: at the minute the index saw the level-th publisher, plus 5 minutes"""
    key = {1: "t1", 2: "t2", 3: "t3", 5: "t5"}[level]; D = []
    for h in H:
        r = R.get((h["tk"], h["head"][:150])); t = h.get(key)
        if r is None or not t or not r.get("about"): continue
        sz = r.get("size"); D.append(dict(tk=h["tk"], t=pd.Timestamp(t).tz_convert(NY) + pd.Timedelta(minutes=LAG_FILES - 1), day=h["day"], head=h["head"], cls=r["cls"] if r.get("cls") in ("business", "analyst", "other") else "other", cdir={"up": 1, "down": -1}.get(r.get("dir"), 0), gdir=0, recap=bool(r.get("recap")),
                         conf=r.get("conf"), seen=None, size=int(sz) if isinstance(sz, (int, float)) else 0, n_pub=h.get("n_pub", 0)))
    return D


def _react(tk: str, e, w: int = 60) -> float:
    """how far the share moved against the other pool shares in the w minutes after e (to the close if that comes first), in bp, without its sign"""
    px = pool_px(); day = e.strftime("%Y-%m-%d"); cl = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(day) - 1)
    if tk not in px.columns or e > cl - pd.Timedelta(minutes=30) or e.hour * 60 + e.minute < 575: return float("nan")
    a = px.index.searchsorted(e); b = px.index.searchsorted(min(e + pd.Timedelta(minutes=w), cl), side="right") - 1
    if a >= len(px.index) or b <= a or (px.index[a] - e) > pd.Timedelta(minutes=5): return float("nan")
    r = px.iloc[b] / px.iloc[a] - 1.0; own = r[tk]; oth = r.drop(tk).mean()
    return float(abs(own - oth) * 1e4) if own == own and oth == oth else float("nan")


def _perm(A: list, B: list) -> float:
    """is the middle of A above the middle of B by more than luck: the two groups' labels are mixed 2,000 times; the share of mixes in which the difference is as large or larger"""
    if len(A) < 2 or len(B) < 2: return float("nan")
    x = np.array(A + B, dtype=float); n = len(A); obs = np.median(x[:n]) - np.median(x[n:]); rng = np.random.RandomState(SEED); k = 0
    for _ in range(MIXES): rng.shuffle(x); k += (np.median(x[:n]) - np.median(x[n:])) >= obs - 1e-12
    return k / MIXES


_DAYL = {}
def _day_logs(day: str):
    """the log prices of every pool share for each minute of one session (09:30 to the last minute), gaps filled with the last price; a share with under 100 minute prices that day is left out"""
    if day not in _DAYL:
        px = pool_px(); t0 = pd.Timestamp(f"{day} 09:30", tz=NY); t1 = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(day) - 1); w = px.loc[t0:t1]
        cols = [c for c in w.columns if w[c].notna().sum() >= 100]; _DAYL[day] = np.log(w[cols].reindex(pd.date_range(t0, t1, freq="1min")).ffill().bfill()) if cols else None
    return _DAYL[day]


def _shape(tk: str, day: str, step: int = 15, rel: bool = True, split: int = 60):
    """THE SHAPE OF ONE SHARE'S SESSION. The session is cut into steps of `step` minutes; d = the share's move in each step (less the average move of the other pool shares when rel).
    straight = |sum of d| / sum of |d|: 1 when every step went the same way (a straight slope), near 1 / square root of the number of steps when the steps are a coin toss (0.15 to 0.20 for 26 steps).
    r2 = the fit of a straight line to the path x (x = running sum of d; line x = a + b * step number): 1 - (spread left around the line) / (spread of x).
    net = |sum of d| in bp. cont = 1 when the first `split` minutes and the rest of the session went the same way. sign = the direction of the whole session"""
    L = _day_logs(day)
    if L is None or tk not in L.columns or len(L) < 2 * step: return None
    ix = list(range(0, len(L), step)); ix = ix + ([len(L) - 1] if ix[-1] != len(L) - 1 else []); g = L.iloc[ix].diff().iloc[1:]; d = g[tk].values - (g.drop(columns=[tk]).mean(axis=1).values if rel and g.shape[1] > 1 else 0.0)
    path = float(np.abs(d).sum()); net = float(d.sum())
    if path <= 0: return None
    x = np.concatenate([[0.0], np.cumsum(d)]); tt = np.arange(len(x)); b, a = np.polyfit(tt, x, 1); res = x - (a + b * tt); k = max(1, split // step); f = float(d[:k].sum()); r = float(d[k:].sum())
    return dict(straight=abs(net) / path, r2=(1.0 - float(res.var()) / float(x.var())) if x.var() > 0 else float("nan"), net=abs(net) * 1e4, cont=(1.0 if f * r > 0 else 0.0) if f and r else float("nan"), sign=int(np.sign(net)))


def _perm_in(rows: list) -> tuple:
    """rows: (share, fundamental day or not, value). Is the value higher on a share's fundamental days than on the SAME share's other days, by more than luck? Each value is taken less its share's average; the difference of the two groups' averages is compared with 2,000 mixes of the labels inside each share. Only shares with both kinds of days count. Returns (difference, share of mixes as large or larger, fundamental days used, other days used)"""
    by = {}
    for s, f, v in rows:
        if v == v: by.setdefault(s, []).append((bool(f), float(v)))
    by = {s: x for s, x in by.items() if any(f for f, _v in x) and any(not f for f, _v in x)}
    if not by: return float("nan"), float("nan"), 0, 0
    lab = []; val = []; grp = []
    for s, x in sorted(by.items()):
        m = np.mean([v for _f, v in x]); lab += [f for f, _v in x]; val += [v - m for _f, v in x]; grp += [s] * len(x)
    lab = np.array(lab); val = np.array(val); grp = np.array(grp); nf = int(lab.sum()); obs = val[lab].mean() - val[~lab].mean(); rng = np.random.RandomState(SEED); k = 0; idx = [np.where(grp == s)[0] for s in sorted(by)]
    for _ in range(MIXES):
        p = lab.copy()
        for i in idx: p[i] = rng.permutation(lab[i])
        k += (val[p].mean() - val[~p].mean()) >= obs - 1e-12
    return float(obs), k / MIXES, nf, int(len(lab) - nf)


def _fund_days(H: list, R: dict, level: int) -> dict:
    """the share-days with fundamental news: a story with `level` publishers or more by the end of its session that Claude read as about the company and of the kind 'business' (not a recap of a price move). For each: the directions Claude gave, and the earliest time the index saw one of them"""
    F = {}
    for h in H:
        r = R.get((h["tk"], h["head"][:150]))
        if r is None or not r.get("about") or r.get("cls") != "business" or r.get("recap") or h.get("n_pub", 0) < level: continue
        x = F.setdefault((h["tk"], h["day"]), dict(dirs=set(), first=None, n=0)); x["n"] += 1; t = pd.Timestamp(h["t1"]).tz_convert(NY) if h.get("t1") else None
        if r.get("dir") in ("up", "down"): x["dirs"].add(r["dir"])
        if t is not None and (x["first"] is None or t < x["first"]): x["first"] = t
    return F


def _press_shape(H: list, R: dict, cov: set, P) -> dict:
    """T5, the founder's hypothesis of 1 Jan 2027: on a day with fundamental news the share's price runs like an inclined slope, as long as no fundamental news of the other direction comes the same day"""
    days = sorted(cov); med = lambda v: (format(np.nanmedian(v), ".2f") if len(v) else ""); out = {}
    def table(level, step, rel, split=60):
        F = _fund_days(H, R, level); rows = []
        for tk, d in days:
            if d in EARLY: continue      # the two short sessions (27 Nov, 24 Dec) have fewer steps, so their straightness is not comparable
            s = _shape(tk, d, step, rel, split)
            if s is None: continue
            f = F.get((tk, d)); kind = "none" if f is None else "mixed" if {"up", "down"} <= f["dirs"] else "clean"
            open_ = pd.Timestamp(f"{d} 09:30", tz=NY); when = None if f is None or f["first"] is None else "before" if f["first"] < open_ else "inside"
            rows.append(dict(tk=tk, day=d, kind=kind, when=when, want=0 if f is None or len(f["dirs"]) != 1 else (1 if "up" in f["dirs"] else -1), **s))
        return rows
    M = table(MAIN_LEVEL, 15, True); G = lambda rows, k: [r for r in rows if (r["kind"] == k if k in ("clean", "mixed", "none") else r["kind"] != "none" if k == "any" else r["kind"] == "clean" and r["when"] == k)]
    P(""); P(f"T5. THE SHAPE OF THE DAY (the founder's hypothesis of 1 Jan). A share-day has FUNDAMENTAL NEWS when a story that Claude read as 'business' and about the company had {MAIN_LEVEL} publishers or more, first seen by the index between the close before and this session's close. The two short sessions (27 Nov, 24 Dec) are left out.")
    P("straightness = the session's net move divided by all its moves up and down in steps of 15 minutes, the share against the other pool shares: 1 = a straight slope, about 0.15 to 0.20 = steps that are a coin toss. line fit = how well a straight line fits the path (1 = exactly).")
    P("| share-days | number | straightness, middle | line fit, middle | net move against the pool, middle bp | first hour and the rest went the same way |"); P("|---|---|---|---|---|---|")
    for nm, k in (("fundamental news, one direction only (MAIN)", "clean"), ("  of those: first seen before the open", "before"), ("  of those: first seen inside the session", "inside"), ("fundamental news in both directions", "mixed"), ("any fundamental news", "any"), ("no fundamental news", "none")):
        g = G(M, k); c = [r["cont"] for r in g if r["cont"] == r["cont"]]; P(f"| {nm} | {len(g)} | {med([r['straight'] for r in g])} | {med([r['r2'] for r in g])} | {(format(np.median([r['net'] for r in g]), '.0f') if g else '')} | {(format(100.0 * np.mean(c), '.0f') + '%' if c else '')} |")
    dif, pv, nf, nn = _perm_in([(r["tk"], r["kind"] == "clean", r["straight"]) for r in M if r["kind"] in ("clean", "none")])
    if not nf: P("MAIN: no share has both kinds of days; nothing can be compared.")
    else: P(f"MAIN: on the shares that have both kinds of days ({nf} days with fundamental news in one direction, {nn} without any), straightness is {dif:+.3f} {'higher' if dif > 0 else 'lower'} on the days with fundamental news than on the same share's days without; luck alone gives that or more in {pv:.1%} of 2,000 mixes.")
    dd = [r for r in G(M, "clean") if r["want"] and r["sign"]]; hit = sum(r["sign"] == r["want"] for r in dd); tail = sum(math.comb(len(dd), j) for j in range(hit, len(dd) + 1)) / 2 ** len(dd) if dd else float("nan")
    P(f"Direction: on {len(dd)} days with fundamental news in one direction, the session's net move against the pool went the way of the news on {hit} ({(100.0 * hit / len(dd)) if dd else float('nan'):.0f}%); a coin gives {hit} or more in {tail:.1%}.")
    P("The same with other values (shown; they decide nothing):"); P("| publishers | step, minutes | against the pool | days with fundamental news, one direction | days without | straightness with, middle | without, middle | difference inside the same share | by luck alone |"); P("|---|---|---|---|---|---|---|---|---|")
    for lv in PLEVELS:
        for st in (5, 15, 30):
            for rel in ((True, False) if (lv == MAIN_LEVEL and st == 15) else (True,)):
                T = M if (lv == MAIN_LEVEL and st == 15 and rel) else table(lv, st, rel); a = [r["straight"] for r in T if r["kind"] == "clean"]; b = [r["straight"] for r in T if r["kind"] == "none"]; d2, p2, _a, _b = _perm_in([(r["tk"], r["kind"] == "clean", r["straight"]) for r in T if r["kind"] in ("clean", "none")])
                P(f"| {lv} or more | {st} | {'yes' if rel else 'no (the share alone)'} | {len(a)} | {len(b)} | {med(a)} | {med(b)} | {d2:+.3f} | {p2:.1%} |" + (" MAIN" if lv == MAIN_LEVEL and st == 15 and rel else ""))
    P("| the session is split after | with fundamental news: both parts the same way | without |"); P("|---|---|---|")
    for sp in (30, 60, 120):
        T = table(MAIN_LEVEL, 15, True, sp); a = [r["cont"] for r in T if r["kind"] == "clean" and r["cont"] == r["cont"]]; b = [r["cont"] for r in T if r["kind"] == "none" and r["cont"] == r["cont"]]; P(f"| {sp} minutes | {(format(100.0 * np.mean(a), '.0f') + '% of ' + str(len(a))) if a else ''} | {(format(100.0 * np.mean(b), '.0f') + '% of ' + str(len(b))) if b else ''} |")
    return dict(clean=nf, none=nn, diff=dif, chance=pv, dir_days=len(dd), dir_hit=hit, yes=bool(nf >= MIN_DAYS and nn >= MIN_DAYS and dif > 0 and pv < 0.05))


def cmd_press(verdict: bool, as_is: bool = False):
    """THE PRESS OF THE PAST, THE TEST THAT IS READ ONCE. Stories from the index's plain files (stamped by the index at the time; no hindsight), Claude's blind reading v2, the stored minute prices. Fixed in TRACK 3.176 before its run"""
    from src import gemini_watch as W
    H, R = _press_load(); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    if not H: raise SystemExit("No story of the new kind on file. Run first:  python -m src.press_index stories")
    print("Listing the sessions with stored minute prices (free; Yahoo) ...", flush=True); want = {(tk, d) for tk in W.POOL for d, _a, _b in _windows(tk) if d <= PRESS_LAST}; have = {(r.get("tk"), r.get("day")) for r in _jl(PDONE)}; cov = want & have
    keys = {(h["tk"], h["head"][:150]) for h in H}; nread = sum(1 for k in keys if k in R); days = sorted({d for _t, d in cov}); miss = sorted({d for _t, d in want - have})
    P(""); P(f"THE PRESS OF THE PAST, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Share-days with stored minute prices: {len(want)}; covered by the files on this computer: {len(cov)}" + (f" ({days[0]} to {days[-1]})" if days else "") + (f"; NOT covered: the sessions of {', '.join(miss)}" if miss else "") + ".")
    P(f"Stories with 2 or more publishers: {len(H):,} ({sum(1 for h in H if h['n_pub'] >= 3):,} with 3 or more, {sum(1 for h in H if h['n_pub'] >= 5):,} with 5 or more). Headlines read by Claude (prompt {READ_V2}): {nread:,} of {len(keys):,}.")
    if nread < 0.99 * len(keys): P(f"-> NOT RUN: {len(keys) - nread:,} headlines are not read yet (99% must be read). Run:  python -m src.news_backtest press --read --max-usd 6   (quote: about US${(len(keys) - nread) * READ2_USD:.2f})"); return
    if nread < len(keys): P(f"NOTE: {len(keys) - nread} headlines could not be read; their stories are left out.")
    X = [R[k] for k in keys if k in R]; ab = [r for r in X if r.get("about")]
    P(f"Claude's sorting of the {len(X):,} headlines: about the company {len(ab):,} ({100.0 * len(ab) / len(X):.0f}%), not about it {len(X) - len(ab):,}. Of those about it: business {sum(r['cls'] == 'business' for r in ab):,}, analyst's view {sum(r['cls'] == 'analyst' for r in ab):,}, other {sum(r['cls'] == 'other' for r in ab):,}; "
      f"direction up {sum(r['dir'] == 'up' for r in ab):,}, down {sum(r['dir'] == 'down' for r in ab):,}, none {sum(r['dir'] not in ('up', 'down') for r in ab):,}.")
    bytk = Counter(k[0] for k in keys); nab = Counter(k[0] for k in keys if k in R and not R[k].get("about")); P("Not about the company, by name: " + ", ".join(f"{tk} {nab[tk]} of {bytk[tk]}" for tk, _n in bytk.most_common(8)) + ".")
    if not verdict:
        P("-> NOT RUN. Everything is in place. The test is read ONCE (TRACK 3.172, 3.176). " + (f"{len(want) - len(cov)} share-days are still not covered: download them first (python -m src.press_index history --days 37). " if want - cov else "") + "To read it:  python -m src.news_backtest press --verdict"); return
    if (want - cov) and not as_is and not PVERDICT.exists():
        P(f"-> NOT READ YET: {len(want) - len(cov)} of {len(want)} share-days are not covered by the files (the sessions of {', '.join(miss)}). The rule (TRACK 3.176): the verdict is read on the whole press of the past. Run the download once more:  caffeinate -dims python -m src.press_index history --days 37"); P("   If the download was refused twice after 30 Dec, the verdict is read on what is here, and that is said in the record:  python -m src.news_backtest press --verdict --as-is"); return
    old = None
    try: old = json.loads(PVERDICT.read_text())
    except Exception: pass
    if want - cov: P(f"NOTE: read on {len(cov)} of {len(want)} share-days; the files of the other sessions could not be downloaded.")
    P(""); P("THE VERDICT" + (f" (first read on {old.get('at', '?')} on {old.get('share_days', '?')} share-days; this is a repeat run)" if old else " (first reading)") + f". Entry {LAG_FILES} minutes after the index saw the story's 2nd, 3rd or 5th publisher; out at the session's last price; one trade a share a day (the first story); long US$70,000, short US$35,000; after fees and spread. Headlines not about the company and headlines that report a price move are left out.")
    P("'against the pool' = less what the other pool shares did over the same minutes. bp = hundredths of a percent.")
    print("   reading the minute prices of all pool shares ...", flush=True); pool_px(); res = {}
    # ---- T1: both sides
    P(""); P("T1. BOTH SIDES on Claude's direction, business stories"); P("| publishers | trades | average after cost, bp | against the pool, bp | earlier half of the days | later half | won | reached by a coin toss on the direction |"); P("|---|---|---|---|---|---|---|---|")
    for lv in PLEVELS:
        T = trades(_press_D(H, R, lv), 0, "claude", ("business",), "first", pool=True)
        if not T: P(f"| {lv} or more | 0 | | | | | | |"); continue
        dd = sorted({t["day"] for t in T}); hh = set(dd[: (len(dd) + 1) // 2]); A = [t["bp"] for t in T if t["day"] in hh]; Bq = [t["bp"] for t in T if t["day"] not in hh]; xb = [t["xbp"] for t in T if t.get("xbp") == t.get("xbp")]; m = mixes(T)
        P(f"| {lv} or more{' (MAIN)' if lv == MAIN_LEVEL else ''} | {len(T)} | {np.mean([t['bp'] for t in T]):+.1f} | {(format(np.mean(xb), '+.1f') if xb else 'n/a')} | {np.mean(A):+.1f} | {(format(np.mean(Bq), '+.1f') if Bq else 'n/a')} | {100.0 * sum(t['bp'] > 0 for t in T) / len(T):.0f}% | {m:.1%} |")
        if lv == MAIN_LEVEL: res["both"] = dict(n=len(T), bp=float(np.mean([t["bp"] for t in T])), a=float(np.mean(A)), b=float(np.mean(Bq)) if Bq else float("nan"), chance=m)
    Tc = trades([dict(d, cls="business") for d in _press_D(H, R, MAIN_LEVEL) if d["cls"] == "other"], 0, "claude", ("business",), "first", pool=True)
    if Tc: xb = [t["xbp"] for t in Tc if t.get("xbp") == t.get("xbp")]; P(f"| control: 'other' stories, {MAIN_LEVEL} or more | {len(Tc)} | {np.mean([t['bp'] for t in Tc]):+.1f} | {(format(np.mean(xb), '+.1f') if xb else 'n/a')} | | | {100.0 * sum(t['bp'] > 0 for t in Tc) / len(Tc):.0f}% | {mixes(Tc):.1%} |")
    # ---- T2: one side only
    P(""); P("T2. UP ONLY AND DOWN ONLY, business stories"); P("| publishers | Claude's sureness | UP only: trades | average after cost, bp | against the pool, bp | won | by chance | DOWN only: trades | average after cost, bp | against the pool, bp | won | by chance |"); P("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for lv in PLEVELS:
        for cf in (0.0, 0.6):
            cells = []
            for sd in (1, -1):
                T = trades(_press_D(H, R, lv), 0, "claude", ("business",), "first", conf=cf, side=sd, pool=True); xb = [t["xbp"] for t in T if t.get("xbp") == t.get("xbp")]; f = flips(T) if T else float("nan")
                cells.append(f"{len(T)} | {np.mean([t['bp'] for t in T]):+.1f} | {(format(np.mean(xb), '+.1f') if xb else 'n/a')} | {100.0 * sum(t['bp'] > 0 for t in T) / len(T):.0f}% | {f:.1%}" if T else "0 | | | | ")
                if lv == MAIN_LEVEL and cf == 0.0: res["up" if sd == 1 else "down"] = dict(n=len(T), bp=float(np.mean([t["bp"] for t in T])) if T else float("nan"), x=float(np.mean(xb)) if xb else float("nan"), chance=f)
            P(f"| {lv} or more{' (MAIN)' if lv == MAIN_LEVEL and not cf else ''} | {'any' if not cf else '0.6 or more'} | {cells[0]} | {cells[1]} |")
    P(""); P(f"T1b. THE HOLDING TIME, business stories, {MAIN_LEVEL} publishers or more. MAIN: out at the session's last price (the founder's rule of 28 Dec). The other rows are shown and decide nothing.")
    P("| out | BOTH SIDES: trades | average after cost, bp | by a coin toss | UP ONLY: trades | against the pool, bp | by chance | DOWN ONLY: trades | against the pool, bp | by chance |"); P("|---|---|---|---|---|---|---|---|---|---|")
    for hd in (30, 60, 120, 0):
        row = []
        for sd in (0, 1, -1):
            T = trades(_press_D(H, R, MAIN_LEVEL), 0, "claude", ("business",), "first", side=sd, pool=True, hold=hd); xb = [t["xbp"] for t in T if t.get("xbp") == t.get("xbp")]
            row.append("0 | | " if not T else f"{len(T)} | {np.mean([t['bp'] for t in T]):+.1f} | {mixes(T):.1%}" if sd == 0 else f"{len(T)} | {(format(np.mean(xb), '+.1f') if xb else 'n/a')} | {flips(T):.1%}")
        P(f"| {'the last price of the session (MAIN)' if not hd else f'after {hd} minutes'} | " + " | ".join(row) + " |")
    # ---- T3 and T4: the kind and the size, on the 60 minutes after the story
    S3 = {}; S4 = {}
    for d in sorted(_press_D(H, R, MAIN_LEVEL), key=lambda d: d["t"]):
        if d["recap"] or not len(bars(d["tk"])): continue
        e = (d["t"] + pd.Timedelta(minutes=1)).floor("min"); day = e.strftime("%Y-%m-%d")
        if day not in tdays(d["tk"]): continue
        v = _react(d["tk"], e)
        if v != v: continue
        S3.setdefault((d["tk"], day, d["cls"]), v); S4.setdefault((d["tk"], day), (d["size"], v))      # the first story of its kind on that share-day; the first story of the share-day
    EV = {}
    for d in sorted(_press_D(H, R, MAIN_LEVEL), key=lambda d: d["t"]):      # the same stories, the move measured over 15, 30 and 120 minutes (60 is MAIN; the others are shown and decide nothing)
        if d["recap"] or not len(bars(d["tk"])): continue
        e = (d["t"] + pd.Timedelta(minutes=1)).floor("min"); day = e.strftime("%Y-%m-%d")
        if day in tdays(d["tk"]) and (d["tk"], day, d["cls"]) not in EV: EV[(d["tk"], day, d["cls"])] = (e, d["size"], d["t"])
    WIN = {}
    for w in (15, 30, 60, 120):
        V = {k: _react(k[0], e, w) for k, (e, sz, t) in EV.items()}; V = {k: v for k, v in V.items() if v == v}; fst = {}
        for k in sorted(V, key=lambda k: EV[k][2]): fst.setdefault((k[0], k[1]), k)
        WIN[w] = ([v for k, v in V.items() if k[2] == "business"], [v for k, v in V.items() if k[2] == "other"], [V[k] for k in fst.values() if EV[k][1] >= 2], [V[k] for k in fst.values() if EV[k][1] <= 1])
    bz = [v for (tk, day, c), v in S3.items() if c == "business"]; ot = [v for (tk, day, c), v in S3.items() if c == "other"]; an = [v for (tk, day, c), v in S3.items() if c == "analyst"]; p3 = _perm(bz, ot)
    P(""); P(f"T3. THE KIND OF NEWS. Stories that reached {MAIN_LEVEL} publishers inside the session: how far the share moved against the pool in the next 60 minutes (without its sign). The first story of each kind on a share-day.")
    P("| kind (Claude) | stories | middle move, bp | average move, bp |"); P("|---|---|---|---|")
    for nm, v in (("business", bz), ("analyst's view", an), ("other", ot)): P(f"| {nm} | {len(v)} | {(format(np.median(v), '.0f') if v else '')} | {(format(np.mean(v), '.0f') if v else '')} |")
    P(f"Business above other by luck alone in {p3:.1%} of 2,000 mixes of the labels.")
    P("| minutes after the story | business: stories | middle move, bp | other: stories | middle move, bp | by luck alone |"); P("|---|---|---|---|---|---|")
    for w, (a1, a2, _h, _l) in WIN.items(): P(f"| {w}{' (MAIN)' if w == 60 else ''} | {len(a1)} | {(format(np.median(a1), '.0f') if a1 else '')} | {len(a2)} | {(format(np.median(a2), '.0f') if a2 else '')} | {_perm(a1, a2):.1%} |")
    hi = [v for (s, v) in S4.values() if s >= 2]; lo = [v for (s, v) in S4.values() if s <= 1]; p4 = _perm(hi, lo)
    P(""); P(f"T4. THE SIZE. The first story of a share-day (same stories as T3, any kind): Claude's size call against the move of the next 60 minutes."); P("| Claude's size | stories | middle move, bp | average move, bp |"); P("|---|---|---|---|")
    for nm, v in (("2 or 3 (medium, large)", hi), ("0 or 1 (none, small)", lo)): P(f"| {nm} | {len(v)} | {(format(np.median(v), '.0f') if v else '')} | {(format(np.mean(v), '.0f') if v else '')} |")
    P(f"Larger above smaller by luck alone in {p4:.1%} of 2,000 mixes of the labels.")
    P("| minutes after the story | size 2 or 3: stories | middle move, bp | size 0 or 1: stories | middle move, bp | by luck alone |"); P("|---|---|---|---|---|---|")
    for w, (_a, _b, h1, l1) in WIN.items(): P(f"| {w}{' (MAIN)' if w == 60 else ''} | {len(h1)} | {(format(np.median(h1), '.0f') if h1 else '')} | {len(l1)} | {(format(np.median(l1), '.0f') if l1 else '')} | {_perm(h1, l1):.1%} |")
    sh = _press_shape(H, R, cov, P)
    # ---- the five answers, by the rules fixed before
    P(""); P("THE FIVE ANSWERS, by the rules fixed before the run (TRACK 3.171, 3.172, 3.176, 3.177):"); b = res.get("both", {}); u = res.get("up", {}); dn = res.get("down", {})
    ok1 = b.get("n", 0) >= MIN_DAYS and b.get("bp", -1) > 0 and b.get("chance", 1) < 0.05 and b.get("a", -1) > 0 and b.get("b", -1) > 0
    P(f"  1. Trading both sides on Claude's direction: {'PAYS' if ok1 else 'DOES NOT PAY'} ({b.get('n', 0)} trades, {b.get('bp', float('nan')):+.1f} bp a trade after cost, a coin toss does as well in {b.get('chance', float('nan')):.1%}; needed: 30 trades, above 0, under 5%, above 0 in both halves).")
    ok2 = u.get("n", 0) >= MIN_DAYS and u.get("x", -1) > 0 and u.get("chance", 1) < 0.05
    P(f"  2. Long only: {'GAINS' if ok2 else 'DOES NOT GAIN'} ({u.get('n', 0)} trades, {u.get('x', float('nan')):+.1f} bp a trade against the pool, by chance {u.get('chance', float('nan')):.1%}; needed: 30 trades, above 0 against the pool, under 5%). Short only: {dn.get('n', 0)} trades, {dn.get('x', float('nan')):+.1f} bp against the pool, by chance {dn.get('chance', float('nan')):.1%}.")
    ok3 = len(bz) >= MIN_DAYS and len(ot) >= MIN_DAYS and np.median(bz) > np.median(ot) and p3 < 0.05
    P(f"  3. Fundamental or not: Claude's 'business' label {'DOES' if ok3 else 'DOES NOT'} mark the news that moves the share more (needed: 30 stories of each kind, a larger middle move, under 5%).")
    ok4 = len(hi) >= MIN_DAYS and len(lo) >= MIN_DAYS and np.median(hi) > np.median(lo) and p4 < 0.05
    P(f"  4. Size of the effect: Claude's size call {'DOES' if ok4 else 'DOES NOT'} go with a larger move (same rule).")
    P(f"  5. The shape of the day: fundamental news {'DOES' if sh['yes'] else 'DOES NOT'} go with a straighter session ({sh['clean']} days with it, {sh['none']} without, inside the same shares; difference {sh['diff']:+.3f}, by luck {sh['chance']:.1%}; needed: 30 days of each kind, straighter, under 5%). The net move went the way of the news on {sh['dir_hit']} of {sh['dir_days']} days.")
    P("Limits: one month, 20 shares, a falling and rebounding December for the chip names; sites of one owner still count as several publishers; the index's times are steps of 15 minutes; a headline, not the article, was read. The forward record of the watcher decides from here.")
    PDOC.parent.mkdir(exist_ok=True); PDOC.write_text("# The press of the past: the test read once\n\nFixed in TRACK 3.176 before its run. Stories: the GDELT Project's article list (https://www.gdeltproject.org/), stamped by the index at the time. Headlines belong to their publishers.\n\n" + "\n".join(("\n" if x.startswith("| ") and i and not L[i - 1].startswith("|") else "") + x for i, x in enumerate(L)) + "\n", encoding="utf-8")
    if old is None: PVERDICT.write_text(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), share_days=len(cov), stories=len(H), both=b, up=u, down=dn, kind=dict(business=len(bz), other=len(ot), chance=p3, yes=bool(ok3)), size=dict(hi=len(hi), lo=len(lo), chance=p4, yes=bool(ok4)), pays=bool(ok1), long_gains=bool(ok2), shape=sh)) + "\n")
    print(f"-> {PDOC}" + ("" if old else f", {PVERDICT} (the first reading, kept)"))


# ================================================================ the price exam of the readers and of the kinds (TRACK 3.181)
KOUT = G / "kind_reads.jsonl"; KEXAM = G / "kind_reads_exam.jsonl"; KPROMPT = "kinds-v3-2027-01-01"; RDOC = Path("docs/news_readers_test.md"); RVERDICT = PRESS / "readers_verdict.jsonl"
FUND = {"FIN": "financing and credit", "RES": "results and guidance", "PRD": "products and services", "CUS": "customers, orders, contracts", "SUP": "supply, capacity, costs", "LAW": "law and regulation", "MGT": "management and staff", "DEAL": "deals and capital", "ECO": "economy and sector"}


def _kind_R(H: list, rows: list, only: str = "") -> dict:
    """a reader's 13 kinds, put in the form the press test uses: fundamental kinds -> 'business' (with `only`: that one kind alone, the other fundamental kinds left out), opinion -> 'analyst', noise -> 'other', a recap is marked, 'not the company' is left out"""
    import hashlib
    fp = lambda tk, t: hashlib.sha1(f"{tk}|{t[:150]}".encode("utf-8")).hexdigest()[:16]; by = {r["k"]: r for r in rows}; R = {}
    for h in H:
        r = by.get(fp(h["tk"], h["head"]))
        if r is None: continue
        k = r.get("kind"); fund = k in FUND; use = (k == only) if only else fund
        R[(h["tk"], h["head"][:150])] = dict(about=k != "NOT" and not (fund and not use), cls="business" if use else "analyst" if k == "OPN" else "other", dir={"u": "up", "d": "down"}.get(r.get("d"), "none"), size=r.get("s", 0), conf=(r.get("c") or 0) / 9.0, recap=k == "RCP", kind=k)
    return R


def _t3(H: list, R: dict) -> tuple:
    """the MAIN cell of T3 for one reader: stories that reached 3 publishers inside the session, the first of its kind on a share-day; the move against the pool over the next 60 minutes, fundamental against other"""
    S = {}
    for d in sorted(_press_D(H, R, MAIN_LEVEL), key=lambda d: d["t"]):
        if d["recap"] or not len(bars(d["tk"])): continue
        e = (d["t"] + pd.Timedelta(minutes=1)).floor("min"); day = e.strftime("%Y-%m-%d")
        if day not in tdays(d["tk"]): continue
        v = _react(d["tk"], e)
        if v == v: S.setdefault((d["tk"], day, d["cls"]), v)
    bz = [v for (a, b, c), v in S.items() if c == "business"]; ot = [v for (a, b, c), v in S.items() if c == "other"]; return bz, ot, _perm(bz, ot)


def _t5(H: list, R: dict, cov: set) -> tuple:
    """the MAIN cell of T5 for one reader: straightness on the days with fundamental news in one direction against the same share's days without any (steps of 15 minutes, against the pool, the two short sessions left out)"""
    F = _fund_days(H, R, MAIN_LEVEL); rows = []
    for tk, d in sorted(cov):
        if d in EARLY: continue
        s = _shape(tk, d, 15, True); f = F.get((tk, d))
        if s is None or (f is not None and {"up", "down"} <= f["dirs"]): continue
        rows.append((tk, f is not None, s["straight"]))
    return _perm_in(rows)


def cmd_readers():
    """THE PRICE EXAM. Which reader's 'fundamental' marks the news that moves a share, and which of the 13 kinds do. Uses the stories, the minute prices and the sessions of the press test (25 Nov to 31 Dec 2026); free. Rules fixed in TRACK 3.181 before the first run"""
    from src import gemini_watch as W
    H, R2 = _press_load(); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    if not H: raise SystemExit("No story on file. Run first:  python -m src.press_index stories")
    print("Listing the sessions with stored minute prices (free; Yahoo) ...", flush=True); want = {(tk, d) for tk in W.POOL for d, _a, _b in _windows(tk) if d <= PRESS_LAST}; cov = want & {(r.get("tk"), r.get("day")) for r in _jl(PDONE)}
    T = [r for r in _jl(KOUT) if r.get("p") == KPROMPT]; E = [r for r in _jl(KEXAM) if r.get("p") == KPROMPT]
    if not T: raise SystemExit(f"The teacher's reading is not on file ({KOUT}).")
    print("   reading the minute prices of all pool shares ...", flush=True); pool_px(); RT = _kind_R(H, T); old = None
    try: old = json.loads(RVERDICT.read_text().splitlines()[0])
    except Exception: pass
    P(""); P(f"THE PRICE EXAM OF THE READERS AND OF THE KINDS, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC" + (f" (first read on {old.get('at', '?')}; this is a repeat run)" if old else " (first reading)") + f". {len(cov)} share-days (sessions to {PRESS_LAST}); {len(H):,} stories with 2 or more publishers.")
    P("Every cell is the MAIN cell of the press test (3 publishers, 60 minutes, the session's last price). 'fundamental' = what that reader calls business (first prompt) or one of the nine fundamental kinds (13-kind prompt). bp = hundredths of a percent.")
    readers = [("Claude Sonnet 5, first prompt ('business'; the reading of 3.178)", R2, H), ("Claude Sonnet 5, 13 kinds (THE TEACHER)", RT, H)]
    for mo in sorted({r["m"] for r in E}):
        Rm = _kind_R(H, [r for r in E if r["m"] == mo]); Hm = [h for h in H if (h["tk"], h["head"][:150]) in Rm]
        readers.append((f"{mo}, 13 kinds", Rm, Hm))
        if len(Hm) < 0.9 * len(H): readers.append((f"   the teacher on the same {len(Hm):,} stories", {k: v for k, v in RT.items() if k in Rm}, Hm))
    P(""); P("1. THE READERS"); P("| reader | stories read | called fundamental | T3: fundamental stories | middle move, bp | other stories | middle move, bp | by luck | DOWN only: trades | against the pool, bp | by chance | UP only: trades | against the pool, bp | by chance | T5: days with / without | straighter by | by luck |"); P("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    res = {}
    for nm, Rr, Hr in readers:
        bz, ot, p3 = _t3(Hr, Rr); cells = []
        for sd in (-1, 1):
            Tt = trades(_press_D(Hr, Rr, MAIN_LEVEL), 0, "claude", ("business",), "first", side=sd, pool=True); xb = [t["xbp"] for t in Tt if t.get("xbp") == t.get("xbp")]; cells.append((len(Tt), float(np.mean(xb)) if xb else float("nan"), flips(Tt) if Tt else float("nan")))
        dif, p5, nf, nn = _t5(Hr, Rr, cov); nfund = sum(1 for h in Hr if Rr.get((h["tk"], h["head"][:150]), {}).get("cls") == "business" and Rr[(h["tk"], h["head"][:150])].get("about"))
        md = lambda v: (format(np.median(v), ".0f") if v else ""); res[nm.strip()] = dict(stories=len(Hr), fundamental=nfund, t3=(len(bz), float(np.median(bz)) if bz else None, len(ot), float(np.median(ot)) if ot else None, p3), down=cells[0], up=cells[1], t5=(nf, nn, dif, p5))
        P(f"| {nm} | {len(Hr):,} | {nfund:,} ({100.0 * nfund / max(len(Hr), 1):.0f}%) | {len(bz)} | {md(bz)} | {len(ot)} | {md(ot)} | {p3:.1%} | {cells[0][0]} | {cells[0][1]:+.1f} | {cells[0][2]:.1%} | {cells[1][0]} | {cells[1][1]:+.1f} | {cells[1][2]:.1%} | {nf} / {nn} | {dif:+.3f} | {p5:.1%} |")
    # ---- the kinds, by the teacher
    P(""); P("2. THE KINDS (the teacher's label). Stories of that kind that reached 3 publishers inside the session, the first of the kind on a share-day: the move against the pool in the next 60 minutes, against the stories the teacher calls noise."); P("| kind | stories | middle move, bp | average, bp | against noise: by luck | moves more than noise (20 stories or more, and under 0.56%) |"); P("|---|---|---|---|---|---|"); kinds = {}; noise = None
    for k, nm in FUND.items():
        bz, ot, p = _t3(H, _kind_R(H, T, only=k)); noise = ot; ok = bool(len(bz) >= 20 and ot and np.median(bz) > np.median(ot) and p < 0.05 / len(FUND)); kinds[k] = dict(n=len(bz), median=float(np.median(bz)) if bz else None, chance=p, yes=ok)
        P(f"| {k}: {nm} | {len(bz)} | {(format(np.median(bz), '.0f') if bz else '')} | {(format(np.mean(bz), '.0f') if bz else '')} | {(format(p, '.1%') if p == p else '')} | {'YES' if ok else 'no' if len(bz) >= 20 else 'too few'} |")
    if noise: P(f"| noise (what each kind is compared with) | {len(noise)} | {np.median(noise):.0f} | {np.mean(noise):.0f} | | |")
    # ---- the answers
    a = res["Claude Sonnet 5, 13 kinds (THE TEACHER)"]; ok3 = bool(a["t3"][0] >= MIN_DAYS and a["t3"][2] >= MIN_DAYS and a["t3"][1] > a["t3"][3] and a["t3"][4] < 0.05); ok5 = bool(a["t5"][0] >= MIN_DAYS and a["t5"][1] >= MIN_DAYS and a["t5"][2] > 0 and a["t5"][3] < 0.05); yes = [k for k, v in kinds.items() if v["yes"]]
    P(""); P("THE ANSWERS, by the rules fixed before the run (TRACK 3.181):")
    P(f"  A. The teacher's nine fundamental kinds, taken together, {'DO' if ok3 else 'DO NOT'} mark the news that moves a share more than noise ({a['t3'][0]} stories against {a['t3'][2]}; by luck {a['t3'][4]:.1%}; needed: 30 of each, a larger middle move, under 5%).")
    P(f"  B. Kinds that move a share more than noise, each tested alone (nine tests, so under 0.56% each): {', '.join(yes) if yes else 'NONE'}.")
    P(f"  C. The shape of the day with the teacher's label: fundamental news {'DOES' if ok5 else 'DOES NOT'} go with a straighter session ({a['t5'][0]} days with it, {a['t5'][1]} without, inside the same shares; {a['t5'][2]:+.3f}, by luck {a['t5'][3]:.1%}).")
    P("  D. No reader is put in use or taken out of use on this table: it is one month, and the readers were compared on the same stories only. It says where to look when the next month is read.")
    P("Limits: the same five weeks as the press test of 3.178, so the rows are not new evidence for what that test already showed (the down side against the pool); 14 readers and kinds are looked at, so one or two good-looking rows are expected by luck alone; a headline, not the article.")
    RDOC.parent.mkdir(exist_ok=True); RDOC.write_text("# The price exam of the readers and of the kinds\n\nFixed in TRACK 3.181 before its run. Headlines belong to their publishers; none is printed here.\n\n" + "\n".join(("\n" if x.startswith("| ") and i and not L[i - 1].startswith("|") else "") + x for i, x in enumerate(L)) + "\n", encoding="utf-8")
    if old is None: RVERDICT.write_text(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), share_days=len(cov), readers=res, kinds=kinds, A=ok3, B=yes, C=ok5)) + "\n")
    print(f"-> {RDOC}" + ("" if old else f", {RVERDICT} (the first reading, kept)"))


# ================================================================ the tests shown on real cases: a page of charts on this computer (TRACK 3.183)
EXDOC = Path("processed/news_examples.html")


def _svg(series: list, marks: list, lo: int = 570, hi: int = 960, unit: str = "%") -> str:
    """a small line chart. series: (name, colour, [(minute of the day, value)]); marks: (minute of the day, words, colour)"""
    W, Hh, L, R, T, B = 640, 230, 46, 26, 14, 26; vals = [v for _n, _c, pts in series for _m, v in pts if v == v] or [0.0]; y0 = min(vals + [0.0]); y1 = max(vals + [0.0]); pad = (y1 - y0) * 0.12 or 0.1; y0 -= pad; y1 += pad
    X = lambda m: L + (m - lo) / max(hi - lo, 1) * (W - L - R); Y = lambda v: T + (y1 - v) / (y1 - y0) * (Hh - T - B); o = [f'<svg viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}" xmlns="http://www.w3.org/2000/svg" style="background:#fff;border:1px solid #ddd">']
    o.append(f'<line x1="{L}" y1="{Y(0):.1f}" x2="{W - R}" y2="{Y(0):.1f}" stroke="#bbb"/>')
    for v in (y0 + pad, y1 - pad): o.append(f'<text x="{L - 4}" y="{Y(v) + 4:.1f}" font-size="10" text-anchor="end" fill="#555">{v:+.2f}{unit}</text>')
    for m in range(600, hi + 1, 60): o.append(f'<text x="{X(m):.1f}" y="{Hh - 8}" font-size="10" text-anchor="middle" fill="#555">{m // 60}:00</text><line x1="{X(m):.1f}" y1="{Hh - B}" x2="{X(m):.1f}" y2="{Hh - B + 4}" stroke="#999"/>')
    for i, (m, words, col) in enumerate(marks):
        if lo <= m <= hi: o.append(f'<line x1="{X(m):.1f}" y1="{T}" x2="{X(m):.1f}" y2="{Hh - B}" stroke="{col}" stroke-dasharray="4 3"/><text x="{X(m) + 3:.1f}" y="{T + 10 + 11 * (i % 4)}" font-size="10" fill="{col}">{words}</text>')
    for name, col, pts in series:
        p = " ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in pts if v == v)
        if p: o.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="1.6"/>')
    o.append(f'<text x="{L + 4}" y="{Hh - B - 4}" font-size="10" fill="#333">' + " &#160; ".join(f'<tspan fill="{c}">&#9632; {n}</tspan>' for n, c, _p in series) + "</text></svg>"); return "".join(o)


def cmd_examples(n: int = 6):
    """THE TESTS SHOWN ON REAL CASES. For the three questions of the price exam: what the test did with one real story or one real day, drawn with the real minute prices. A page on this computer only (the headlines belong to their publishers)"""
    import html, random
    from src import gemini_watch as W
    H, _R2 = _press_load(); T = [r for r in _jl(KOUT) if r.get("p") == KPROMPT]
    if not H or not T: raise SystemExit("The stories or the teacher's reading are not on file.")
    print("Listing the sessions with stored minute prices (free; Yahoo) ...", flush=True); cov = {(tk, d) for tk in W.POOL for d, _a, _b in _windows(tk) if d <= PRESS_LAST} & {(r.get("tk"), r.get("day")) for r in _jl(PDONE)}
    print("   reading the minute prices of all pool shares ...", flush=True); px = pool_px(); RT = _kind_R(H, T); HB = {(h["tk"], h["head"]): h for h in H}; rnd = random.Random(SEED); mod = lambda t: t.hour * 60 + t.minute; esc = html.escape; ny = lambda s: pd.Timestamp(s).tz_convert(NY) if s else None
    def paths(tk, day):
        t0 = pd.Timestamp(f"{day} 09:30", tz=NY); cl = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=close_min(day) - 1); w = px.loc[t0:cl].ffill().bfill()
        if tk not in w.columns or not len(w): return None
        o = w.drop(columns=[tk]); return (w[tk] / w[tk].iloc[0] - 1.0) * 100.0, ((o / o.iloc[0]) - 1.0).mean(axis=1) * 100.0
    def between(s, a, b):
        x = s.loc[a:b]; return float(x.iloc[-1] - x.iloc[0]) if len(x) > 1 else float("nan")
    # ---- 1 and 2: the stories the test used (the first of its kind on a share-day, 3 publishers reached inside the session)
    S = {}
    for d in sorted(_press_D(H, RT, MAIN_LEVEL), key=lambda d: d["t"]):
        if d["recap"] or not len(bars(d["tk"])): continue
        e = (d["t"] + pd.Timedelta(minutes=1)).floor("min"); day = e.strftime("%Y-%m-%d")
        if day not in tdays(d["tk"]): continue
        v = _react(d["tk"], e)
        if v == v and (d["tk"], day, d["cls"]) not in S: S[(d["tk"], day, d["cls"])] = dict(tk=d["tk"], day=day, e=e, v=v, head=d["head"], cls=d["cls"], kind=RT.get((d["tk"], d["head"][:150]), {}).get("kind", ""), dr=d["cdir"])
    def story_card(x):
        p = paths(x["tk"], x["day"]); h = HB.get((x["tk"], x["head"]), {}); t1 = ny(h.get("t1")); t3 = ny(h.get("t3")); e = x["e"]; e2 = e + pd.Timedelta(minutes=60)
        if p is None: return ""
        s, o = p; ser = [(x["tk"], "#c0392b", [(mod(t), v) for t, v in s.items()]), ("the other pool shares", "#7f8c8d", [(mod(t), v) for t, v in o.items()])]; same = t1 is not None and t1.strftime("%Y-%m-%d") == x["day"]
        marks = ([(mod(t1), "first seen", "#2980b9")] if same and mod(t1) >= 570 else []) + [(mod(e), "the test goes in", "#27ae60"), (mod(e2), "the test measures", "#8e44ad")]
        a = between(s, e, e2); b = between(o, e, e2); start = t1 if same and mod(t1) >= 570 else s.index[0]; g = between(s, start, e); gp = between(o, start, e); late = (e - t1).total_seconds() / 60 if t1 is not None else float("nan")
        txt = (f"<b>{esc(x['tk'])}, {x['day']}. {esc(x['head'])}</b><br>The teacher's kind: <b>{x['kind']}</b> ({'fundamental' if x['cls'] == 'business' else 'noise'}); direction read: {'up' if x['dr'] > 0 else 'down' if x['dr'] < 0 else 'none'}. "
               f"The index first saw it at {t1:%d %b %H:%M} New York; the third publisher came at {t3:%H:%M}; the test goes in 5 minutes later, at {e:%H:%M}: <b>{late:.0f} minutes after the first sight</b>.<br>"
               f"In the 60 minutes after the test went in, the share moved {a:+.2f}% and the other pool shares {b:+.2f}%. <b>The test wrote down the difference without its sign: {x['v']:.0f} bp.</b> "
               f"From {'the first sight' if same and mod(t1) >= 570 else 'the open'} to the moment the test went in, the share had already moved {g:+.2f}% (the others {gp:+.2f}%): that part the test does not count.")
        return f'<div class="card">{txt}<br>{_svg(ser, marks, 570, close_min(x["day"]))}</div>'
    def pick(rows, k):
        rows = sorted(rows, key=lambda x: (x["day"], x["tk"])); top = sorted(rows, key=lambda x: -x["v"])[:2]; rest = [x for x in rows if x not in top]; rnd.shuffle(rest); return top, rest[:k]
    out = ['<html><head><meta charset="utf-8"><title>The tests shown on real cases</title><style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:900px;margin:24px auto;line-height:1.45;color:#222}.card{border:1px solid #ccc;border-radius:10px;padding:12px 14px;margin:14px 0;background:#fafafa}h2{margin-top:36px}.def{background:#eef6ff;border-radius:10px;padding:10px 14px}</style></head><body>',
           f"<h1>The tests shown on real cases</h1><p>Made {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC from the stories, the teacher's reading and the minute prices on this computer. This page stays on this computer. In every chart the red line is the share and the grey line is the average of the other pool shares, both in % since 09:30 New York.</p>"]
    fz = [x for x in S.values() if x["cls"] == "business"]; nz = [x for x in S.values() if x["cls"] == "other"]
    out.append(f'<h2>Question 1. Do the nine fundamental kinds together mark news that moves a share more than noise?</h2><div class="def"><b>What the test did, step by step.</b> (1) It took every story whose first headline the teacher put in one of the nine fundamental kinds, and every story it called noise. (2) It kept a story only if its THIRD publisher appeared while the market was open. (3) It "went in" 5 minutes after that third publisher. (4) It looked 60 minutes ahead and wrote down how far the share had moved away from the other pool shares, up or down, without the sign. (5) One story of each sort a share a day: the first. (6) It compared the middle number of the {len(fz)} fundamental stories with the middle number of the {len(nz)} noise stories. Nothing else. No entry by a person, no stop, no choice of the strong stories.</div>')
    for nm, rows in (("FUNDAMENTAL stories", fz), ("NOISE stories", nz)):
        top, some = pick(rows, n); out.append(f"<h3>{nm}: the 2 largest moves the test recorded, then {len(some)} drawn by lot</h3>" + "".join(story_card(x) for x in top + some))
    out.append('<h2>Question 2. Does any single kind pass alone?</h2><div class="def"><b>What the test did.</b> The same five steps as question 1, but for one kind at a time (law and regulation, management, products, customers ...) against the same noise stories. The kinds with few stories inside the session (results, financing, deals) could not be judged at all.</div>')
    for k, nm in FUND.items():
        rows = [x for x in fz if x["kind"] == k]
        if rows: top, some = pick(rows, 2); out.append(f"<h3>{k}: {nm} &mdash; {len(rows)} stories in the test; the largest and {len(some)} by lot</h3>" + "".join(story_card(x) for x in top[:1] + some))
    # ---- 3: the shape of the day
    F = _fund_days(H, RT, MAIN_LEVEL); D = []
    for tk, day in sorted(cov):
        if day in EARLY: continue
        s = _shape(tk, day, 15, True); f = F.get((tk, day)); L = _day_logs(day)
        if s is None or L is None or (f is not None and {"up", "down"} <= f["dirs"]): continue
        D.append(dict(tk=tk, day=day, news=f is not None, dirs=sorted(f["dirs"]) if f else [], **s))
    def day_card(x):
        L = _day_logs(x["day"]); ix = list(range(0, len(L), 15)); ix = ix + ([len(L) - 1] if ix[-1] != len(L) - 1 else []); g = L.iloc[ix].diff().iloc[1:]; d = (g[x["tk"]].values - g.drop(columns=[x["tk"]]).mean(axis=1).values) * 1e4; path = np.concatenate([[0.0], np.cumsum(d)])
        heads = [h["head"] for h in H if h["tk"] == x["tk"] and h["day"] == x["day"] and h.get("n_pub", 0) >= MAIN_LEVEL and RT.get((h["tk"], h["head"][:150]), {}).get("cls") == "business" and RT[(h["tk"], h["head"][:150])].get("about")][:3]
        txt = (f"<b>{esc(x['tk'])}, {x['day']}: " + ("a day WITH fundamental news" + (f" (read as {' and '.join(x['dirs'])})" if x["dirs"] else "") if x["news"] else "a day WITHOUT fundamental news") + "</b><br>" + ("".join(f"&bull; {esc(h)}<br>" for h in heads))
               + f"The session in {len(d)} steps of 15 minutes, the share less the other pool shares. Net move: {abs(d.sum()):.0f} bp. All the moves up and down added: {np.abs(d).sum():.0f} bp. <b>Straightness = {abs(d.sum()):.0f} / {np.abs(d).sum():.0f} = {x['straight']:.2f}</b> (1.00 = a straight slope).")
        return f'<div class="card">{txt}<br>{_svg([(x["tk"] + " less the other pool shares, bp since 09:30", "#c0392b", [(570 + i, v) for i, v in zip(ix, path)])], [], 570, close_min(x["day"]), " bp")}</div>'
    wn = [x for x in D if x["news"]]; nn = [x for x in D if not x["news"]]
    out.append(f'<h2>Question 3. Your slope hypothesis</h2><div class="def"><b>What the test did.</b> (1) A share-day counts as "with fundamental news" when a story of a fundamental kind with 3 publishers or more was first seen between the close before and this close, and the day&#39;s stories do not point both up and down. (2) The session is cut into steps of 15 minutes; in each step the share&#39;s move less the other pool shares&#39; move. (3) Straightness = the net move of the day divided by all the moves up and down added. (4) It compared the {len(wn)} days with news with the {len(nn)} days without, inside the same share. The test looks at the WHOLE session from 09:30, not from the moment of the news, and it takes every such day, not the ones a trader would pick.</div>')
    for nm, rows in (("Days WITH fundamental news", wn), ("Days WITHOUT fundamental news", nn)):
        rows = sorted(rows, key=lambda x: (x["day"], x["tk"])); top = sorted(rows, key=lambda x: -x["straight"])[:2]; low = sorted(rows, key=lambda x: x["straight"])[:1]; rest = [x for x in rows if x not in top and x not in low]; rnd.shuffle(rest)
        out.append(f"<h3>{nm}: the 2 straightest, the least straight, then {min(n, len(rest))} drawn by lot</h3>" + "".join(day_card(x) for x in top + low + rest[:n]))
    out.append("</body></html>"); EXDOC.parent.mkdir(exist_ok=True); EXDOC.write_text("\n".join(out), encoding="utf-8")
    late = sorted((x["e"] - ny(HB[(x["tk"], x["head"])]["t1"])).total_seconds() / 60 for x in fz if (x["tk"], x["head"]) in HB and HB[(x["tk"], x["head"])].get("t1"))
    print(f"{len(fz)} fundamental and {len(nz)} noise stories, {len(wn)} days with news and {len(nn)} without. The test went in a middle {late[len(late) // 2]:.0f} minutes after the index first saw a fundamental story." if late else "")
    print(f"-> {EXDOC}   Open it with:  open {EXDOC}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run", "read", "backfill", "fresh", "group", "press", "readers", "examples"]); ap.add_argument("--read", action="store_true"); ap.add_argument("--verdict", action="store_true"); ap.add_argument("--as-is", action="store_true"); ap.add_argument("--max-usd", type=float, default=None); ap.add_argument("--keep", type=int, default=KEEP); ap.add_argument("--names", default=FRESH_NAMES); ap.add_argument("--every", type=int, default=60); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    mx = a.max_usd
    if a.cmd == "examples": cmd_examples()
    elif a.cmd == "readers": cmd_readers()
    elif a.cmd == "press": cmd_press_read(6.0 if mx is None else mx) if a.read else cmd_press(a.verdict, a.as_is)
    elif a.cmd == "run": cmd_run()
    elif a.cmd == "read": cmd_read(1.0 if mx is None else mx)
    elif a.cmd == "backfill": cmd_backfill(0.0 if mx is None else mx, a.keep)
    elif a.cmd == "fresh": cmd_fresh([x.strip().upper() for x in a.names.split(",") if x.strip()], a.every, 0.0 if mx is None else mx, a.check)
    else: cmd_group(0.0 if mx is None else mx)
