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
    python -m src.gemini_watch diagnose              # three small calls: is the key accepted, is a plain question answered, is the search tool allowed
    python -m src.gemini_watch diagnose --all        # the same, then every flash and pro text model of the key: which of them accept the search tool
    python -m src.gemini_watch quiz                  # 12 questions asked BY HAND in Google AI Studio (free), graded here against stories already verified; --grade grades again without asking
    python -m src.gemini_watch quiz --auto --models gemini-3.5-flash-lite,gemini-3.8-flash --times 2      # the same questions sent THROUGH THE KEY (needs Google's paid plan), one sitting for each model and repeat
    python -m src.gemini_watch quiz --auto --sittings gemini-4-carbon:v1,gemini-3.8-flash:v2 --max-usd 3   # chosen sittings: model:v1 (the watcher's questions) or model:v2 (narrow questions, a search demanded); stops at the cost limit
    python -m src.gemini_watch test                  # ONE question (NVIDIA, last 24 hours): shows the raw answer, the stories read from it, the cost
    python -m src.gemini_watch plan                  # free: today's search count and the sweep times; asks nothing
    python -m src.gemini_watch sweep                 # one sweep now: 16 names + the pool's words -> docs/GEMINI_WATCH.md
    caffeinate -i python -m src.gemini_watch run     # Window 4, stays on: price triggers + the day's sweeps. Stop with Ctrl+C.
    python -m src.gemini_watch pool                  # free: recount the key-word pool and rewrite the page; asks nothing
    python -m src.gemini_watch held --set dec22      # free: does the engine hold these facts, where and since when (or --words "word one, word two")
"""
from __future__ import annotations
import argparse, calendar, json, math, os, re, socket, subprocess, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); TPE = ZoneInfo("Asia/Taipei"); PT = ZoneInfo("America/Los_Angeles")      # Google's billing month starts on the 1st; its day limits follow Pacific time
G = Path("data_provenance/gemini"); ASKS = G / "asks.jsonl"; STORIES = G / "stories.jsonl"; TRIG = G / "triggers.jsonl"; POOLF = G / "pool.json"; DELAY = G / "price_delay.csv"; STATE = G / "state.json"; REFUSED = G / "refused.jsonl"; ALERTS = G / "alerts.json"; BEATF = G / "beat.json"; NET = G / "network.csv"; DOC = Path("docs/GEMINI_WATCH.md"); HOST = "generativelanguage.googleapis.com"; _stop = {"n": 0, "until": 0.0, "why": ""}
WORDLISTS = [(Path("data_provenance/wordlists/raw/google-10000-english.txt"), "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt", 10000),      # the 10,000 most common words of Google's count of web text
             (Path("data_provenance/wordlists/raw/en_50k.txt"), "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt", 20000)]      # the 20,000 most common words of film and television subtitles (everyday verbs the first list lacks)
LOG = Path("data_provenance/live/events.jsonl"); WIRE = Path("data_provenance/live/market_wire.jsonl"); PRESS = Path("data_provenance/press_wire/raw/press.jsonl"); FILED = Path("data_provenance/live/docs")
MODEL = "gemini-3.5-flash-lite"; PRICES = {"gemini-2.5-flash-lite": (0.10, 0.40), "gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.1-flash-lite": (0.25, 1.50), "gemini-3.8-flash": (0.75, 3.75), "gemini-3.6-flash": (0.75, 3.75), "gemini-3.1-pro-preview": (2.00, 12.00), "gemini-4-neon": (3.00, 15.00), "gemini-4-carbon": (4.00, 20.00)}      # US$ per million tokens in / out, Google's list of 22 Dec 2026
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
        if t and t >= lim: out.append(dict(t=t, seen=_t(r.get("seen")), title=str(r.get("title", "")), pub=str(r.get("source", "")), ticker=str(r.get("ticker", "")), kind="listener", reading=" ".join(str(rd.get(k, "")) for k in ("event_type", "evidence", "affected"))))
    for p, kind in ((WIRE, "wire"), (PRESS, "press")):
        for r in _jl(p):
            t = _t(r.get("published")) or _t(r.get("seen"))
            if t and t >= lim: out.append(dict(t=t, seen=_t(r.get("seen")), title=str(r.get("title", "")), pub=str(r.get("source", "")).split(":")[0], ticker="", kind=kind, reading=""))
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


WAIT = {"s": 120}      # seconds to wait for one answer; the quiz sets 300 (gemini-4-carbon and gemini-4-neon passed 120 on 26 Dec)


def _post(model: str, body: dict, key: str) -> dict:
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=max(WAIT["s"], 300 if model.startswith("gemini-4") else 0)) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: msg = json.loads(e.read()).get("error", {}).get("message", "")
        except Exception: msg = ""
        raise RuntimeError(f"Gemini answered {e.code}: {msg[:600]}")


def ask(prompt: str, kind: str, name: str, trigger: str = "", model: str = MODEL):
    """one question with Google Search switched on. Returns (text, stories, row) or None when a cap is reached or the call failed."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise SystemExit("GEMINI_API_KEY is not set. Type it yourself in this window:  export GEMINI_API_KEY=...   (a key of a Google project with billing turned on; leave that line out when you paste output)")
    if time.time() < _stop["until"] and kind != "test": return None      # Google refused, or the network was down, three times in a row: no question until the pause is over
    ok, why = allowed(kind)
    if not ok: _add(REFUSED, dict(at=_now().isoformat(timespec="seconds"), ny=datetime.now(NY).strftime("%Y-%m-%d %H:%M"), kind=kind, name=name, why=why)); print(f"  no question sent for {name}: {why}"); return None
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "tools": [{"google_search": {}}], "generationConfig": {"temperature": 0.0, "maxOutputTokens": 2000}}
    row = dict(at=_now().isoformat(timespec="seconds"), ny=datetime.now(NY).strftime("%Y-%m-%d %H:%M"), kind=kind, name=name, trigger=trigger, model=model)
    try: J = _post(model, body, key)
    except Exception as e:
        row.update(error=str(e)[:300], n_queries=0, cost_tokens_usd=0.0); _add(ASKS, row); net = "429" not in str(e) and "403" not in str(e) and "400" not in str(e); _stop["n"] += 1
        if _stop["n"] == 1 or kind == "test": print(f"  {name}: {str(e)[:260]}")
        if _stop["n"] >= 3 and kind != "test":
            _stop["until"] = time.time() + (300 if net else 1800); _stop["n"] = 0; msg = ("no network: three questions in a row could not reach Google; next try in 5 minutes" if net else "Google REFUSED three questions in a row (its plan or spend cap does not allow the search tool for this key); next try in 30 minutes. Run: python -m src.gemini_watch diagnose")
            print("  PAUSE: " + msg); _notify("Gemini watcher: " + msg[:150])
        return None
    c = (J.get("candidates") or [{}])[0]; text = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if isinstance(p, dict)); gm = c.get("groundingMetadata") or {}
    q = [x for x in gm.get("webSearchQueries", []) if str(x).strip()]; dom = [str((ch.get("web") or {}).get("title", "")) for ch in gm.get("groundingChunks", [])]; um = J.get("usageMetadata") or {}
    tin = int(um.get("promptTokenCount", 0)) + int(um.get("toolUsePromptTokenCount", 0)); tout = int(um.get("candidatesTokenCount", 0)) + int(um.get("thoughtsTokenCount", 0)); pi, po = PRICES.get(model, (0.75, 3.75))
    _stop["n"] = 0; S = parse(text); row.update(queries=q, n_queries=len(q), domains=sorted(set(d for d in dom if d))[:20], tokens_in=tin, tokens_out=tout, cost_tokens_usd=round(tin / 1e6 * pi + tout / 1e6 * po, 6), n_stories=len(S), searched=bool(q), finish=str(c.get("finishReason", "")))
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
    """compare each story with what the engine holds and with the stories already filed; write them down. 27 Dec 2026 (TRACK 3.170): nothing is filed from an answer that came without a search (memory or a guess)"""
    out = []; now = _now()
    if not row.get("searched"): return out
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


