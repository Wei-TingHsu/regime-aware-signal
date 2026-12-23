"""gemini_watch.py -- the Gemini watcher: finds the news the engine did not have, names who carried it first, and keeps the key-word pool.

Founder, 22 Dec 2026: 'start with making the gemini detecting new list of news sources & the new key word detector pool code first, because I am
nearly checking this everyday with you about whether our engine has gotten this or that sort of news ... let gemini and the key word detector
pool go working online first.' Registered in TRACK 3.159 before the first run.

What it does (nothing here is a trading rule; nothing is put on the page yet):
  GM-1  PRICE TRIGGER. Every two minutes the 1-minute prices of the 20 pool stocks are read (Yahoo, free). A question goes to Gemini when a stock
        moves and the engine holds no item of that company from the 60 minutes before. Four triggers, each logged under its own code:
          T1  2% within 5 minutes                      (the founder's setting of 19 Dec)
          T4  3% within 30 minutes
          T2  3% against the last close, outside the session or in its first 5 minutes   (once a day per stock)
          T3  5% against the last close inside the session                                (once a day per stock and direction)
        T2 to T4 were added on 22 Dec: on 10 Dec (NVIDIA -5.85%) and 17 Dec (+12.89%) T1 would not have fired once.
  SWEEP One question per watched name (the 16 of the missed-news detector), as often as the day's search count allows: 'which news of the last hours could move
        this share'. Every story is compared with the listener's log, the market-wide wire and the press file on this computer.
  GM-2  WHO CARRIED IT FIRST. For every story the engine did not have, the publisher Gemini names as first is counted. First on 3 stories within
        30 days = a candidate source (to be connected privately and raced by delay; read for money only after a test, rule of 20 Nov).
  POOL  THE KEY-WORD POOL (founder's design of 19 Dec). Words and two-word phrases are counted in all titles of the last 10 days (listener, wire,
        press file, Gemini's stories). A word that is not a watched name ENTERS with 8 titles of 3 publishers, and only if it is NEW (at least
        three times as frequent as in the 50 days before): rule B 'titles alone'; rule A when it also stands in 2 filings or readings of
        watched companies. Both rules are logged side by side. It LEAVES under 3 titles (an absolute count). While a word is in the pool Gemini
        is asked about it at each sweep (the 8 most frequent words).

What Gemini's answer is and is not. The stories, their times and 'who was first' are Gemini's statements from Google's index: UNVERIFIED until a
source is connected and raced. The search tool needs a key of a Google project WITH BILLING (it does not work on the free tier). Google's list
(read 22 Dec 2026): each search query the model runs is counted, 5,000 a month free, then US$14 per 1,000, at most 1,500 a day; tokens of
gemini-3.5-flash-lite US$0.30 in and US$2.50 out per million. Every question's queries and tokens are written down, so the cost is measured.
THE SEARCH COUNT IS DESIGNED FROM THE 5,000 FREE SEARCHES (founder, 23 Dec: 'why couldnt we set this as the limit and then design the search count?').
  searches left this month at the start of today = 5,000 - 100 kept back for price triggers - searches used before today
  day-units left = weekdays left in the month (today included) + 0.2 x weekend days left
  today's count = searches left / day-units left (x 0.2 on a weekend day)            -> about 210 on a weekday of a full month
  today's count is split: 65% sweeps, 10% the pool's words, 25% price triggers. A trigger may borrow from later days, up to twice today's count.
  questions = searches / the measured searches per question (3 is assumed until 10 questions have been measured)
  sweeps: the 6 first names are asked twice as often as the other 10, at times spread evenly between 04:00 and 20:00 New York.
What is not used on one day flows to the days that are left, and a month that starts late (December 2026) asks more often.
`python -m src.gemini_watch plan` prints today's count and the times; it asks nothing.

    export GEMINI_API_KEY=...                        # typed by the founder in the window, never pasted in a chat
    python -m src.gemini_watch test                  # ONE question (NVIDIA, last 24 hours): shows the raw answer, the stories read from it, the cost
    python -m src.gemini_watch plan                  # free: today's search count and the sweep times; asks nothing
    python -m src.gemini_watch sweep                 # one sweep now: 16 names + the pool's words -> docs/GEMINI_WATCH.md
    caffeinate -i python -m src.gemini_watch run     # Window 4, stays on: price triggers + the day's sweeps. Stop with Ctrl+C.
    python -m src.gemini_watch pool                  # free: recount the key-word pool and rewrite the page; asks nothing
    python -m src.gemini_watch held --set dec22      # free: does the engine hold these facts, where and since when (or --words "word one, word two")
"""
from __future__ import annotations
import argparse, calendar, json, math, os, re, subprocess, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); TPE = ZoneInfo("Asia/Taipei"); PT = ZoneInfo("America/Los_Angeles")      # Google's billing month starts on the 1st; its day limits follow Pacific time
G = Path("data_provenance/gemini"); ASKS = G / "asks.jsonl"; STORIES = G / "stories.jsonl"; TRIG = G / "triggers.jsonl"; POOLF = G / "pool.json"; DELAY = G / "price_delay.csv"; STATE = G / "state.json"; REFUSED = G / "refused.jsonl"; ALERTS = G / "alerts.json"; BEATF = G / "beat.json"; DOC = Path("docs/GEMINI_WATCH.md")
WORDLISTS = [(Path("data_provenance/wordlists/raw/google-10000-english.txt"), "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt", 10000),      # the 10,000 most common words of Google's count of web text
             (Path("data_provenance/wordlists/raw/en_50k.txt"), "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt", 20000)]      # the 20,000 most common words of film and television subtitles (everyday verbs the first list lacks)
LOG = Path("data_provenance/live/events.jsonl"); WIRE = Path("data_provenance/live/market_wire.jsonl"); PRESS = Path("data_provenance/press_wire/raw/press.jsonl"); FILED = Path("data_provenance/live/docs")
MODEL = "gemini-3.5-flash-lite"; PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.1-flash-lite": (0.25, 1.50), "gemini-3.8-flash": (0.75, 3.75), "gemini-3.6-flash": (0.75, 3.75)}      # US$ per million tokens in / out, Google's list of 22 Dec 2026
FREE_Q = 5000; Q_PRICE = 14.0; RESERVE = 100; SHARE = {"sweep": 0.65, "pool": 0.10, "trigger": 0.25}; WEEKEND = 0.2; Q_GUESS = 3.0; GOOGLE_DAY = 1500; QUIET = 30; SPAN = (4, 20); POOL_VERSION = 3
NAMES = {"NVDA": "Nvidia", "AMD": "Advanced Micro Devices (AMD)", "MU": "Micron Technology", "INTC": "Intel", "AVGO": "Broadcom", "SNDK": "SanDisk", "SKHY": "SK Hynix", "ORCL": "Oracle", "TSM": "TSMC (Taiwan Semiconductor)", "CRWD": "CrowdStrike",
         "GOOG": "Alphabet (Google)", "META": "Meta Platforms", "AMZN": "Amazon", "MSFT": "Microsoft", "OPENAI": "OpenAI", "ANTHROPIC": "Anthropic",
         "AAPL": "Apple", "CSCO": "Cisco", "EMR": "Emerson Electric", "GE": "GE Aerospace", "IBM": "IBM", "QCOM": "Qualcomm", "TXN": "Texas Instruments"}
