"""press_break.py -- test PR-1 (TRACK 3.153): at which minute did prices break on a press-only story, and how many minutes later did each source carry it?

A newspaper's own story has no official time we can read. But the market marks it: the minute prices break is the minute the story reached traders.
This file finds that minute and sets the known times of other sources beside it.

  FIXED before the first run:
  * the BREAK MINUTE = the start of the largest fall over 5 minutes of the Nasdaq-100 future (most-traded contract, 1-minute prices) inside the window given.
    The future trades almost round the clock, so it shows a story that comes out after the stock market has closed.
  * shown beside it: the same for the S&P 500 future, and for five watched stocks on the Nasdaq exchange (04:00 to 20:00 New York only), each with its own largest 5-minute fall;
    and the future's path every 30 minutes, so the reader can see whether the fall was one break or a slow slide.
  * every source time given with --source is printed as minutes after the break. Those times come from the sources' own stamps or from the news index (15-minute steps) and are stated as such.

    python -m src.press_break run --name openai_revenue --start "2026-12-03 15:00" --end "2026-12-04 09:30" --max-usd 1 \\
        --source "Bloomberg relay (its own stamp)=2026-12-03 23:12" --source "Business Times Singapore (first seen by the news index)=2026-12-04 01:30" --source "Investor's Business Daily (first seen by the news index)=2026-12-04 06:00"
"""
from __future__ import annotations
import argparse, warnings
from pathlib import Path
import pandas as pd

NY = "America/New_York"; FUT = {"Nasdaq-100 future": "NQ.v.0", "S&P 500 future": "ES.v.0"}; STOCKS = ["NVDA", "ORCL", "AMD", "AVGO", "MU"]; WIN = 5; DOCS = Path("docs"); DIR = Path("data_provenance/intraday")


def _get(c, kw, out, what, max_usd):
    if out.exists(): print(f"  {what}: already on disk ({out}); nothing downloaded, nothing charged"); return pd.read_parquet(out), 0.0
    usd = float(c.metadata.get_cost(**kw)); print(f"  {what}: Databento quotes US${usd:.2f}; limit US${max_usd:.2f}")
    if usd > max_usd: raise SystemExit("quoted price above the limit -- nothing downloaded")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); df = c.timeseries.get_range(**kw).to_df()
    out.parent.mkdir(parents=True, exist_ok=True); df.to_parquet(out); return df, usd


def _series(df, sym) -> pd.Series:
    g = df[df["symbol"] == sym] if "symbol" in df.columns else df
    s = pd.Series(g["close"].to_numpy(dtype=float), index=pd.to_datetime(g.index, utc=True).tz_convert(NY)).sort_index(); return s[~s.index.duplicated()]


def break_minute(s: pd.Series):
    """-> (start minute of the largest fall over WIN minutes, the fall in %, the price path). Minutes with no trade carry the last price forward, for at most 30 minutes."""
    if len(s) < WIN + 2: return None, float("nan")
    r = s.resample("1min").last().ffill(limit=30); ch = (r.shift(-WIN) / r - 1) * 100; ch = ch.dropna()
    if not len(ch): return None, float("nan")
    t = ch.idxmin(); return t, float(ch.min())