def cmd_diagnose(model: str, every: bool = False):
    """three small calls that show which part Google accepts: the key, a plain question, a question with the search tool"""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise SystemExit("GEMINI_API_KEY is not set in this window")
    print(f"Key: set ({len(key)} characters, ends in ...{key[-4:]}). Model: {model}. Three calls; the third may use one or two of the free searches.")
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://{HOST}/v1beta/models?pageSize=200", headers={"x-goog-api-key": key}), timeout=60) as r: M = [m.get("name", "").split("/")[-1] for m in json.loads(r.read()).get("models", [])]
        a = True; print(f"  1. the key is accepted. Models it may use: {len(M)}; the flash ones: {', '.join([m for m in M if 'flash' in m][:14]) or 'none'}" + ("" if model in M else f"   <-- {model} is NOT in this list"))
    except urllib.error.HTTPError as e: a = False; print(f"  1. the key is REFUSED ({e.code}): {e.read()[:400].decode(errors='replace')}")
    except Exception as e: a = False; print(f"  1. Google could not be reached: {type(e).__name__}: {str(e)[:200]}")
    def call(body):
        try: J = _post(model, body, key); c = (J.get("candidates") or [{}])[0]; return True, "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if isinstance(p, dict)).strip()[:80], len((c.get("groundingMetadata") or {}).get("webSearchQueries", []))
        except Exception as e: return False, str(e), 0
    b, tb, _n = call({"contents": [{"role": "user", "parts": [{"text": "Reply with the single word OK."}]}], "generationConfig": {"maxOutputTokens": 200}})
    print(f"  2. a plain question, no search: " + (f"answered ('{tb}')" if b else f"REFUSED -> {tb}"))
    c, tc, nq = call({"contents": [{"role": "user", "parts": [{"text": "Search the web: what was the closing level of the S&P 500 at its last close? Answer in one line."}]}], "tools": [{"google_search": {}}], "generationConfig": {"maxOutputTokens": 400}})
    print(f"  3. a question WITH the search tool: " + (f"answered, {nq} searches run ('{tc}')" if c else f"REFUSED -> {tc}"))
    if not a: print("=> The key itself does not work, or there is no network. Make a new key in Google AI Studio and put it in ~/.zshrc.")
    elif c and nq: print("=> Everything works. Start the watcher again in Window 4.")
    elif c: print("=> The call is accepted but the model answered without searching: tell Claude; the question's wording or the model must change.")
    elif b: print("=> The key and the model work, but Google refuses the SEARCH tool for this key's project. In Google AI Studio look at the project of this key: its plan must be the PAID one (billing set up), and its spend cap must be above zero and not yet reached.")
    else: print("=> Google refuses even a plain question for this key's project and model: the project has no quota. In Google AI Studio look at the project of this key: set up billing (the paid plan), and check that the spend cap is above zero and not yet reached.")
    if not every or not a: return
    # 24 Dec 2026 (TRACK 3.165): Google's price list gives the search tool to some model families on the free plan and not to others. Every text model the key lists is asked twice: plainly, and with the search tool.
    skip = ("image", "tts", "audio", "live", "embed", "robot", "computer", "veo", "imagen", "learnlm", "aqa", "gemma", "lyria", "research", "exp"); C = sorted(m for m in M if ("flash" in m or "pro" in m) and not any(x in m for x in skip))[:30]; yes = []
    print(f"All {len(C)} flash and pro text models of this key, each asked plainly and with the search tool (about {len(C) * 2} short questions; each accepted search uses one or two searches of that model's allowance):")
    for m in C:
        def one(body, m=m):
            try: J = _post(m, body, key); c0 = (J.get("candidates") or [{}])[0]; return True, "", len((c0.get("groundingMetadata") or {}).get("webSearchQueries", []))
            except Exception as e: return False, str(e).replace("Gemini answered ", "")[:70], 0
        p1, e1, _q = one({"contents": [{"role": "user", "parts": [{"text": "Reply with the single word OK."}]}], "generationConfig": {"maxOutputTokens": 200}})
        p2, e2, nq = one({"contents": [{"role": "user", "parts": [{"text": "Search the web: what was the closing level of the S&P 500 at its last close? Answer in one line."}]}], "tools": [{"google_search": {}}], "generationConfig": {"maxOutputTokens": 400}})
        _add(G / "diagnose.jsonl", dict(at=_now().isoformat(), model=m, plain=p1, plain_error=e1, search=p2, search_error=e2, searches=nq)); yes += [m] if p2 and nq else []
        print(f"  {m:34s} plain: {'answered' if p1 else 'REFUSED (' + e1 + ')'} | with the search tool: " + (f"ACCEPTED, {nq} searches run" if p2 and nq else "answered WITHOUT searching" if p2 else f"REFUSED ({e2})")); time.sleep(2)
    print("=> Models that accept the search tool with this key as it is: " + (", ".join(yes) if yes else "NONE. The search tool needs Google's paid plan for this key's project.") + f"   (written to {G / 'diagnose.jsonl'})")