TIER1 = ["NVDA", "OPENAI", "ANTHROPIC", "MU", "AVGO", "ORCL"]; TIER2 = ["AMD", "INTC", "SNDK", "SKHY", "TSM", "CRWD", "GOOG", "META", "AMZN", "MSFT"]; WATCHED = TIER1 + TIER2      # the 16 names of the missed-news detector, the most market-moving first
POOL = ["AAPL", "AMD", "AMZN", "AVGO", "CRWD", "CSCO", "EMR", "GE", "GOOG", "IBM", "INTC", "META", "MSFT", "MU", "NVDA", "ORCL", "QCOM", "SNDK", "TSM", "TXN"]      # docs/POOL_PLAN.md
STOP = set("""about above after again against also amid among and another any are around back because been before being below between both but can could does down during each even every first for from had has have her here his how into its just last
latest less like made make many may more most much must near new next not now off one only other our out over own per said same say says she should since some still such than that the their them then there these they this those through too
under until upon very was way were what when where which while who why will with would year years you your yours month months week weeks day days today tomorrow yesterday monday tuesday wednesday thursday friday saturday sunday
january february march april june july august september october november december stock stocks share shares price prices market markets news report reports reported reportedly analyst analysts buy sell hold rating target
inc corp corporation company companies nasdaq nyse ticker billion million trillion percent quarter quarterly annual results announces announced announcement update updates says amid falls fall fell rises rise rose gains gain drops drop
jumps jump slips slip surges surge plunges plunge tumbles tumble premarket pre-market trading traded investors investor wall street here's what's that's it's items item form filing filed files notice notices federal register
united states america american national department administration president presidential secretary office bureau commission committee program programs project projects agreement agreements framework support policy general service services system systems international global
documents document issues issue order orders review reviews rule rules regulations regulation proposed final agency information collection activities comment request public meeting meetings statement statements press release releases""".split())
NAMEWORDS = {w.lower() for v in NAMES.values() for w in re.findall(r"[A-Za-z]+", v)} | {k.lower() for k in NAMES} | {"google", "tsmc", "hynix", "sandisk", "nvidia's", "openai's"}


def _now(): return datetime.now(timezone.utc)


def _t(raw):
    try: t = datetime.fromisoformat(str(raw).strip().replace("Z", "+00:00"))
    except Exception: return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try: out.append(json.loads(ln))
            except Exception: pass
    return out


def _add(p: Path, row: dict):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


def _ok(w: str) -> bool:
    return (len(w) >= 4 or (len(w) >= 3 and any(c.isdigit() for c in w))) and w not in STOP and w not in NAMEWORDS and not w.replace(".", "").replace("-", "").isdigit()