def cmd_run(name: str, start: str, end: str, max_usd: float, sources: list):
    from src.intraday_fetch import _client
    a = pd.Timestamp(start, tz=NY); b = pd.Timestamp(end, tz=NY); c = _client(); spent = 0.0; u = lambda t: t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M")
    print(f"PR-1, {name}: 1-minute prices from {a:%Y-%m-%d %H:%M} to {b:%Y-%m-%d %H:%M} New York. Each download is quoted first; nothing is bought above the limit.")
    r = c.metadata.get_dataset_range(dataset="GLBX.MDP3"); e = pd.Timestamp(str(r.get("end", r.get("end_date", "")))); e = e.tz_convert("UTC") if e.tzinfo else e.tz_localize("UTC")
    if e < b.tz_convert("UTC"): raise SystemExit(f"Databento does not have the end of this window yet: its futures data ends {e.tz_convert(NY):%Y-%m-%d %H:%M} New York. Nothing downloaded. Try again later.")
    F, x = _get(c, dict(dataset="GLBX.MDP3", symbols=list(FUT.values()), stype_in="continuous", schema="ohlcv-1m", start=u(a), end=u(b)), DIR / f"press_{name}_fut.parquet", "two futures", max_usd); spent += x
    try: S, x = _get(c, dict(dataset="XNAS.ITCH", symbols=STOCKS, schema="ohlcv-1m", start=u(a), end=u(b)), DIR / f"press_{name}_eq.parquet", "five stocks", max_usd - spent); spent += x
    except SystemExit: raise
    except Exception as ex: S = None; print(f"  five stocks: not downloaded ({type(ex).__name__}: {str(ex)[:80]}); the futures are enough for the break minute")
    L = [f"# Test PR-1, {name}: the minute prices broke, and how late each source was", "", f"Fixed in TRACK 3.153 before running. Window {a:%Y-%m-%d %H:%M} to {b:%Y-%m-%d %H:%M} New York. The break minute is the start of the largest fall over {WIN} minutes of the Nasdaq-100 future. "
         "Prices: Databento, 1-minute closes (licensed, not uploaded).", "", "| market | largest 5-minute fall starts (New York) | size of that fall | whole window, start to end |", "|---|---|---|---|"]
    t0 = None; nq = None
    for nm, sym in FUT.items():
        s = _series(F, sym); t, d = break_minute(s)
        if t is None: print(f"  {nm}: no prices"); continue
        whole = (s.iloc[-1] / s.iloc[0] - 1) * 100; L.append(f"| {nm} | {t:%Y-%m-%d %H:%M} | {d:+.2f}% | {whole:+.2f}% |"); print(f"  {nm}: largest {WIN}-minute fall starts {t:%d %b %H:%M} New York, {d:+.2f}%; whole window {whole:+.2f}%")
        if nm.startswith("Nasdaq"): t0, nq = t, s
    if S is not None:
        for sym in STOCKS:
            s = _series(S, sym); t, d = break_minute(s)
            if t is None: continue
            whole = (s.iloc[-1] / s.iloc[0] - 1) * 100; L.append(f"| {sym} (Nasdaq exchange, 04:00-20:00 only) | {t:%Y-%m-%d %H:%M} | {d:+.2f}% | {whole:+.2f}% |"); print(f"  {sym}: largest {WIN}-minute fall starts {t:%d %b %H:%M} New York, {d:+.2f}%; whole window {whole:+.2f}%")
    if t0 is None: print("no break minute: the Nasdaq-100 future has no prices in the window"); return
    L += ["", f"**BREAK MINUTE: {t0:%Y-%m-%d %H:%M} New York.**", "", "## The Nasdaq-100 future every 30 minutes (from the start of the window)", "", "| New York time | move from the start |", "|---|---|"]
    r = nq.resample("30min", label="right", closed="right").last().dropna(); path = []
    for t, v in r.items(): L.append(f"| {t:%d %b %H:%M} | {(v / nq.iloc[0] - 1) * 100:+.2f}% |"); path.append(f"{t:%H:%M} {(v / nq.iloc[0] - 1) * 100:+.2f}%")
    print("  Nasdaq-100 future every 30 minutes: " + " | ".join(path))
    before = (nq[nq.index <= t0].iloc[-1] / nq.iloc[0] - 1) * 100 if (nq.index <= t0).any() else float("nan")
    L += ["", f"Move of the future from the start of the window to the break minute: {before:+.2f}%. If this is already a large fall, the story was leaking or the fall was a slide, and the 'break minute' marks only its steepest part."]
    print(f"BREAK MINUTE: {t0:%Y-%m-%d %H:%M} New York (the future had moved {before:+.2f}% from the start of the window before it)")
    if sources:
        L += ["", "## How late each source was", "", "| source (and where its time comes from) | its time (New York) | minutes after the break |", "|---|---|---|"]
        for sx in sources:
            try: label, when = sx.rsplit("=", 1); w = pd.Timestamp(when.strip(), tz=NY)
            except Exception: print(f"  (source not understood: {sx})"); continue
            m = (w - t0).total_seconds() / 60; L.append(f"| {label.strip()} | {w:%Y-%m-%d %H:%M} | {m:+.0f} |"); print(f"    {m:+.0f} minutes after the break | {label.strip()} | {w:%d %b %H:%M} New York")
    L += ["", "What this cannot say: the break minute is the market's reaction, which can come a minute or two after the story appeared, or before it if the story leaked. Times from the news index are in steps of 15 minutes and are the minute the index saw the page, not the minute it was published."]
    DOCS.mkdir(exist_ok=True); (DOCS / f"press_break_{name}.md").write_text("\n".join(L) + "\n"); print(f"charged now: about US${spent:.2f}. -> docs/press_break_{name}.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.add_argument("--name", required=True); ap.add_argument("--start", required=True); ap.add_argument("--end", required=True); ap.add_argument("--max-usd", type=float, default=1.0); ap.add_argument("--source", action="append", default=[]); a = ap.parse_args()
    cmd_run(a.name, a.start, a.end, a.max_usd, a.source)
