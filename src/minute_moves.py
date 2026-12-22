"""minute_moves.py -- how often does a stock move sharply within minutes, and what did one day look like by the minute.

Founder, 19 Dec 2026, on the Gemini detector GM-1: 'i would lower the criteria from 3% in 30minutes down to +-2% change in current minute stock
price within 5 minutes.' Before the detector is built, the number of questions that setting would send is COUNTED on real minute prices, next to
the other settings (TRACK 3.158). Free: Yahoo's 1-minute bars, regular and extended hours. Yahoo keeps them for a short time only (about a week,
up to about 30 days), so every run adds the days it gets to data_provenance/intraday/minute_moves (ignored folder, not uploaded) and the history
grows when this runs with the daily block.

A trigger = the price is LIMIT % or more above or below the price WINDOW minutes earlier. After a trigger the same stock is quiet for 30 minutes
(one question per burst). Three parts of the day are counted apart: the first 5 minutes after the open (09:30 to 09:35 New York, where a jump is
mostly the overnight gap), the rest of the regular session, and the hours before and after it.

    python -m src.minute_moves count                                                                      # the 20 pool stocks; 80 small requests, time printed at the end
    python -m src.minute_moves day --ticker NVDA --day 2026-12-17 --marks "13:40=Bloomberg: rental terms"       # one day by the minute; times are New York
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd

NY = "America/New_York"; STORE = Path("data_provenance/intraday/minute_moves"); DOCS = Path("docs"); LOG = Path("data_provenance/live/events.jsonl")
POOL = ["AAPL", "AMD", "AMZN", "AVGO", "CRWD", "CSCO", "EMR", "GE", "GOOG", "IBM", "INTC", "META", "MSFT", "MU", "NVDA", "ORCL", "QCOM", "SNDK", "TSM", "TXN"]      # docs/POOL_PLAN.md
LIMITS = [1.0, 1.5, 2.0, 3.0]; WINDOWS = [5, 10, 30]; MAIN = (2.0, 5); QUIET = 30; FREE = 5000; PRICE = 14.0      # Google's list on 19 Dec 2026: 5,000 grounded questions a month free, then US$14 per 1,000


def _get(sym: str, quiet: bool = False) -> pd.Series:
    """the stored 1-minute closes of one symbol plus whatever Yahoo still gives; index in New York time"""
    STORE.mkdir(parents=True, exist_ok=True); f = STORE / f"{sym}.parquet"; parts = []
    if f.exists(): parts.append(pd.read_parquet(f)["close"])
    try:
        import yfinance as yf, logging
        logging.getLogger("yfinance").setLevel(logging.CRITICAL)      # Yahoo refuses the requests that reach back too far; those refusals are expected and not printed
        today = pd.Timestamp.now(tz=NY).normalize().tz_localize(None)
        for k in range(4):                                      # four requests of 7 days: Yahoo refuses a longer 1-minute request and anything older than about 30 days
            b = today + pd.Timedelta(days=1 - 7 * k); a = b - pd.Timedelta(days=7)
            try: df = yf.download(sym, start=a.strftime("%Y-%m-%d"), end=b.strftime("%Y-%m-%d"), interval="1m", prepost=True, progress=False, auto_adjust=False)
            except Exception: df = None
            if df is None or not len(df): continue
            c = df["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c; ix = pd.DatetimeIndex(c.index); ix = ix.tz_localize(NY) if ix.tz is None else ix
            parts.append(pd.Series(c.to_numpy(float), index=pd.DatetimeIndex(ix.tz_convert("UTC"), name="ts"), name="close").dropna())
    except Exception as e:
        if not quiet: print(f"  {sym}: no download ({type(e).__name__}: {str(e)[:80]}); stored bars only")
    if not parts: return pd.Series(dtype=float)
    s = pd.concat(parts); s = s[~s.index.duplicated(keep="last")].sort_index(); s.to_frame("close").to_parquet(f)
    return s.tz_convert(NY)


def _part(t) -> str:
    m = t.hour * 60 + t.minute
    return "open" if 570 <= m < 575 else "regular" if 575 <= m < 960 else "extended"


def triggers(s: pd.Series, limit: float, window: int) -> list:
    """(time, move %) of every trigger of one stock, one per burst"""
    out = []
    for _d, x in s.groupby(s.index.date):
        x = x.resample("1min").last().ffill(limit=5); r = (x / x.shift(window) - 1.0) * 100.0; hit = r[r.abs() >= limit]; last = None
        for t, v in hit.items():
            if last is None or (t - last).total_seconds() >= QUIET * 60: out.append((t, float(v))); last = t
    return out


def _items() -> pd.DataFrame:
    rows = []
    if LOG.exists():
        for ln in LOG.read_text().splitlines():
            try: r = json.loads(ln); rows.append(dict(ticker=str(r.get("ticker", "")), t=pd.to_datetime(r.get("published"), utc=True, errors="coerce"), title=str(r.get("title", ""))[:70]))
            except Exception: pass
    d = pd.DataFrame(rows, columns=["ticker", "t", "title"]); return d.dropna(subset=["t"])


def cmd_count():
    import time; t0 = time.time()
    print(f"Counting sharp moves on 1-minute prices of the {len(POOL)} pool stocks. Free (Yahoo): {len(POOL) * 4} small requests; the time taken is printed at the end (not measured before). Safe to stop with Ctrl+C and run again.")
    S = {}
    for sym in POOL:
        s = _get(sym)
        if len(s): S[sym] = s
        print(f"  {sym}: {len(s):,} one-minute bars" + (f", {s.index.min():%d %b} to {s.index.max():%d %b}, {len(set(s.index.date))} days" if len(s) else " -- none"))
    if not S: raise SystemExit("no minute prices: Yahoo gave none and none are stored")
    days = sorted(set(d for s in S.values() for d in set(s.index.date))); nd = len([d for d in days if pd.Timestamp(d).dayofweek < 5]) or 1; I = _items()
    L = ["# Sharp moves within minutes: how many questions the Gemini detector GM-1 would send", "", f"Made {pd.Timestamp.now(tz='Asia/Taipei'):%Y-%m-%d %H:%M} Taipei. Registered in TRACK 3.158 before the first run. {len(S)} pool stocks, {nd} weekdays of 1-minute prices "
         f"({days[0]} to {days[-1]}; Yahoo, regular and extended hours). A trigger = the price is the limit or more above or below the price of the window earlier; after a trigger the stock is quiet for {QUIET} minutes. "
         "'A month' = the count per weekday times 21. The founder's setting (19 Dec) is 2% within 5 minutes.", "",
         "| limit % | window, minutes | triggers, regular session after 09:35 | first 5 minutes after the open | before and after the session | all, a month | regular session only, a month |", "|---|---|---|---|---|---|---|"]
    keep = {}
    for lim in LIMITS:
        for w in WINDOWS:
            T = [(sym, t, v) for sym, s in S.items() for t, v in triggers(s, lim, w)]; c = {"regular": 0, "open": 0, "extended": 0}
            for _sym, t, _v in T: c[_part(t)] += 1
            keep[(lim, w)] = T; star = " (founder)" if (lim, w) == MAIN else ""
            L.append(f"| {lim:g}{star} | {w} | {c['regular']} | {c['open']} | {c['extended']} | {len(T) / nd * 21:,.0f} | {c['regular'] / nd * 21:,.0f} |")
    T = sorted(keep[MAIN], key=lambda x: x[1]); ask = 0; rowsL = []
    for sym, t, v in T:
        tu = t.tz_convert("UTC"); near = I[(I.ticker == sym) & (I.t <= tu) & (I.t >= tu - pd.Timedelta(minutes=60))]; had = len(near) > 0; ask += not had
        rowsL.append(f"| {t:%Y-%m-%d %H:%M} | {sym} | {v:+.1f} | {_part(t)} | {'yes: ' + near.iloc[-1].title if had else 'no -> a question to Gemini'} |")
    per_month = ask / nd * 21; cost = max(0.0, per_month - FREE) / 1000.0 * PRICE
    L += ["", f"## The founder's setting, every trigger ({MAIN[0]:g}% within {MAIN[1]} minutes): {len(T)} in {nd} weekdays", "",
          f"A question goes to Gemini only when the listener holds no item of that company published in the 60 minutes before. Questions: {ask} of {len(T)} triggers, about {per_month:,.0f} a month. "
          f"Google lists {FREE:,} grounded questions a month free and US${PRICE:g} per 1,000 after that: about US${cost:,.0f} a month at this rate. Only the listener's own items are compared here (not the market-wide wire).", "",
          "| time (New York) | stock | move % | part of the day | item on file in the 60 minutes before |", "|---|---|---|---|---|"] + rowsL
    DOCS.mkdir(exist_ok=True); (DOCS / "minute_moves.md").write_text("\n".join(L) + "\n")
    c = {"regular": 0, "open": 0, "extended": 0}
    for _sym, t, _v in T: c[_part(t)] += 1
    print(f"{nd} weekdays, {days[0]} to {days[-1]}. The founder's setting (2% within 5 minutes): {len(T)} triggers = {c['regular']} in the regular session after 09:35, {c['open']} in the first 5 minutes, {c['extended']} before or after the session; "
          f"with no item on file: {ask} -> about {per_month:,.0f} questions a month, about US${cost:,.0f} a month.")
    for lim, w in [(3.0, 30), (1.0, 5), (3.0, 5)]: print(f"  for comparison, {lim:g}% within {w} minutes: {len(keep[(lim, w)])} triggers")
    print(f"-> docs/minute_moves.md (took {time.time() - t0:.0f} seconds)")


def _at(x: pd.Series, t):
    y = x[:t]; return float(y.iloc[-1]) if len(y) else np.nan


def cmd_day(ticker: str, day: str, marks: str, fund: str):
    s = _get(ticker); f = _get(fund, quiet=True); d = pd.Timestamp(day).date()
    if not len(s) or d not in set(s.index.date): raise SystemExit(f"no 1-minute prices of {ticker} for {day}: Yahoo no longer has that day and it was not stored before")
    T = lambda hm: pd.Timestamp(f"{day} {hm}", tz=NY)
    def prev_close(x):
        y = x[x.index < T("09:30")]; y = y[(y.index.hour * 60 + y.index.minute) <= 960]; y = y[y.index.date < d]; return float(y.iloc[-1]) if len(y) else np.nan
    pc, pf = prev_close(s), prev_close(f) if len(f) else np.nan; cl = _at(s, T("16:00")); tot = (cl / pc - 1) * 100
    mv = lambda x, a, b: (_at(x, b) / _at(x, a) - 1) * 100 if len(x) else np.nan
    L = [f"# {ticker} by the minute on {day}", "", f"Made {pd.Timestamp.now(tz='Asia/Taipei'):%Y-%m-%d %H:%M} Taipei by `python -m src.minute_moves day` (TRACK 3.158). Yahoo 1-minute prices, New York time. Close before: {pc:.2f}; open 09:30: {_at(s, T('09:31')):.2f}; close 16:00: {cl:.2f}; "
         f"the day: {tot:+.2f}%. 'Against the fund' = the stock's move minus the move of {fund}.", "", "## The day in half hours (move since the close before)", "", f"| time | {ticker} % | {fund} % | against the fund |", "|---|---|---|---|"]
    for hm in ["08:00", "09:30", "09:35"] + [f"{h:02d}:{m:02d}" for h in range(10, 16) for m in (0, 30)] + ["16:00", "17:00", "19:00"]:
        a = (_at(s, T(hm)) / pc - 1) * 100; b = (_at(f, T(hm)) / pf - 1) * 100 if len(f) else np.nan; L.append(f"| {hm} | {a:+.2f} | {b:+.2f} | {a - b:+.2f} |")
    x = s[s.index.date == d].resample("1min").last().ffill(limit=5); r = ((x / x.shift(5) - 1) * 100).dropna(); top = []
    for t in r.abs().sort_values(ascending=False).index:
        if all(abs((t - u).total_seconds()) >= 600 for u in top): top.append(t)
        if len(top) == 10: break
    L += ["", "## The ten largest moves within 5 minutes (ten minutes apart at least)", "", "| the 5 minutes ending | move % | part of the day |", "|---|---|---|"] + [f"| {t:%H:%M} | {r[t]:+.2f} | {_part(t)} |" for t in sorted(top)]
    tr = triggers(s[s.index.date == d], *MAIN); L += ["", f"Triggers at the founder's setting ({MAIN[0]:g}% within {MAIN[1]} minutes) that day: {len(tr)}" + (": " + ", ".join(f"{t:%H:%M} ({v:+.1f}%)" for t, v in tr) if tr else "") + "."]
    out = []
    for mk in [m for m in (marks or "").split(";") if "=" in m]:
        hm, lab = mk.split("=", 1); hm = hm.strip(); t = T(hm); before = (_at(s, t) / pc - 1) * 100
        L += ["", f"## Mark {hm}: {lab.strip()}", "", f"In place at {hm}: {before:+.2f}% of the day's {tot:+.2f}% ({before / tot * 100 if tot else float('nan'):.0f}% of the day's move). The 30 minutes before: {mv(s, t - pd.Timedelta(minutes=30), t):+.2f}%.", "",
              f"| after the mark | {ticker} % | against the fund |", "|---|---|---|"]
        for k in (5, 15, 30, 60):
            a = mv(s, t, t + pd.Timedelta(minutes=k)); b = mv(f, t, t + pd.Timedelta(minutes=k)); L.append(f"| {k} minutes | {a:+.2f} | {a - b:+.2f} |")
        a = mv(s, t, T("16:00")); b = mv(f, t, T("16:00")); L.append(f"| to the close | {a:+.2f} | {a - b:+.2f} |"); out.append(f"  mark {hm} ({lab.strip()[:40]}): {before:+.2f}% of the day's {tot:+.2f}% was in place; 30 minutes after: {mv(s, t, t + pd.Timedelta(minutes=30)):+.2f}%; to the close: {a:+.2f}%")
    DOCS.mkdir(exist_ok=True); p = DOCS / f"minute_day_{ticker}_{day}.md"; p.write_text("\n".join(L) + "\n")
    print(f"{ticker} on {day}: close before {pc:.2f}, close {cl:.2f}, {tot:+.2f}%. Largest 5-minute moves: " + ", ".join(f"{t:%H:%M} {r[t]:+.1f}%" for t in sorted(top, key=lambda u: -abs(r[u]))[:5]) + f". Triggers at 2% within 5 minutes: {len(tr)}.")
    for o in out: print(o)
    print(f"-> {p}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["count", "day"]); ap.add_argument("--ticker", default="NVDA"); ap.add_argument("--day", default=""); ap.add_argument("--marks", default=""); ap.add_argument("--fund", default="SMH")
    a = ap.parse_args()
    if a.cmd == "count": cmd_count()
    else:
        if not a.day: raise SystemExit("give the day: --day 2026-12-17")
        cmd_day(a.ticker, a.day, a.marks, a.fund)