def terms(text: str) -> set:
    """the words of a title that could be a new key word, and the pairs of neighbours among them"""
    raw = [w.strip(".'-").lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9\.\-']*", str(text))]; keep = [w if _ok(w) else None for w in raw]
    return {k for k in keep if k} | {a + " " + b for a, b in zip(keep, keep[1:]) if a and b}


def items(days: int = 60) -> list:
    """everything the engine holds: the listener's items, the market-wide wire, the press file kept on this computer"""
    out = []; lim = _now() - timedelta(days=days)
    for r in _jl(LOG):
        t = _t(r.get("published")) or _t(r.get("seen")); rd = r.get("read") if isinstance(r.get("read"), dict) else {}
        if t and t >= lim: out.append(dict(t=t, title=str(r.get("title", "")), pub=str(r.get("source", "")), ticker=str(r.get("ticker", "")), kind="listener", reading=" ".join(str(rd.get(k, "")) for k in ("event_type", "evidence", "affected"))))
    for p, kind in ((WIRE, "wire"), (PRESS, "press")):
        for r in _jl(p):
            t = _t(r.get("published")) or _t(r.get("seen"))
            if t and t >= lim: out.append(dict(t=t, title=str(r.get("title", "")), pub=str(r.get("source", "")).split(":")[0], ticker="", kind=kind, reading=""))
    for it in out: it["_terms"] = terms(it["title"] + " " + it["reading"])
    return out


# ---------------------------------------------------------------- the question to Gemini

def usage() -> dict:
    A = _jl(ASKS); now = datetime.now(NY); d = now.strftime("%Y-%m-%d"); m = datetime.now(PT).strftime("%Y-%m"); z = datetime(2000, 1, 1, tzinfo=timezone.utc)
    day = [a for a in A if str(a.get("ny", ""))[:10] == d]; mon = [a for a in A if (_t(a.get("at")) or z).astimezone(PT).strftime("%Y-%m") == m]
    q = sum(a.get("n_queries", 0) for a in mon); tok = sum(a.get("cost_tokens_usd", 0.0) for a in mon)
    meas = [a.get("n_queries", 0) for a in A if a.get("n_queries", 0) > 0][-50:]; by = {k: sum(a.get("n_queries", 0) for a in day if a.get("kind") == k) for k in ("sweep", "pool", "trigger")}
    return dict(day_q=sum(a.get("n_queries", 0) for a in day), day_n=len(day), mon_q=q, mon_n=len(mon), mon_tokens_usd=tok, mon_search_usd=max(0, q - FREE_Q) / 1000.0 * Q_PRICE, by=by, qbar=(sum(meas) / len(meas)) if len(meas) >= 10 else Q_GUESS, measured=len(meas))


def _notify(msg: str):
    """a notice on the Mac's screen; silent when that is not possible"""
    try: subprocess.run(["osascript", "-e", 'display notification "' + msg.replace('"', "'")[:180] + '" with title "Signal engine"'], capture_output=True, timeout=5)
    except Exception: pass


def alert():
    """say once when half, four fifths and all of the month's free searches are used"""
    u = usage(); m = datetime.now(PT).strftime("%Y-%m")
    try: st = json.loads(ALERTS.read_text())
    except Exception: st = {}
    done = st.setdefault(m, [])
    for pct in (50, 80, 100):
        if u["mon_q"] >= FREE_Q * pct / 100 and pct not in done:
            done.append(pct); msg = f"Gemini searches: {u['mon_q']:,} of the {FREE_Q:,} free used this month ({pct}%)" + (". The watcher asks nothing more until the 1st." if pct == 100 else ""); print("  ALERT: " + msg); _notify(msg)
    G.mkdir(parents=True, exist_ok=True); ALERTS.write_text(json.dumps(st))


def refused() -> dict:
    """the questions that were NOT sent because of the limit: the measure of whether 5,000 a month is enough"""
    R = _jl(REFUSED); d = datetime.now(NY).strftime("%Y-%m-%d"); m = datetime.now(PT).strftime("%Y-%m"); z = datetime(2000, 1, 1, tzinfo=timezone.utc)
    mon = [r for r in R if (_t(r.get("at")) or z).astimezone(PT).strftime("%Y-%m") == m]
    return dict(day=sum(str(r.get("ny", ""))[:10] == d for r in R), mon=len(mon), by={k: sum(r.get("kind") == k for r in mon) for k in ("sweep", "pool", "trigger")})


def plan(now=None) -> dict:
    """today's search count, designed from the 5,000 free searches a month (the arithmetic is in the note at the top of this file)"""
    now = now or datetime.now(NY); u = usage(); last = calendar.monthrange(now.year, now.month)[1]
    units = sum(1.0 if datetime(now.year, now.month, d).weekday() < 5 else WEEKEND for d in range(now.day, last + 1)); wt = 1.0 if now.weekday() < 5 else WEEKEND
    left0 = max(0, FREE_Q - RESERVE - (u["mon_q"] - u["day_q"])); day = min(GOOGLE_DAY - 100, left0 / units * wt) if units else 0.0; q = u["qbar"]; ns = day * SHARE["sweep"] / q
    k2 = int(ns // (2 * len(TIER1) + len(TIER2))); k1 = 2 * k2
    if k2 == 0: k1 = 1 if ns >= len(TIER1) else 0; k2 = 1 if ns >= len(WATCHED) else 0
    def times(k): return [f"{int(h):02d}:{int(round((h % 1) * 60)) % 60:02d}" for h in (SPAN[0] + (i + 0.5) * (SPAN[1] - SPAN[0]) / k for i in range(k))]
    return dict(day=f"{now:%Y-%m-%d}", left0=int(left0), units=round(units, 1), today=round(day), sweep_q=round(day * SHARE["sweep"]), pool_q=round(day * SHARE["pool"]), trigger_q=round(day * SHARE["trigger"]), qbar=round(q, 2), measured=u["measured"],
                k1=k1, k2=k2, times1=times(k1) if k1 else [], times2=times(k2) if k2 else [], look1=int(math.ceil(16 / k1)) + 3 if k1 else 30, look2=int(math.ceil(16 / k2)) + 3 if k2 else 30, pool_n=int(day * SHARE["pool"] / q))


def plan_text(P: dict) -> str:
    return (f"Search count for {P['day']} (New York): {P['left0']:,} of the {FREE_Q:,} free searches left at the start of the day ({RESERVE} kept back for triggers), {P['units']} day-units left in the month -> today {P['today']} searches: "
            f"sweeps {P['sweep_q']}, pool words {P['pool_q']}, price triggers {P['trigger_q']} (may borrow up to {2 * P['today']}). At {P['qbar']} searches a question ({'measured on ' + str(P['measured']) + ' questions' if P['measured'] >= 10 else 'assumed until 10 are measured'}): "
            f"the 6 first names {P['k1']} times ({', '.join(P['times1']) or 'not today'}), the other 10 names {P['k2']} times ({', '.join(P['times2']) or 'not today'}), {P['pool_n']} questions on pool words.")


def allowed(kind: str):
    """may one more question of this kind be sent now? The count is in searches, as Google counts them."""
    u = usage(); P = plan()
    if u["mon_q"] >= FREE_Q: return False, f"the month's {FREE_Q:,} free searches are used"
    if kind == "test": return True, ""
    if kind == "trigger": return (u["day_q"] < 2 * max(P["today"], 30), f"price triggers borrowed up to twice today's count ({u['day_q']} searches today)")
    if u["mon_q"] >= FREE_Q - RESERVE: return False, f"only the {RESERVE} searches kept back for price triggers are left this month"
    if u["by"].get(kind, 0) >= P[kind + "_q"] or u["day_q"] >= P["today"]: return False, f"today's count for {'sweeps' if kind == 'sweep' else 'pool words'} is used ({u['by'].get(kind, 0)} of {P[kind + '_q']} searches; {u['day_q']} of {P['today']} today)"
    return True, ""


def _post(model: str, body: dict, key: str) -> dict:
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: msg = json.loads(e.read()).get("error", {}).get("message", "")
        except Exception: msg = ""
        raise RuntimeError(f"Gemini answered {e.code}: {msg[:300]}" + (" -- the search tool needs a key of a project WITH BILLING turned on" if e.code in (403, 429) else ""))


def ask(prompt: str, kind: str, name: str, trigger: str = "", model: str = MODEL):
    """one question with Google Search switched on. Returns (text, stories, row) or None when a cap is reached or the call failed."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise SystemExit("GEMINI_API_KEY is not set. Type it yourself in this window:  export GEMINI_API_KEY=...   (a key of a Google project with billing turned on; leave that line out when you paste output)")
    ok, why = allowed(kind)
    if not ok: _add(REFUSED, dict(at=_now().isoformat(timespec="seconds"), ny=datetime.now(NY).strftime("%Y-%m-%d %H:%M"), kind=kind, name=name, why=why)); print(f"  no question sent for {name}: {why}"); return None
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "tools": [{"google_search": {}}], "generationConfig": {"temperature": 0.0, "maxOutputTokens": 2000}}
    row = dict(at=_now().isoformat(timespec="seconds"), ny=datetime.now(NY).strftime("%Y-%m-%d %H:%M"), kind=kind, name=name, trigger=trigger, model=model)
    try: J = _post(model, body, key)
    except Exception as e:
        row.update(error=str(e)[:300], n_queries=0, cost_tokens_usd=0.0); _add(ASKS, row); print(f"  {name}: {str(e)[:200]}"); return None
    c = (J.get("candidates") or [{}])[0]; text = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if isinstance(p, dict)); gm = c.get("groundingMetadata") or {}
    q = [x for x in gm.get("webSearchQueries", []) if str(x).strip()]; dom = [str((ch.get("web") or {}).get("title", "")) for ch in gm.get("groundingChunks", [])]; um = J.get("usageMetadata") or {}
    tin = int(um.get("promptTokenCount", 0)) + int(um.get("toolUsePromptTokenCount", 0)); tout = int(um.get("candidatesTokenCount", 0)) + int(um.get("thoughtsTokenCount", 0)); pi, po = PRICES.get(model, (0.75, 3.75))
    S = parse(text); row.update(queries=q, n_queries=len(q), domains=sorted(set(d for d in dom if d))[:20], tokens_in=tin, tokens_out=tout, cost_tokens_usd=round(tin / 1e6 * pi + tout / 1e6 * po, 6), n_stories=len(S), searched=bool(q), finish=str(c.get("finishReason", "")))
    _add(ASKS, row); alert(); return text, S, row


FORM = ("Answer ONLY with lines in this exact form, the most important first, at most 8 lines, no other text:\n"
        "STORY | <time it was FIRST published, New York time, as YYYY-MM-DD HH:MM, or unknown> | <the publisher that carried it first, as far as your sources show> | <the headline in under 20 words> | <direction for the share: up, down or unclear> "
        "| <other listed companies it touches, as tickers separated by commas, or none> | <one to three key words or names in the story that are NOT the company's own name, separated by commas>\n"
        "If there is no such news, answer with the single word NONE.")


def q_sweep(name: str, hours: int) -> str:
    return (f"It is {datetime.now(NY):%A %Y-%m-%d %H:%M} in New York. Search the web. List the news of the last {hours} hours that could move the share price of {NAMES.get(name, name)}"
            + (f" (ticker {name})" if name not in ("OPENAI", "SKHY") else "") + ": its own announcements and filings, press reports about it, actions of governments, regulators, Congress or courts, news of its large customers, suppliers and rivals, and rating or target-price changes by large banks. " + FORM)


def q_trigger(tk: str, move: float, how: str, t) -> str:
    return (f"It is {datetime.now(NY):%A %Y-%m-%d %H:%M} in New York. The share of {NAMES.get(tk, tk)} (ticker {tk}) moved {move:+.1f}% {how}, at {t:%H:%M} New York time. Search the web. "
            f"Which news, published in the 12 hours before that minute, explains the move? Give only news you find in your sources, not general comment. " + FORM)


def q_word(word: str) -> str:
    return (f"It is {datetime.now(NY):%A %Y-%m-%d %H:%M} in New York. Search the web. List the news of the last 24 hours about '{word}' that matters for listed technology, chip or AI companies. " + FORM)


def parse(text: str) -> list:
    out = []
    for ln in str(text).splitlines():
        ln = ln.strip().lstrip("-*0123456789. ").strip()
        if not ln.upper().startswith("STORY"): continue
        f = [x.strip() for x in ln.split("|")]
        if len(f) < 4 or not f[3]: continue
        f += [""] * (7 - len(f)); out.append(dict(when=f[1], publisher=f[2], headline=f[3], direction=f[4].lower()[:8], touched=f[5], words=f[6]))
    return out


def _when(s: str):
    m = re.search(r"(\d{4}-\d{2}-\d{2})[ T](\d{1,2}):(\d{2})", str(s))
    if not m: return None
    try: return datetime.fromisoformat(f"{m.group(1)} {int(m.group(2)):02d}:{m.group(3)}").replace(tzinfo=NY).astimezone(timezone.utc)
    except Exception: return None


def file_stories(S: list, kind: str, name: str, row: dict, IT: list, old: list) -> list:
    """compare each story with what the engine holds and with the stories already filed; write them down"""
    out = []; now = _now()
    for s in S:
        T = terms(s["headline"] + " " + s["words"]); U = {x for x in T if " " not in x}; ref = _when(s["when"]) or now; hit = None
        for it in IT:
            if abs((it["t"] - ref).total_seconds()) > 60 * 3600: continue
            sh = [x for x in (U & it["_terms"])]
            if len(sh) >= 2 or (sh and it["ticker"] == name): hit = it; break
        rep = any(len(U & set(o.get("uni", []))) >= 3 and (now - (_t(o.get("at")) or now)).days <= 4 for o in old)
        r = dict(at=now.isoformat(timespec="seconds"), kind=kind, name=name, trigger=row.get("trigger", ""), when=s["when"], publisher=s["publisher"], headline=s["headline"], direction=s["direction"], touched=s["touched"], words=s["words"],
                 uni=sorted(U), had=bool(hit), had_by=(hit["pub"] + ": " + hit["title"][:80]) if hit else "", repeat=rep, searched=row.get("searched", False), domains=row.get("domains", []), model=row.get("model", ""))
        _add(STORIES, r); old.append(r); out.append(r)
    return out


# ---------------------------------------------------------------- the key-word pool and the first publishers

def common_words():
    """the dictionary of ordinary English: two public lists of the most frequent words, fetched once and kept on this computer (ignored folder). None when neither can be had."""
    C = set()
    for path, url, top in WORDLISTS:
        if not path.exists():
            try:
                raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read(3_000_000); path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)
            except Exception as e: print(f"  a list of common English words could not be fetched ({path.name}: {type(e).__name__})"); continue
        C |= {ln.split()[0].strip().lower() for ln in path.read_text(errors="replace").splitlines()[:top] if ln.strip()}
    if not C: print("  no list of common English words on this computer: until one can be fetched, every word is judged by the strict rule for ordinary words")
    return C or None


def ordinary(w: str, C) -> bool:
    """is this word, or each word of this pair, a common English word in one of its plain forms (bank, banks, banking, banked)"""
    if C is None: return True
    def one(x):
        x = x.strip(".'-"); forms = {x} | {x[:-k] for k, e in ((1, "s"), (2, "es"), (2, "'s"), (2, "ed"), (1, "d"), (3, "ing")) if x.endswith(e) and len(x) - k >= 2}
        return any(f in C for f in forms)
    return all(one(x) for x in w.split())


def g2(a: int, b: int, n1: int, n2: int) -> float:
    """how far the count in the window (a of n1 titles) stands from what the count before it (b of n2 titles) explains; 0 = no difference. The log-likelihood measure used to find the key words of a text."""
    if n1 <= 0 or n2 <= 0 or a + b == 0: return 0.0
    e1 = n1 * (a + b) / (n1 + n2); e2 = n2 * (a + b) / (n1 + n2); t = 0.0
    if a > 0: t += a * math.log(a / e1)
    if b > 0: t += b * math.log(b / e2)
    return 2.0 * t


def pool_update() -> dict:
    """WHICH WORDS MAY ENTER (version 3, 23 Dec 2026; the founder asked for a real criterion of an 'ordinary word').
    Never: a watched name; a word of the fixed list of joining words.
    A NAME OR CODE = a word that is in neither list of common English words (Nscale, GPT-Ada, S.6088), or a pair of two such words (a two-word name). It enters with 8 titles of 3 publishers in 10 days
        when it was never seen before the window, or, if it was seen before, when its share of the titles is 3 times its share before AND the difference is larger than chance explains (G2 of 6.63 or more).
        A pair of one name and one ordinary word is not counted: the name stands for it.
    AN ORDINARY WORD = a word of the lists (bank, rate, sales, pause, widen), or a pair of two of them (chip rental). It enters only in a clear burst: 30 days of titles before the window, 500 titles or more in them, its share 5 times
        its share before, G2 of 15.13 or more. Until the history is that long no ordinary word can enter.
    Shares and G2 are counted on publishers connected at least 10 days before the window, so that a new publisher's everyday words do not look new."""
    now = _now(); E = [(it["t"], it["pub"], it["title"]) for it in items(60)]
    for s in _jl(STORIES):
        t = _t(s.get("at"))
        if t and not s.get("repeat") and (now - t).days <= 60: E.append((t, str(s.get("publisher", "")).lower().strip() or "gemini", str(s.get("headline", "")) + " " + str(s.get("words", ""))))
    if not E: return dict(pool={}, left=[], note="nothing to count yet")
    C = common_words(); cut = now - timedelta(days=10); born = {}
    for t, pub, _x in E: born[pub] = min(born.get(pub, t), t)
    old = {pub for pub, t in born.items() if t <= cut - timedelta(days=10)}
    base_days = max(0.0, min(50.0, (cut - min([born[p] for p in old] or [cut])).total_seconds() / 86400.0)); n10, n10o, p10, base = Counter(), Counter(), {}, Counter(); n1 = n2 = 0
    for t, pub, title in E:
        T = terms(title)
        if pub in old:
            if t >= cut: n1 += 1
            else: n2 += 1
        for w in T:
            if t >= cut:
                n10[w] += 1; p10.setdefault(w, set()).add(pub)
                if pub in old: n10o[w] += 1
            elif pub in old: base[w] += 1
    def judge(w):
        """(may enter, what kind, the numbers)"""
        a, b = n10o[w], base[w]; G = g2(a, b, n1, n2); r = ((a / n1) / (b / n2)) if (b and n1 and n2) else float("inf"); desc = "never seen before" if not b else f"{r:.1f} times its earlier share, G2 {G:.1f}"
        if ordinary(w, C): return (base_days >= 30 and n2 >= 500 and a >= 8 and r >= 5 and G >= 15.13), "an ordinary word in a burst", desc
        return (b == 0 or (a >= 3 and r >= 3 and G >= 6.63)), "a name or code", desc
    def mixed(w): x = w.split(); return len(x) == 2 and ordinary(x[0], C) != ordinary(x[1], C)      # one name and one ordinary word
    cand = [w for w, n in n10.items() if n >= 8 and len(p10[w]) >= 3 and not mixed(w)]; texts = []
    if cand:      # filings and readings of watched companies in the last 10 days: the listener's readings and the documents it stored
        for it in items(10):
            if it["kind"] == "listener" and it["reading"].strip(): texts.append(it["reading"].lower())
        if FILED.exists():
            for p in FILED.glob("*.txt"):
                m = re.match(r"^[A-Z0-9\.]+_(\d{8})_", p.name)
                try:
                    if m and datetime.strptime(m.group(1), "%Y%m%d").replace(tzinfo=timezone.utc) >= cut - timedelta(days=1): texts.append(p.read_text(errors="replace")[:400000].lower())
                except Exception: pass
    st = json.loads(POOLF.read_text()) if POOLF.exists() else {"pool": {}, "left": []}; pool = st.get("pool", {}); left = st.get("left", []); enter = {}
    if st.get("version") != POOL_VERSION:      # the entry rule changed: words admitted under an earlier rule are taken out and judged again
        for w in list(pool): left.append(dict(word=w, entered=pool[w].get("entered", ""), left=now.isoformat(timespec="minutes"), last_count=n10[w], note="rule changed")); print(f"  key-word pool: '{w}' taken out (admitted under the earlier rule; judged again now)")
        pool = {}
    for w in cand:
        ok, kind, desc = judge(w)
        if not ok: continue
        pat = re.compile(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])"); f10 = sum(bool(pat.search(x)) for x in texts)
        enter[w] = dict(n10=n10[w], publishers=len(p10[w]), filings=f10, rule="A (titles and filings)" if f10 >= 2 else "B (titles alone)", kind=kind, new=desc)
    for w in [w for w in enter if " " not in w]:      # a pair stands for its two words when it carries nearly all of their titles
        if any(" " in b and w in b.split() and enter[b]["n10"] >= 0.8 * enter[w]["n10"] for b in enter): enter.pop(w)
    for w, d in enter.items():
        if w in pool: pool[w].update(d)
        else: pool[w] = dict(d, entered=now.isoformat(timespec="minutes")); print(f"  key-word pool: '{w}' ENTERS as {d['kind']} ({d['n10']} titles of {d['publishers']} publishers in 10 days; {d['new']}; rule {d['rule']})")
    for w in list(pool):
        if w in enter: continue
        if n10[w] < 3: left.append(dict(word=w, entered=pool[w].get("entered", ""), left=now.isoformat(timespec="minutes"), last_count=n10[w])); pool.pop(w); print(f"  key-word pool: '{w}' LEAVES ({n10[w]} titles in 10 days, under 3)")
        else: pool[w]["n10"] = n10[w]; pool[w]["publishers"] = len(p10.get(w, ()))
    near = sorted(((n, len(p10[w]), w) for w, n in n10.items() if n >= 4 and w not in pool and len(p10[w]) >= 2 and not mixed(w) and not ordinary(w, C) and judge(w)[0]), reverse=True)[:12]
    wait = sorted(((n, w) for w, n in n10.items() if n >= 8 and len(p10[w]) >= 3 and w not in pool and " " not in w and ordinary(w, C)), reverse=True)[:8]
    st = dict(version=POOL_VERSION, pool=pool, left=left[-60:], near=[dict(word=w, n10=n, publishers=p) for n, p, w in near], ordinary_frequent=[w for _n, w in wait], counted=len(E), base_days=round(base_days, 1), titles_window=n1, titles_before=n2, wordlist=bool(C), at=now.isoformat(timespec="minutes"))
    G.mkdir(parents=True, exist_ok=True); POOLF.write_text(json.dumps(st, indent=1, ensure_ascii=False)); return st


def first_publishers(days: int = 30) -> list:
    now = _now(); c = Counter(); ex = {}
    for s in _jl(STORIES):
        t = _t(s.get("at")); p = re.sub(r"^the\s+|\.com$|\.co\.uk$", "", str(s.get("publisher", "")).lower().strip())
        if not t or (now - t).days > days or s.get("had") or s.get("repeat") or not p or p in ("unknown", "none", "n/a"): continue
        c[p] += 1; ex.setdefault(p, s.get("headline", ""))
    return [(p, n, ex[p]) for p, n in c.most_common(40)]


def write_doc():
    u = usage(); S = _jl(STORIES); now = _now(); st = json.loads(POOLF.read_text()) if POOLF.exists() else {"pool": {}, "left": [], "near": []}; T = _jl(TRIG)
    L = ["# The Gemini watcher: news the engine did not have, who carried it first, and the key-word pool", "",
         f"Made {datetime.now(TPE):%Y-%m-%d %H:%M} Taipei by `python -m src.gemini_watch` (TRACK 3.159). **Everything here is Gemini's statement from Google's index: the stories, their times and 'who was first' are unverified.** Nothing here is a rule or a signal; nothing is on the page.", "",
         f"**This month:** {u['mon_n']} questions, {u['mon_q']} searches of the {FREE_Q:,} Google gives free, which is the limit; tokens US${u['mon_tokens_usd']:.2f}. Today: {u['day_n']} questions, {u['day_q']} searches (sweeps {u['by']['sweep']}, pool words {u['by']['pool']}, triggers {u['by']['trigger']}).", "", plan_text(plan()), "", (lambda r: f"Questions NOT sent because of the limit: {r['day']} today, {r['mon']} this month (sweeps {r['by']['sweep']}, pool words {r['by']['pool']}, triggers {r['by']['trigger']}). This is the measure of whether {FREE_Q:,} a month is enough.")(refused()), "",
         "## Stories of the last 7 days that the engine did NOT have", "", "| asked (New York) | about | first published (as Gemini states) | first publisher (as Gemini states) | headline | share | touches | key words |", "|---|---|---|---|---|---|---|---|"]
    rec = [s for s in S if (now - (_t(s.get("at")) or now)).days <= 7 and not s.get("repeat")]; miss = [s for s in rec if not s.get("had")]
    for s in sorted(miss, key=lambda x: x.get("at", ""), reverse=True)[:80]:
        a = _t(s.get("at")); L.append(f"| {a.astimezone(NY):%m-%d %H:%M} | {s.get('name', '')}{' (' + s['trigger'] + ')' if s.get('trigger') else ''} | {s.get('when', '')} | {s.get('publisher', '')} | {str(s.get('headline', '')).replace('|', '/')} | {s.get('direction', '')} | {s.get('touched', '')} | {s.get('words', '')} |")
    if not miss: L.append("| (none yet) | | | | | | | |")
    L += ["", f"Stories of the last 7 days in all: {len(rec)}; the engine had {len(rec) - len(miss)} of them; it did not have {len(miss)}.", "", "## Price triggers of the last 7 days", "", "| bar (New York) | stock | trigger | move % | question sent | stories | or: the item on file |", "|---|---|---|---|---|---|---|"]
    for r in [r for r in T if (now - (_t(r.get("at")) or now)).days <= 7][-60:][::-1]: L.append(f"| {r.get('bar', '')} | {r.get('ticker', '')} | {r.get('code', '')} | {r.get('move', 0):+.1f} | {'yes' if r.get('asked') else 'no'} | {r.get('n_stories', '')} | {str(r.get('item', ''))[:70]} |")
    if not T: L.append("| (none yet) | | | | | | |")
    L += ["", "## GM-2: who carried the missed stories first (last 30 days)", "", "First on 3 stories = a candidate source: to be connected privately and raced by delay before anything is read for money.", "", "| publisher (as Gemini states) | missed stories it was first on | candidate | example |", "|---|---|---|---|"]
    P = first_publishers(); L += [f"| {p} | {n} | {'YES' if n >= 3 else ''} | {str(e)[:80].replace('|', '/')} |" for p, n, e in P] or ["| (none yet) | | | |"]
    L += ["", "## The key-word pool", "", f"Counted: {st.get('counted', 0)} titles of the last 60 days (listener, wire, press file on this computer, Gemini's stories); history before the 10-day window: {st.get('base_days', 0)} days. A name or code (a word in neither of two public lists of common English words) enters with 8 titles of 3 publishers in 10 days when it is new; an ordinary word only in a clear burst and with 30 days of titles before the window (now: {st.get('base_days', 0)} days, {st.get('titles_before', 0)} titles). Leaves: under 3 titles." + ("" if st.get("wordlist", True) else " THE LIST OF COMMON WORDS IS MISSING: every word is judged as ordinary."), "",
          "| word in the pool | what kind | entered | titles in 10 days | publishers | filings or readings | rule that admits it | how new |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {w} | {d.get('kind', '')} | {d.get('entered', '')[:16]} | {d.get('n10', '')} | {d.get('publishers', '')} | {d.get('filings', '')} | {d.get('rule', '')} | {d.get('new', '')} |" for w, d in sorted(st.get("pool", {}).items(), key=lambda x: -x[1].get("n10", 0))] or ["| (empty) | | | | | | | |"]
    if st.get("ordinary_frequent"): L += ["", "Frequent but ordinary, so not admitted: " + ", ".join(st["ordinary_frequent"]) + "."]
    if st.get("near"): L += ["", "Names or codes close to entering (4 titles or more, 2 publishers or more): " + "; ".join(f"{x['word']} ({x['n10']} titles, {x['publishers']} publishers)" for x in st["near"]) + "."]
    if st.get("left"): L += ["", "Left the pool: " + "; ".join(f"{x['word']} (in {x['entered'][:10]}, out {x['left'][:10]})" for x in st["left"][-20:]) + "."]
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n")


# ---------------------------------------------------------------- commands

def cmd_test(model: str):
    r = ask(q_sweep("NVDA", 24), "test", "NVDA", model=model)
    if not r: return
    text, S, row = r; print("---- the raw answer ----"); print(text.strip()[:3000]); print("---- read from it ----")
    for s in S: print(f"  {s['when']} | {s['publisher']} | {s['headline']} | {s['direction']} | touches {s['touched']} | words {s['words']}")
    print(f"{len(S)} stories read. Search queries run: {row['n_queries']} ({'; '.join(row['queries'])[:200]}). Sources' sites: {', '.join(row['domains'][:10])}. Tokens {row['tokens_in']} in, {row['tokens_out']} out = US${row['cost_tokens_usd']:.4f} with {row['model']}.")
    if not row["searched"]: print("  NOTE: the model answered WITHOUT a search: these stories come from its memory and are not counted as found. Say so if this repeats.")
    if not S: print("  NOTE: no line in the agreed form was found in the answer. Paste the raw answer above so the reader can be fitted to it.")


def cmd_sweep(hours: int, names: list, model: str = MODEL, quiet: bool = False, with_words: bool = True):
    IT = items(10); old = _jl(STORIES); n = m = 0; t0 = time.time(); st = json.loads(POOLF.read_text()) if POOLF.exists() else {"pool": {}}
    words = [w for w, _d in sorted(st.get("pool", {}).items(), key=lambda x: -x[1].get("n10", 0))[:8]] if with_words else []
    print(f"Sweep: {len(names)} names and {len(words)} words of the pool; one question each. The cost is printed at the end. Safe to stop with Ctrl+C.")
    for nm in names:
        r = ask(q_sweep(nm, hours), "sweep", nm, model=model)
        if not r: continue
        F = file_stories(r[1], "sweep", nm, r[2], IT, old); new = [f for f in F if not f["had"] and not f["repeat"]]; n += len(F); m += len(new)
        if not quiet or new: print(f"  {nm}: {len(F)} stories, {len(new)} the engine did not have" + ("" if r[2]["searched"] else " (answered WITHOUT a search)") + "".join(f"\n      NOT HELD | {f['when']} | {f['publisher']} | {f['headline']}" for f in new))
    for w in words:
        r = ask(q_word(w), "pool", w, model=model)
        if r: F = file_stories(r[1], "pool", w, r[2], IT, old); n += len(F); m += len([f for f in F if not f["had"] and not f["repeat"]]); print(f"  word '{w}': {len(F)} stories")
    pool_update(); write_doc(); u = usage()
    print(f"DONE in {time.time() - t0:.0f} seconds: {n} stories, {m} the engine did not have. Today {u['day_q']} searches; this month {u['mon_q']} of the {FREE_Q:,} free; {u['qbar']:.1f} searches a question; tokens US${u['mon_tokens_usd']:.2f}. -> {DOC}")


CHECKS = {"dec22": [("Congress passed S. 6088 (Senate 20 Dec, House 21 Dec, 331 to 0)", ["6088", "export control", "chip bill", "chip export", "331-0", "331 to 0"]),
                    ("the passed text allows some sales to Chinese companies outside China", ["outside china"]),
                    ("NVIDIA fell about 4.6% on 22 Dec", ["4.6%", "nvidia falls", "nvidia slides", "nvidia stock sinks", "nvidia shares fell", "leads chip stocks lower"]),
                    ("S&P Global cut NVIDIA's credit rating to AA-", ["s&p global", "credit rating", "aa-"]),
                    ("OpenAI's model that cuts hardware cost (GPT-Ada, Skydive)", ["gpt-ada", "skydive", "hardware cost", "chip-design", "chip design"]),
                    ("hopes of wider chip exports to China before the bill (17 Dec)", ["wider export", "lutnick", "bessent"])]}


def cmd_held(name: str, words: str, days: int):
    """does the engine hold these facts, in which of its stores, and when did it get them"""
    checks = [(words, [w.strip().lower() for w in words.split(",") if w.strip()])] if words else CHECKS.get(name)
    if not checks: raise SystemExit(f"no list named '{name}'; lists: {', '.join(CHECKS)}; or give your own words: --words \"word one, word two\"")
    IT = items(days); now = _now(); S = [s for s in _jl(STORIES) if (now - (_t(s.get("at")) or now)).days <= days]; n = 0
    print(f"Searching the listener's log, the market-wide wire, the press file and Gemini's stories of the last {days} days ({len(IT):,} items, {len(S)} stories). A fact is held when one of its key words stands in a title, a reading or a story.")
    for label, alts in checks:
        H = [(it["t"], {"listener": "listener", "wire": "wire", "press": "press file"}[it["kind"]], it["pub"], it["title"]) for it in IT if any(a in (it["title"] + " " + it["reading"]).lower() for a in alts)]
        H += [(_t(s.get("at")) or now, "Gemini story", str(s.get("publisher", "")), str(s.get("headline", "")) + " [first published, as stated: " + str(s.get("when", "")) + "]") for s in S if any(a in (str(s.get("headline", "")) + " " + str(s.get("words", ""))).lower() for a in alts)]
        n += bool(H); print(f"  {'HELD    ' if H else 'NOT HELD'} | {label}" + (f" | {len(H)} items" if H else f" | looked for: {', '.join(alts)}"))
        for t, store, pub, title in sorted(H, key=lambda x: x[0])[:4]: print(f"             {t.astimezone(NY):%m-%d %H:%M} New York | {store} | {pub[:24]} | {title[:110]}")
    print(f"{n} of {len(checks)} facts held. The times of the listener, wire and press file are the items' own times; a Gemini story shows when the watcher asked.")


def fire(px: dict, mem: dict, now, look: int = 3) -> list:
    """which stocks trigger a question now. px: ticker -> 1-minute closes in New York time. mem: what was asked already today. One trigger per stock per pass."""
    import pandas as pd
    out = []
    for tk, s in px.items():
        if s is None or len(s) < 3: continue
        t = s.index[-1]; p = float(s.iloc[-1])
        if (now - t).total_seconds() > 20 * 60: continue                       # no fresh bar: the market is closed or Yahoo is late
        day = str(t.date()); me = mem.setdefault(tk, {})
        if me.get("day") != day: me.clear(); me["day"] = day
        if me.get("lastq") is not None and (t - me["lastq"]).total_seconds() < QUIET * 60: continue
        x = s[s.index >= t - pd.Timedelta(minutes=look + 45)].resample("1min").last().ffill(limit=5); m = t.hour * 60 + t.minute; ins = 570 <= m < 960; first5 = 570 <= m < 575
        y = s[s.index.date < t.date()]; y = y[(y.index.hour * 60 + y.index.minute) <= 960]; pc = float(y.iloc[-1]) if len(y) else None; hit = None
        r5 = ((x / x.shift(5) - 1) * 100).dropna().iloc[-look:]; r30 = ((x / x.shift(30) - 1) * 100).dropna().iloc[-look:]
        if len(r5) and r5.abs().max() >= 2.0: hit = ("T1", float(r5[r5.abs().idxmax()]), "within 5 minutes")
        elif len(r30) and r30.abs().max() >= 3.0: hit = ("T4", float(r30[r30.abs().idxmax()]), "within 30 minutes")
        elif pc:
            g = (p / pc - 1) * 100; sg = "+" if g > 0 else "-"
            if (not ins or first5) and abs(g) >= 3.0 and not me.get("T2" + sg): hit = ("T2", g, "against the last close, outside the regular session"); me["T2" + sg] = True
            elif ins and abs(g) >= 5.0 and not me.get("T3" + sg): hit = ("T3", g, "against the last close, during the session"); me["T3" + sg] = True
        if hit: me["lastq"] = t; out.append((tk, hit[0], hit[1], hit[2], t))
    return out


def _prices(tickers: list) -> dict:
    import yfinance as yf, logging, pandas as pd
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    df = yf.download(" ".join(tickers), period="2d", interval="1m", prepost=True, group_by="ticker", progress=False, auto_adjust=False, threads=False); out = {}
    for tk in tickers:
        try:
            c = df[tk]["Close"].dropna() if isinstance(df.columns, pd.MultiIndex) else df["Close"].dropna(); ix = pd.DatetimeIndex(c.index); ix = ix.tz_localize(NY) if ix.tz is None else ix.tz_convert(NY)
            out[tk] = pd.Series(c.to_numpy(float), index=ix)
        except Exception: pass
    return out


def cmd_run(every: int, model: str):
    if not os.environ.get("GEMINI_API_KEY", "").strip(): raise SystemExit("GEMINI_API_KEY is not set. Type it yourself in this window:  export GEMINI_API_KEY=...   (a key of a Google project with billing turned on)")
    G.mkdir(parents=True, exist_ok=True); mem = {}; n = 0; wait = every; st = json.loads(STATE.read_text()) if STATE.exists() else {}
    print(f"Gemini watcher: prices of {len(POOL)} pool stocks every {every} seconds (Yahoo, free); sweeps of {len(WATCHED)} names as often as the day's search count allows; the limit is Google's {FREE_Q:,} free searches a month. Stop with Ctrl+C.")
    try:
        while True:
            t0 = time.time(); now = datetime.now(NY)
            if st.get("plan", {}).get("day") != f"{now:%Y-%m-%d}":      # the day's count and times are fixed once, at the first pass of the New York day
                st["plan"] = plan(now); st["done"] = []; STATE.write_text(json.dumps(st)); print("  " + plan_text(st["plan"]))
            P = st["plan"]; due = []
            for tier, names in (("1", TIER1), ("2", TIER2)):
                for hm in P["times" + tier]:
                    k = f"{P['day']} tier {tier} {hm}"; tt = datetime.fromisoformat(f"{P['day']} {hm}").replace(tzinfo=NY)
                    if tt <= now and (now - tt).total_seconds() < 2 * 3600 and k not in st["done"]: due.append((k, names, P["look" + tier], tier == "2"))
            recent = [a for a in _jl(ASKS)[-60:] if a.get("kind") == "sweep" and (_now() - (_t(a.get("at")) or _now())).total_seconds() < 3 * 3600]
            if n == 0 and not due and not recent: due.append((f"{P['day']} start {now:%H:%M}", WATCHED, 30, True))      # a first sweep at a start when none ran in the last three hours
            for k, names, look, ww in due:
                print(f"{now:%H:%M} New York: sweep {k}"); cmd_sweep(look, names, model, quiet=True, with_words=ww); st["done"] = (st.get("done", []) + [k])[-200:]; STATE.write_text(json.dumps(st))
            try: BEATF.write_text(json.dumps({"last": _now().isoformat()}))
            except Exception: pass
            if n % 15 == 0:      # role 11, the supervisor: every half hour the watcher looks whether the listener is alive
                try:
                    from src import supervisor as SV
                    for line in SV.alarm(): print("  ALARM: " + line); _notify(line)
                except Exception: pass
            try: px = _prices(POOL); wait = every
            except Exception as e: px = {}; wait = min(600, wait * 2); print(f"  {now:%H:%M} prices: {type(e).__name__}: {str(e)[:100]}; next try in {wait} seconds")
            if px:
                import pandas as pd
                nowp = pd.Timestamp.now(tz=NY); ages = sorted((nowp - s.index[-1]).total_seconds() for s in px.values() if len(s)); age = ages[len(ages) // 2] if ages else float("nan")
                if n % 5 == 0:
                    with DELAY.open("a") as f: f.write(f"{_now().isoformat(timespec='seconds')},{now:%Y-%m-%d %H:%M},{age:.0f},{len(px)}\n")
                for tk, code, mv, how, t in fire(px, mem, nowp, look=max(2, every // 60 + 1)):
                    IT = items(3); tu = t.tz_convert("UTC").to_pydatetime(); nm = NAMES.get(tk, tk).split(" (")[0].lower()
                    on = [it for it in IT if 0 <= (tu - it["t"]).total_seconds() <= 3600 and (it["ticker"] == tk or nm in it["title"].lower())]
                    row = dict(at=_now().isoformat(timespec="seconds"), bar=f"{t:%m-%d %H:%M}", ticker=tk, code=code, move=round(mv, 2), asked=False, item=(on[-1]["pub"] + ": " + on[-1]["title"][:80]) if on else "", n_stories="")
                    if on: print(f"{t:%H:%M} {tk} {mv:+.1f}% {how} ({code}): an item is on file, no question -> {row['item']}")
                    else:
                        print(f"{t:%H:%M} {tk} {mv:+.1f}% {how} ({code}): nothing on file -> asking Gemini"); r = ask(q_trigger(tk, mv, how, t), "trigger", tk, trigger=code, model=model)
                        if r:
                            F = file_stories(r[1], "trigger", tk, r[2], items(10), _jl(STORIES)); row.update(asked=True, n_stories=len(F))
                            for f in F: print(f"      {f['when']} | {f['publisher']} | {f['headline']} | {f['direction']}" + (" | the engine had it" if f["had"] else ""))
                            if not F: print("      Gemini named no story")
                    _add(TRIG, row); write_doc()
                if n % 15 == 0: u = usage(); print(f"  {now:%H:%M} New York: {len(px)} stocks priced, newest bar {age / 60:.0f} minutes old; today {u['day_q']} of {P['today']} searches; month {u['mon_q']} of {FREE_Q:,}")
            n += 1; time.sleep(max(5.0, wait - (time.time() - t0)))
    except KeyboardInterrupt: print("\nstopped by you")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["test", "plan", "sweep", "run", "pool", "held"]); ap.add_argument("--set", default="dec22"); ap.add_argument("--words", default=""); ap.add_argument("--days", type=int, default=10); ap.add_argument("--hours", type=int, default=30); ap.add_argument("--names", default=""); ap.add_argument("--every", type=int, default=120); ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    if a.cmd == "test": cmd_test(a.model)
    elif a.cmd == "plan": print(plan_text(plan()))
    elif a.cmd == "held": cmd_held(a.set, a.words, a.days)
    elif a.cmd == "sweep": cmd_sweep(a.hours, [x.strip().upper() for x in a.names.split(",") if x.strip()] or WATCHED, a.model)
    elif a.cmd == "run": cmd_run(a.every, a.model)
    else:
        st = pool_update(); write_doc(); print(f"Key-word pool recounted on {st.get('counted', 0)} titles: {len(st.get('pool', {}))} words in the pool; names or codes close to entering: {', '.join(x['word'] for x in st.get('near', [])[:8]) or 'none'}; frequent but ordinary, not admitted: {', '.join(st.get('ordinary_frequent', [])[:8]) or 'none'}. -> {DOC}")