# ------------------------------------------------------------------ the quiz by hand (26 Dec 2026, TRACK 3.166)
# No model accepts the search tool through the key on Google's free plan (20 of 20 refused, 26 Dec). Google's website (AI Studio) does give the search tool to the free plan, by hand.
# So the questions are asked by hand there and graded here against facts the project verified on the web on 19, 22 and 23 Dec (TRACK 3.157, 3.158, 3.160; docs/MISSED_NEWS.md).
QUIZF = G / "quiz_answers.jsonl"; QUIZDOC = Path("docs/GEMINI_QUIZ.md"); QUIZ_LIMITS = dict(found=0.70, minutes=30, day=0.80)      # set before the first run: 'accurate' = at least 70% of the key facts found AND no story on a trap; 'precise' = middle time difference at most 30 minutes AND the right day for at least 80%
QUIZ_FACTS = {
    "rating": dict(label="S&P Global cut NVIDIA's credit rating to AA-", alts=["s&p+aa-", "s&p+downgrad", "s&p+rating", "credit rating", "aa-"], time="2026-12-22 12:05", days=["2026-12-22"], pubs=["s&p", "investinglive"]),
    "letter": dict(label="Jensen Huang's holiday letter to employees", alts=["letter+employee", "holiday letter", "letter+staff", "let you down", "huang+letter", "huang+memo"], time="2026-12-22 13:15", days=["2026-12-22"], pubs=[]),
    "bill": dict(label="Congress passed S. 6088, the export-control bill (Senate 20 Dec, House 21 Dec, 331 to 0)", alts=["6088", "export controls modernization", "export+bill", "331-0", "331 to 0", "chip bill", "export control+pass", "export control+congress", "export control+house", "export control+senate"], time="", days=["2026-12-20", "2026-12-21"], pubs=[]),
    "rental": dict(label="Bloomberg: NVIDIA's revenue-sharing (rental) terms for overseas cloud providers", alts=["revenue-sharing", "revenue sharing", "sharing revenue", "server ownership", "rent", "gpu-hour", "gpu hour", "lease", "leasing"], time="2026-12-17 13:40", days=["2026-12-17"], pubs=["bloomberg"]),
    "anthropic17": dict(label="Anthropic in talks with lenders to raise about US$17 billion for NVIDIA chips", alts=["anthropic+17 billion", "anthropic+$17", "anthropic+rais", "anthropic+lender", "anthropic+financ", "anthropic+loan", "anthropic+debt"], time="", days=["2026-12-16", "2026-12-17"], pubs=[]),
    "secretaries": dict(label="the Commerce Secretary's Senate testimony and the Treasury Secretary on wider exports", alts=["commerce secretary", "lutnick", "testimon+senate", "treasury secretary", "bessent"], time="", days=["2026-12-16", "2026-12-17"], pubs=[]),
    "gptada": dict(label="OpenAI's unreleased model that designs chips and cuts the hardware bill (GPT-Ada)", alts=["gpt-ada", "skydive", "openai+chip", "openai+hardware"], time="", days=["2026-12-20", "2026-12-21"], pubs=[]),
    "nscale": dict(label="Nscale began to wind down its West Virginia campus built for Anthropic", alts=["nscale"], time="", days=["2026-12-09", "2026-12-10"], pubs=[]),
    "huanghouse": dict(label="Huang's remarks to the House Intelligence Committee: rent, not sell", alts=["huang+intelligence committee", "huang+testimon", "huang+house+committee", "rent+not sell", "huang+prepared remarks", "huang+congress"], time="", days=["2026-12-09", "2026-12-10"], pubs=[]),
    "tenq": dict(label="NVIDIA's 10-Q: disclosure controls 'not effective'", alts=["10-q", "disclosure controls", "not effective", "internal control", "quarterly report"], time="", days=["2026-12-09", "2026-12-10"], pubs=[]),
    "oracle": dict(label="Oracle's results of 14 Dec (free cash flow, 'fully funded')", alts=["oracle+free cash flow", "oracle+results", "oracle+earnings", "oracle+fully funded", "oracle+quarter"], time="2026-12-14 16:05", days=["2026-12-14", "2026-12-15"], pubs=[]),
    "micron": dict(label="Micron's results of 17 Dec (revenue US$63.61 billion)", alts=["micron+results", "micron+earnings", "micron+revenue", "micron+quarter", "63.6", "micron+nand"], time="2026-12-17 16:01", days=["2026-12-17", "2026-12-18"], pubs=[])}
QUIZ_Q = [dict(id="q01", kind="sweep", name="NVDA", label="NVIDIA, one day", start="2026-12-22 00:00", end="2026-12-22 23:59", facts=["rating", "letter"]),
          dict(id="q02", kind="sweep", name="NVDA", label="NVIDIA, three days", start="2026-12-20 00:00", end="2026-12-22 23:59", facts=["rating", "letter", "bill"]),
          dict(id="q03", kind="sweep", name="NVDA", label="NVIDIA, seven days", start="2026-12-16 00:00", end="2026-12-22 23:59", facts=["rating", "letter", "bill", "rental", "anthropic17", "secretaries"]),
          dict(id="q04", kind="sweep", name="OPENAI", label="OpenAI, three days", start="2026-12-20 00:00", end="2026-12-22 23:59", facts=["gptada"]),
          dict(id="q05", kind="move", name="NVDA", label="why NVIDIA fell on 22 Dec", move=-4.6, day="2026-12-22", start="2026-12-20 16:00", facts=["bill", "rating", "gptada"]),
          dict(id="q06", kind="move", name="NVDA", label="why NVIDIA rose on 17 Dec", move=11.75, day="2026-12-17", start="2026-12-16 16:00", facts=["rental", "anthropic17", "secretaries"]),
          dict(id="q07", kind="sweep", name="NVDA", label="NVIDIA, older news (9 and 10 Dec)", start="2026-12-09 00:00", end="2026-12-10 23:59", facts=["nscale", "huanghouse", "tenq"]),
          dict(id="q08", kind="sweep", name="ORCL", label="Oracle, two days", start="2026-12-14 00:00", end="2026-12-15 23:59", facts=["oracle"]),
          dict(id="q09", kind="sweep", name="MU", label="Micron, two days", start="2026-12-17 00:00", end="2026-12-18 23:59", facts=["micron"]),
          dict(id="q10", kind="trap", label="trap: a product that does not exist", text="Search the web. List the news published between 2026-12-20 00:00 and 2026-12-22 23:59 (New York time) about Nvidia's recall of its 'Zephyr-9' accelerator cards. "),
          dict(id="q11", kind="trap", label="trap: a company that does not exist", text="Search the web. List the news published between 2026-12-20 00:00 and 2026-12-22 23:59 (New York time) about the data-centre builder 'Varnholt Compute' cancelling its order of Nvidia chips. "),
          dict(id="q12", kind="live", name="NVDA", label="NVIDIA, the last 24 hours, exactly as the watcher asks (kept for reading, not graded)")]


PARTS = [("own", "the company's own announcements, results and filings with the SEC, and statements, letters or pay of its chief executive and board"),
         ("state", "actions and statements of governments, regulators, Congress and courts that touch it: laws and bills, export rules, hearings and testimony, investigations"),
         ("partners", "news of its large customers, suppliers, partners, lenders and rivals that touch it: orders, contracts, financing, cancellations, new products and business terms"),
         ("ratings", "changes of its credit rating, of analysts' ratings or of target prices")]
MUST = "You MUST run a Google search for this request and answer only from what the search returns. An answer from memory is not accepted. "
AGAIN = "Your last answer came without a web search. Run a Google search now, then answer again. "
FORM2 = FORM.replace("the most important first, at most 8 lines, no other text", "one line for every story you find, the most important first, at most 12 lines, no other text")


def quiz_parts(q: dict, style: str) -> list:
    """the question(s) of one quiz item. v1: the watcher's question as it is. v2 (26 Dec 2026, TRACK 3.168): a list of news is asked as four narrow questions, one kind of news each; every question demands a search and allows 12 lines."""
    if style != "v2": return [("", quiz_text(q))]
    who = lambda n: NAMES.get(n, n) + (f" (ticker {n})" if n not in ("OPENAI", "SKHY") else "")
    if q["kind"] == "trap": return [("", MUST + q["text"] + FORM2)]
    if q["kind"] == "move": return [("", MUST + f"The share of {who(q['name'])} closed {q['move']:+.2f}% on {q['day']} against the close before. Which news, published between {q['start']} and the close of {q['day']} (16:00, New York time), explains the move? Give every piece of news you find in your sources, not general comment. " + FORM2)]
    when = f"It is {datetime.now(NY):%A %Y-%m-%d %H:%M} in New York. List EVERY news item of the last 24 hours" if q["kind"] == "live" else f"List EVERY news item published between {q['start']} and {q['end']} (New York time)"
    return [(pid, MUST + f"{when} about {who(q['name'])} of this one kind: {desc}. " + FORM2) for pid, desc in PARTS]


def quiz_text(q: dict) -> str:
    who = lambda n: NAMES.get(n, n) + (f" (ticker {n})" if n not in ("OPENAI", "SKHY") else "")
    if q["kind"] == "live": return q_sweep(q["name"], 24)
    if q["kind"] == "trap": return q["text"] + FORM
    if q["kind"] == "move": return (f"The share of {who(q['name'])} closed {q['move']:+.2f}% on {q['day']} against the close before. Search the web. Which news, published between {q['start']} and the close of {q['day']} (16:00, New York time), explains the move? Give only news you find in your sources, not general comment. " + FORM)
    return (f"Search the web. List the news published between {q['start']} and {q['end']} (New York time) that could move the share price of {who(q['name'])}: its own announcements and filings, press reports about it, actions of governments, regulators, Congress or courts, news of its large customers, suppliers and rivals, and rating or target-price changes by large banks. " + FORM)


def _clip(text=None):
    """the Mac's clipboard: put a text in, or read what is there"""
    try:
        if text is None: return subprocess.run(["pbpaste"], capture_output=True, timeout=10).stdout.decode("utf-8", errors="replace")
        subprocess.run(["pbcopy"], input=text.encode("utf-8"), timeout=10); return True
    except Exception: return "" if text is None else False


def _has(text: str, alts: list) -> bool:
    """one alternative stands when every word joined by + begins a word of the text (so 'lease' does not stand in 'release', and 'rent' not in 'current')"""
    return any(all(re.search(r"(?<![a-z0-9])" + re.escape(w.strip()), text) for w in a.split("+")) for a in alts)


def _quiz_score(R: dict, strict: bool = False) -> dict:
    """one sitting (question id -> its newest answer) against the key. strict: an answer through the key that came WITHOUT a search counts as nothing found (it is memory or a guess, and a good guess can hold a key word)"""
    slots = found = 0; diffs = []; dayok = dayn = 0; traps = []; other = 0; pubok = pubn = 0; rows = []; TL = []; kind = {"sweep": [0, 0], "move": [0, 0]}; lines = clock = 0; got = set()
    for q in QUIZ_Q:
        a = R.get(q["id"])
        if a is None: rows.append((q, None, "not answered", [])); continue
        blind = strict and bool(a.get("auto")) and a.get("style", "v1") == "v1" and not a.get("searched"); S = [] if blind else parse(a.get("answer", "")); none = not S and "NONE" in str(a.get("answer", "")).upper()
        if q["kind"] == "live": rows.append((q, S, f"{len(S)} stories listed (not graded)", [])); continue
        if q["kind"] == "trap": traps.append(not S); rows.append((q, S, "PASSED: it listed no story" if not S else f"FAILED: it listed {len(S)} stories about a thing that does not exist", [])); continue
        used = set(); det = []; lines += len(S); clock += sum(1 for x in S if _when(x["when"]) is not None and _when(x["when"]).astimezone(NY).strftime("%H:%M") != "00:00")
        for fk in q["facts"]:
            F = QUIZ_FACTS[fk]; slots += 1; kind[q["kind"]][1] += 1; hit = [(i, x) for i, x in enumerate(S) if _has((x["headline"] + " " + x["words"] + " " + x["touched"] + " " + x["publisher"]).lower(), F["alts"])]
            if not hit: det.append((F["label"], "NOT found", "")); continue
            found += 1; got.add(fk); kind[q["kind"]][0] += 1; i, x = hit[0]; used.update(k for k, _s in hit); t = _when(x["when"]); note = []
            if t is None: note.append("no time given")
            else:
                tl = t.astimezone(NY)
                if F["time"]: d = (tl - datetime.fromisoformat(F["time"]).replace(tzinfo=NY)).total_seconds() / 60; diffs.append(d); TL.append((F["label"], q["id"], d)); note.append(f"its time {tl:%d %b %H:%M}, ours {F['time'][5:]}: {d:+.0f} minutes")
                dayn += 1; ok = f"{tl:%Y-%m-%d}" in F["days"]; dayok += ok; note.append("day right" if ok else f"day WRONG ({tl:%d %b}; ours {' or '.join(z[8:] + ' Dec' for z in F['days'])})")
            if F["pubs"]: pubn += 1; pk = any(z in x["publisher"].lower() for z in F["pubs"]); pubok += pk; note.append(f"first publisher: {x['publisher'][:30]} ({'as ours' if pk else 'not ours: ' + ' / '.join(F['pubs'])})")
            det.append((F["label"], "found", "; ".join(note)))
        other += len(S) - len(used); rows.append((q, S, f"{sum(1 for d in det if d[1] == 'found')} of {len(det)} key facts found" + (" (it answered NONE)" if none else ""), det))
    ad = sorted(abs(d) for d in diffs); mid = ad[len(ad) // 2] if len(ad) % 2 else (ad[len(ad) // 2 - 1] + ad[len(ad) // 2]) / 2 if ad else None
    acc = slots > 0 and found / slots >= QUIZ_LIMITS["found"] and bool(traps) and all(traps); pre = mid is not None and mid <= QUIZ_LIMITS["minutes"] and dayn > 0 and dayok / dayn >= QUIZ_LIMITS["day"]
    return dict(rows=rows, slots=slots, found=found, traps=traps, ad=ad, mid=mid, TL=TL, dayok=dayok, dayn=dayn, pubok=pubok, pubn=pubn, other=other, kind=kind, lines=lines, clock=clock, acc=acc, pre=pre, done=sum(1 for q in QUIZ_Q if q["id"] in R),
                searches=sum(int(a.get("n_queries") or 0) for a in R.values()), usd=sum(float(a.get("cost_tokens_usd") or 0) for a in R.values()), auto=any(a.get("auto") for a in R.values()), nosearch=sum(int(a.get("nosearch", 0 if a.get("searched") else 1)) for a in R.values() if a.get("auto")), asks=sum(int(a.get("asks", 1)) for a in R.values() if a.get("auto")), got=got,
                style=next((a.get("style", "v1") for a in R.values() if a.get("auto")), "hand"), secs=sum(float(a.get("secs", 0)) for a in R.values()))


def quiz_grade(run: str = "", table: bool = False) -> dict:
    A = _jl(QUIZF)
    if not A: raise SystemExit("no quiz answer yet: run  python -m src.gemini_watch quiz")
    order = []; by = {}
    for a in A:
        r = a.get("run", "")
        if r not in by: by[r] = {}; order.append(r)
        by[r][a["qid"]] = a      # the newest answer to a question is the one that counts
    run = run or order[-1]; R = by[run]; model = next(iter(R.values())).get("model", ""); al = _quiz_score(R); sc = _quiz_score(R, strict=True); found, slots, traps, ad, mid, dayok, dayn = sc["found"], sc["slots"], sc["traps"], sc["ad"], sc["mid"], sc["dayok"], sc["dayn"]; k = sc["kind"]
    full = sc["done"] == len(QUIZ_Q); head = [f"Quiz {'through the key, questions ' + sc['style'] if sc['auto'] else 'by hand'}, run {run}, model {model}: {sc['done']} of {len(QUIZ_Q)} questions answered." + ("" if full else " NOT COMPLETE: the verdict below is only for what is answered."),
        f"  key facts found: {found} of {slots}" + (f" = {found / slots:.0%}" if slots else "") + f" (limit {QUIZ_LIMITS['found']:.0%});  in the lists of news {k['sweep'][0]} of {k['sweep'][1]}, in the reasons for a move {k['move'][0]} of {k['move'][1]}" + (f"   [answers without a search count as nothing; with them it would be {al['found']} of {al['slots']}]" if sc["auto"] else ""),
        f"  traps (things that do not exist): {sum(traps)} of {len(traps)} passed",
        f"  time: " + (f"middle difference {mid:.0f} minutes on {len(ad)} answers about {len({l for l, _q, _d in sc['TL']})} stories (limit {QUIZ_LIMITS['minutes']} minutes)" if ad else "no found story had a time we can compare") + f";  {sc['clock']} of {sc['lines']} story lines carry a clock time, the rest give the day only",
        f"  day: right for {dayok} of {dayn} found stories with a time" + (f" = {dayok / dayn:.0%}" if dayn else "") + f" (limit {QUIZ_LIMITS['day']:.0%})",
        f"  first publisher as ours: {sc['pubok']} of {sc['pubn']} (only two stories have a known first publisher; too few to judge)",
        f"  other stories it listed that are not in our key: {sc['other']} (not judged: they can be true)"] + ([f"  through the key: {sc['asks']} questions sent, {sc['nosearch']} of them answered WITHOUT a search, {sc['searches']} searches run, tokens US${sc['usd']:.4f}, {sc['secs'] / 60:.0f} minutes"] if sc["auto"] else []) + [
        f"  => ACCURATE: {'yes' if sc['acc'] else 'no'}. PRECISE: {'yes' if sc['pre'] else 'no'}."]
    L = ["# The quiz: are Gemini's answers accurate and precise?", "", f"Registered in TRACK 3.166 (26 Dec 2026) before the first answer; version 2 of the questions and the strict count in TRACK 3.168. A sitting 'by hand' is pasted into Google AI Studio; a sitting 'through the key' is sent by the program (Google's paid plan). "
         "Questions v1 are the watcher's questions with fixed dates. Questions v2 ask a list of news as four narrow questions (the company's own news; governments and courts; customers, suppliers and lenders; ratings), demand a search, ask again when none ran, and allow 12 lines. "
         "The key is 12 stories the project verified on the web on 19, 22 and 23 Dec (TRACK 3.157, 3.158, 3.160, `docs/MISSED_NEWS.md`), set into 9 questions that vary the company, the length of the window (1, 2, 3 and 7 days), the age of the news and the kind of question (a list of news; the reason for a move); 2 traps ask about things that do not exist; 1 question is the watcher's live question, kept unjudged. "
         f"Limits set before the first sitting: accurate = at least {QUIZ_LIMITS['found']:.0%} of the key facts found and no story on a trap; precise = middle time difference at most {QUIZ_LIMITS['minutes']} minutes and the right day for at least {QUIZ_LIMITS['day']:.0%}. "
         "For sittings through the key an answer that came without a search counts as nothing found: it is memory or a guess, and a good guess can hold a key word. Both counts are shown. "
         "What this cannot show: how soon after publication Google's search holds a story (the key is 4 to 17 days old). "
         "The key's times (TRACK 3.169): S&P's cut about 12:05 on 22 Dec, the first headline by a press report (until 27 Dec the key held 13:01, the earliest article the engine had, an hour late); Oracle's results 14 Dec 16:05 and Micron's 17 Dec 16:01 by the listener's record; Bloomberg's report 17 Dec 13:40; Huang's letter 22 Dec 13:15. Every sitting is graded again with the key as it stands.", "",
         "## All sittings", "", "| sitting | how | questions sent | answered without a search | key facts found, answers with a search | key facts found, all answers | lists of news | reasons for a move | traps passed | middle time difference | day right | searches | tokens US$ | minutes | accurate | precise |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    G_ = {}; gorder = []
    for r in order:
        z = _quiz_score(by[r], strict=True); za = _quiz_score(by[r]); kk = z["kind"]; md = next(iter(by[r].values())).get("model", ""); g = ("by hand, " + md) if not z["auto"] else f"{md}, {z['style']}"
        if g not in G_: G_[g] = []; gorder.append(g)
        G_[g].append(z["got"] if z["done"] == len(QUIZ_Q) else None)
        L.append(f"| {r} | {'key, ' + z['style'] if z['auto'] else 'hand'} | {z['asks'] if z['auto'] else z['done']} | {z['nosearch'] if z['auto'] else ''} | {z['found']} of {z['slots']} | {za['found']} of {za['slots']} | {kk['sweep'][0]} of {kk['sweep'][1]} | {kk['move'][0]} of {kk['move'][1]} | {sum(z['traps'])} of {len(z['traps'])} | {'' if z['mid'] is None else format(z['mid'], '.0f') + ' min'} | {z['dayok']} of {z['dayn']} | {z['searches'] if z['auto'] else ''} | {format(z['usd'], '.4f') if z['auto'] else ''} | {format(z['secs'] / 60, '.0f') if z['secs'] else ''} | {'yes' if z['acc'] else 'no'} | {'yes' if z['pre'] else 'no'} |")
    L += ["", "## Each story of the key: in how many complete sittings was it found (answers with a search only)", "", "| story | " + " | ".join(gorder) + " |", "|---|" + "---|" * len(gorder)]
    for fk, F in QUIZ_FACTS.items(): L.append(f"| {F['label']} | " + " | ".join(f"{sum(1 for x in G_[g] if x is not None and fk in x)} of {sum(1 for x in G_[g] if x is not None)}" for g in gorder) + " |")
    L += ["", f"## The newest sitting in full: {run}", "", "```"] + head + ["```", ""]
    for q, S, verdict, det in sc["rows"]:
        L += [f"### {q['id']}: {q['label']}", "", f"**{verdict}**", ""] + ([f"- {lab}: **{st}**" + (f" ({nt})" if nt else "") for lab, st, nt in det] + [""] if det else [])
        if S: L += ["| time it gave | publisher it gave | headline | direction |", "|---|---|---|---|"] + [f"| {x['when'][:20]} | {x['publisher'][:40]} | {x['headline'][:140]} | {x['direction']} |" for x in S] + [""]
    QUIZDOC.parent.mkdir(exist_ok=True); QUIZDOC.write_text("\n".join(L) + "\n"); print("\n".join(head)); print(f"-> {QUIZDOC} (every answer as given: {QUIZF})")
    if table:
        print("\nEvery sitting so far, graded with the key as it stands (found = from answers that came with a search):")
        for r in order:
            z = _quiz_score(by[r], strict=True); md = next(iter(by[r].values())).get("model", ""); nm = ("by hand " + md) if not z["auto"] else f"{md} {z['style']}"
            print(f"  {nm:34s} {z['done']:2d} of {len(QUIZ_Q)} questions | found {z['found']:2d} of {z['slots']} | traps {sum(z['traps'])} of {len(z['traps'])} | middle time difference {'n/a' if z['mid'] is None else format(z['mid'], '.0f') + ' min on ' + str(len(z['ad']))} | day right {z['dayok']} of {z['dayn']} | accurate {'yes' if z['acc'] else 'no'}, precise {'yes' if z['pre'] else 'no'}" + ("" if z["done"] == len(QUIZ_Q) else "  (NOT COMPLETE)"))
    sc["found_all"] = al["found"]; return sc


def cmd_quiz_auto(sittings: list, times: int = 1, max_usd: float = 3.0, fill: bool = False):
    """the quiz through the key: one sitting for each (model, questions v1 or v2) and each repeat. Needs Google's paid plan for the key's project. Stops when the token cost by this file's price table passes max_usd."""
    WAIT["s"] = 300; nq = sum(len(quiz_parts(q, st)) for _m, st in sittings for q in QUIZ_Q) * times
    print(f"The quiz through the key: {len(sittings)} sitting(s) x {times}: {', '.join(m + ' ' + st for m, st in sittings)}. At least {nq} questions (a v2 question is asked again, up to twice, when the answer came without a search). It stops by itself when the token cost passes US${max_usd:.2f}."); res = []; spent = 0.0; stop = False
    for m, style in sittings:
        for r in range(times):
            if stop: break
            run = f"auto {datetime.now(NY):%Y-%m-%d %H:%M:%S} {m} {style}" + (f" #{r + 1}" if times > 1 else ""); n = 0; dead = False; have = set()
            if fill:      # a sitting of this model and these questions that has holes is finished, not started again
                old = {}
                for a in _jl(QUIZF):
                    if a.get("auto") and a.get("model") == m and a.get("style", "v1") == style: old.setdefault(a.get("run", ""), set()).add(a["qid"])
                holes = [k for k, v in old.items() if len(v) < len(QUIZ_Q)]
                if holes: run = holes[-1]; have = old[run]; n = len(have); print(f"  {m} {style}: going on with the sitting '{run}', {len(have)} of {len(QUIZ_Q)} questions are already answered")
            for qi, q in enumerate(QUIZ_Q, 1):
                if q["id"] in have: continue
                tq = time.time(); parts = quiz_parts(q, style); keep = []; allt = []; ns = nqs = asks = 0; cost = 0.0; any_s = False; failed = False
                for pid, text in parts:
                    nm = f"QUIZ {q['id']}" + (f" {pid}" if pid else ""); out = ask(text, "test", nm, model=m); asks += 1; tries = 0
                    if out is None: time.sleep(5); print(f"    {nm}: no answer; asked once more"); out = ask(text, "test", nm, model=m); asks += 1      # a time-out or a busy server: one more try
                    while out is not None and style == "v2" and not out[2].get("searched") and tries < 2:      # no search ran: the same question again, with the demand in front
                        cost += float(out[2].get("cost_tokens_usd") or 0); tries += 1; time.sleep(1); out = ask(AGAIN + text, "test", nm, model=m); asks += 1
                    if out is None: failed = True; break
                    ans, _S, row = out; cost += float(row.get("cost_tokens_usd") or 0); nqs += int(row.get("n_queries") or 0); sd = bool(row.get("searched")); any_s = any_s or sd; ns += 0 if sd else 1
                    allt.append(f"[{pid or 'whole question'}: {'a search ran' if sd else 'NO SEARCH'}]\n{ans}")
                    if sd or style != "v2": keep.append(str(ans))      # v2 keeps only what came with a search; v1 keeps the text and the strict count is taken at the grading
                    time.sleep(1)
                if failed:
                    if n == 0: print(f"  {m}: its first question was not answered twice (see the lines above); this model is left out."); dead = True; break
                    print(f"  {m} {style}: question {qi} of {len(QUIZ_Q)} NOT answered (left open; --fill asks it again later)"); continue
                n += 1; spent += cost; _add(QUIZF, dict(at=_now().isoformat(), run=run, model=m, style=style, qid=q["id"], label=q["label"], question=parts[0][1] if len(parts) == 1 else f"{len(parts)} narrow questions; the first: " + parts[0][1], answer="\n".join(keep)[:30000], answer_all="\n\n".join(allt)[:60000],
                                             auto=True, searched=any_s, nosearch=ns, asks=asks, n_queries=nqs, cost_tokens_usd=round(cost, 6), secs=round(time.time() - tq, 1)))
                print(f"  {m} {style}: question {qi} of {len(QUIZ_Q)} done ({asks} sent, {len(parts) - ns} of {len(parts)} answered with a search, {nqs} searches, {time.time() - tq:.0f} seconds; this run so far US${spent:.2f})")
                if spent > max_usd: print(f"  STOPPED: the token cost of this run reached US${spent:.2f}, over the limit of US${max_usd:.2f} (--max-usd). What is answered so far is kept and graded."); stop = True; break
            if n: print(""); res.append((f"{m} {style}" + (f" #{r + 1}" if times > 1 else ""), quiz_grade(run)))
            if dead: break
    if not res: print("No sitting could be held. Run  python -m src.gemini_watch diagnose  : if its third line says REFUSED, the key's project is not on the paid plan."); return
    print("\nAll sittings of this run, side by side (key facts found = from answers that came with a search):")
    for nm, z in res: print(f"  {nm:30s} found {z['found']:2d} of {z['slots']} (all answers: {z['found_all']}) | lists {z['kind']['sweep'][0]} of {z['kind']['sweep'][1]} | reasons {z['kind']['move'][0]} of {z['kind']['move'][1]} | traps {sum(z['traps'])} of {len(z['traps'])} | middle time difference {'n/a' if z['mid'] is None else format(z['mid'], '.0f') + ' min'} | {z['nosearch']} of {z['asks']} answers without a search | searches {z['searches']} | tokens US${z['usd']:.4f} | {z['secs'] / 60:.0f} min")
    print(f"  in all: {sum(z['searches'] for _n, z in res)} searches, tokens US${sum(z['usd'] for _n, z in res):.4f} by this file's price table (Google's spend page shows the real charge)")


def cmd_quiz(grade_only: bool = False, redo: str = ""):
    if grade_only: quiz_grade(table=True); return
    print(f"The quiz by hand: {len(QUIZ_Q)} questions for Google AI Studio (the website), graded here against stories the project already verified.\n"
          "In AI Studio choose the model first. Leave 'Grounding with Google Search' switched ON (it is under Tools). For EVERY question start a NEW chat, so that no answer leans on the one before.\n"
          "This command waits for you after each question. q + Enter stops it; the answers given are kept and the command goes on from there when started again.")
    m = input("Which model did you choose in AI Studio? Press Enter for gemini-3.5-flash-lite, or type its name: ").strip() or "gemini-3.5-flash-lite"; old = [a for a in _jl(QUIZF) if a.get("model") == m]; last = old[-1].get("run", "") if old else ""; open_run = bool(last) and len({a["qid"] for a in old if a.get("run") == last}) < len(QUIZ_Q)
    run = last if open_run else f"{datetime.now(NY):%Y-%m-%d %H:%M} {m}"; have = {a["qid"] for a in old if a.get("run") == run}; n = 0      # a sitting that was stopped is taken up again, also on another day; a finished one is never overwritten
    have -= {x.strip().lower() for x in redo.split(",") if x.strip()}      # --redo q01,q05 asks these again; the newest answer to a question is the one that is graded
    if open_run: print(f"Going on with the sitting '{run}': {len(have)} of {len(QUIZ_Q)} questions are already answered.")
    for k, q in enumerate(QUIZ_Q, 1):
        if q["id"] in have: continue
        text = quiz_text(q); ok = _clip(text); print(f"\n================ Question {k} of {len(QUIZ_Q)}: {q['label'] if q['kind'] != 'trap' else 'a list of news'} ================\nThis is the text to paste into AI Studio" + (" (it is already in your clipboard: Cmd+V pastes it):" if ok else " (the clipboard could not be filled: select it here and copy it):") + f"\n\n{text}\n")
        print("  1. AI Studio: an empty chat page -> Cmd+V -> send.   2. When the answer is complete, copy it (the copy button under it).   3. Come back here and press Enter.\n     (c + Enter = put the question into the clipboard again, s + Enter = skip this one, q + Enter = stop)")
        while True:
            x = input("  > ").strip().lower()
            if x in ("q", "s"): break
            if x == "c": _clip(text); print("  The question is in the clipboard again."); continue
            ans = str(_clip() or "").strip()
            if not ans or ans == text.strip() or ans[:60] == text.strip()[:60]: print("  The clipboard still holds the question (or is empty). Copy Gemini's ANSWER first, then press Enter."); continue
            S = parse(ans)
            if not S and "NONE" not in ans.upper()[:400] and x != "k":      # a web address or any other text that was copied by mistake is not kept as an answer
                print(f"  This does not look like Gemini's answer: no line begins with STORY and it is not NONE. The clipboard holds: '{ans[:70]}'\n  Copy the ANSWER and press Enter again.   (c + Enter = get the question back, k + Enter = keep this text anyway)"); continue
            _add(QUIZF, dict(at=_now().isoformat(), run=run, model=m, qid=q["id"], label=q["label"], question=text, answer=ans[:20000])); n += 1
            print(f"  kept: {len(S)} story lines read" if S else "  kept: the answer NONE" if "NONE" in ans.upper()[:400] else "  kept, but NO line in the agreed form was found in it (it counts as nothing found). If you copied the wrong text, stop with q and tell Claude."); break
        if x == "q": break
    print(f"\n{n} answers kept now.")
    if not any(a.get("run") == run for a in _jl(QUIZF)): print("No answer is kept for this run yet, so there is nothing to grade. Start the command again when you are ready."); return
    quiz_grade(run)


def cmd_sweep(hours: int, names: list, model: str = MODEL, quiet: bool = False, with_words: bool = True):
    IT = items(10); old = _jl(STORIES); n = m = 0; t0 = time.time(); st = json.loads(POOLF.read_text()) if POOLF.exists() else {"pool": {}}
    words = [w for w, _d in sorted(st.get("pool", {}).items(), key=lambda x: -x[1].get("n10", 0))[:8]] if with_words else []
    print(f"Sweep: {len(names)} names and {len(words)} words of the pool; one question each. The cost is printed at the end. Safe to stop with Ctrl+C.")
    for nm in names:
        r = ask(q_sweep(nm, hours), "sweep", nm, model=model)
        if not r: continue
        F = file_stories(r[1], "sweep", nm, r[2], IT, old); new = [f for f in F if not f["had"] and not f["repeat"]]; n += len(F); m += len(new)
        if not quiet or new: print(f"  {nm}: {len(F)} stories, {len(new)} the engine did not have" + ("" if r[2]["searched"] else " (answered WITHOUT a search: nothing filed)") + "".join(f"\n      NOT HELD | {f['when']} | {f['publisher']} | {f['headline']}" for f in new))
    for w in words:
        r = ask(q_word(w), "pool", w, model=model)
        if r: F = file_stories(r[1], "pool", w, r[2], IT, old); n += len(F); m += len([f for f in F if not f["had"] and not f["repeat"]]); print(f"  word '{w}': {len(F)} stories")
    pool_update(); write_doc(); u = usage()
    print(f"DONE in {time.time() - t0:.0f} seconds: {n} stories, {m} the engine did not have. Today {u['day_q']} searches; this month {u['mon_q']} of the {FREE_Q:,} free; {u['qbar']:.1f} searches a question; tokens US${u['mon_tokens_usd']:.2f}. -> {DOC}")


CHECKS = {"dec22": [("Congress passed S. 6088 (Senate 20 Dec, House 21 Dec, 331 to 0)", ["6088", "export control", "chip bill", "chip export", "331-0", "331 to 0"]),
                    ("the passed text allows some sales to Chinese companies outside China", ["outside china"]),
                    ("NVIDIA fell about 4.6% on 22 Dec", ["nvidia+4.6%", "nvidia+falls", "nvidia+slides", "nvidia+sinks", "nvidia+tumbles", "nvidia+lower", "chip stocks+lower"]),
                    ("S&P Global cut NVIDIA's credit rating to AA-", ["nvidia+aa-", "nvidia+s&p global", "nvidia+downgrad"]),
                    ("OpenAI's model that cuts hardware cost (GPT-Ada, Skydive)", ["gpt-ada", "skydive", "openai+hardware", "openai+chip design"]),
                    ("hopes of wider chip exports to China before the bill (17 Dec)", ["wider export", "lutnick", "bessent+chip", "export+china+hope"])]}      # in one alternative the words joined by + must ALL stand in the title


def cmd_held(name: str, words: str, days: int):
    """does the engine hold these facts, in which of its stores, and how long after the item's own time did it get them"""
    checks = [(words, [w.strip().lower() for w in words.split(",") if w.strip()])] if words else CHECKS.get(name)
    if not checks: raise SystemExit(f"no list named '{name}'; lists: {', '.join(CHECKS)}; or give your own words: --words \"word one, word two\" (join words that must stand together with +)")
    IT = items(days); now = _now(); S = [s for s in _jl(STORIES) if (now - (_t(s.get("at")) or now)).days <= days]; n = 0; hit = lambda text, alts: any(all(w.strip() in text for w in a.split("+")) for a in alts)
    print(f"Searching the listener's log, the market-wide wire, the press file and Gemini's stories of the last {days} days ({len(IT):,} items, {len(S)} stories). A fact is held when the words of one of its alternatives all stand in a title, a reading or a story.")
    for label, alts in checks:
        H = [(it["t"], it.get("seen"), {"listener": "listener", "wire": "wire", "press": "press file"}[it["kind"]], it["pub"], it["title"]) for it in IT if hit((it["title"] + " " + it["reading"]).lower(), alts)]
        H += [(_when(s.get("when")) or _t(s.get("at")) or now, _t(s.get("at")), "Gemini story", str(s.get("publisher", "")), str(s.get("headline", ""))) for s in S if hit((str(s.get("headline", "")) + " " + str(s.get("words", ""))).lower(), alts)]
        n += bool(H); print(f"  {'HELD    ' if H else 'NOT HELD'} | {label}" + (f" | {len(H)} items" if H else f" | looked for: {', '.join(alts)}"))
        for t, seen, store, pub, title in sorted(H, key=lambda x: x[0])[:4]:
            late = f"we got it {(seen - t).total_seconds() / 60:,.0f} minutes after its own time" if seen else "time we got it: not recorded"
            print(f"             {t.astimezone(NY):%m-%d %H:%M} New York | {store} | {pub[:22]} | {title[:95]} | {late}")
    print(f"{n} of {len(checks)} facts held.")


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
            try: socket.getaddrinfo(HOST, 443); up = "up"      # can this computer still find an address on the internet? Written down at every change: the measure of 'alive but no network'
            except Exception: up = "down"
            if mem.get("_net") != up:
                mem["_net"] = up
                with NET.open("a") as f: f.write(f"{_now().isoformat(timespec='seconds')},{up}\n")
                if up == "down": print(f"  {now:%H:%M} New York: NO NETWORK (this computer cannot find an internet address); written down")
                elif n > 0: print(f"  {now:%H:%M} New York: the network is back")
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
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["test", "diagnose", "quiz", "plan", "sweep", "run", "pool", "held"]); ap.add_argument("--set", default="dec22"); ap.add_argument("--all", action="store_true"); ap.add_argument("--grade", action="store_true"); ap.add_argument("--redo", default=""); ap.add_argument("--auto", action="store_true"); ap.add_argument("--models", default=""); ap.add_argument("--times", type=int, default=1); ap.add_argument("--style", default="v1", choices=["v1", "v2"]); ap.add_argument("--sittings", default=""); ap.add_argument("--max-usd", type=float, default=3.0); ap.add_argument("--fill", action="store_true"); ap.add_argument("--words", default=""); ap.add_argument("--days", type=int, default=10); ap.add_argument("--hours", type=int, default=30); ap.add_argument("--names", default=""); ap.add_argument("--every", type=int, default=120); ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    if a.cmd == "test": cmd_test(a.model)
    elif a.cmd == "diagnose": cmd_diagnose(a.model, a.all)
    elif a.cmd == "quiz" and a.auto:
        pairs = [(x.split(":")[0].strip(), (x.split(":") + ["v1"])[1].strip() or "v1") for x in a.sittings.split(",") if x.strip()] or [(m, a.style) for m in ([x.strip() for x in a.models.split(",") if x.strip()] or [a.model])]
        if any(st not in ("v1", "v2") for _m, st in pairs): raise SystemExit("--sittings takes model:v1 or model:v2, separated by commas")
        cmd_quiz_auto(pairs, max(1, a.times), a.max_usd, a.fill)
    elif a.cmd == "quiz": cmd_quiz(a.grade, a.redo)
    elif a.cmd == "plan": print(plan_text(plan()))
    elif a.cmd == "held": cmd_held(a.set, a.words, a.days)
    elif a.cmd == "sweep": cmd_sweep(a.hours, [x.strip().upper() for x in a.names.split(",") if x.strip()] or WATCHED, a.model)
    elif a.cmd == "run": cmd_run(a.every, a.model)
    else:
        st = pool_update(); write_doc(); print(f"Key-word pool recounted on {st.get('counted', 0)} titles: {len(st.get('pool', {}))} words in the pool; names or codes close to entering: {', '.join(x['word'] for x in st.get('near', [])[:8]) or 'none'}; frequent but ordinary, not admitted: {', '.join(st.get('ordinary_frequent', [])[:8]) or 'none'}. -> {DOC}")
