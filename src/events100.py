"""events100.py -- ET-2: the announcement test widened from 12 companies to about 100 large US companies (founder, 21 Nov: 'widen, yes').

Why: ET-1 (docs/ai_event_types.md) had too few events per type -- 'guidance update' had 16. The same reader on the 8-K event filings of the S&P 100
companies gives several times more. What can and cannot be tested: minute prices for these companies are NOT on disk and paid data is banned, so the
price side is free DAILY open and close prices. The SEC's acceptance stamp is a real clock time, so a filing can be placed before the open, during the
session or after the close, and the pieces a user could trade at the open or the close can be separated from what was gone already. The first minutes
after a filing (where ET-1's near miss sat) cannot be tested this way.

    python -m src.events100 universe     # the company list -> processed/universe100.csv (the index fund's own holdings file; a fixed list if that is refused)
    python -m src.events100 filings      # each company's 8-K event filings since May 2018, with the SEC's time. Counts only. Free.
    python -m src.events100 texts        # download the text of each filing (and its press release). Free; long; can be stopped and run again.
    python -m src.events100 cost         # what the reading would cost, counted on the texts. Nothing is read.
    python -m src.events100 score --max-usd 20 [--press-only]     # Claude reads (reader ai-event-v2, the same prompt as ET-1, without a results baseline)
The price test is registered in TRACK before it is added. The twelve US companies of the founder's list are left out here: they are ET-1."""
from __future__ import annotations
from datetime import datetime, timezone
from collections import Counter
import argparse, csv, io, json, os, re, time, urllib.request
from pathlib import Path
import pandas as pd
import src.ai_earnings as A

PROC = Path("processed"); ROOT = Path("data_provenance/events100"); TXT = ROOT / "docs"; READS = ROOT / "reads"; SINCE = "2018-05-01"
OEF = "https://www.ishares.com/us/products/239723/ishares-sp-100-etf/1467271812596.ajax?fileType=csv&fileName=OEF_holdings&dataType=fund"
FIXED = ("AAPL ABBV ABT ACN ADBE AIG AMD AMGN AMT AMZN AVGO AXP BA BAC BK BKNG BLK BMY BRK-B C CAT CHTR CL CMCSA COF COP COST CRM CSCO CVS CVX DE DHR DIS DUK EMR FDX GD GE GILD GM GOOG GS HD HON IBM INTC INTU ISRG JNJ JPM KO LIN LLY LMT "
         "LOW MA MCD MDLZ MDT MET META MMM MO MRK MS MSFT NEE NFLX NKE NOW NVDA ORCL PEP PFE PG PLTR PM PYPL QCOM RTX SBUX SCHW SO SPG T TGT TMO TMUS TSLA TXN UBER UNH UNP UPS USB V VZ WFC WMT XOM").split()
ET1 = set(A.LIST) | {"GOOGL", "FB"}      # already tested in ET-1 with a results baseline


def cmd_universe():
    src = "fixed list written by Claude from the S&P 100's membership as it knew it in mid-2026 (the index fund's holdings file could not be read)"; ticks = list(FIXED)
    try:
        raw = urllib.request.urlopen(urllib.request.Request(OEF, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf-8-sig", "ignore"); i = raw.find("Ticker,")
        rows = list(csv.DictReader(io.StringIO(raw[i:]))) if i != -1 else []; got = [r["Ticker"].strip().upper().replace(".", "-").replace("BRKB", "BRK-B") for r in rows if r.get("Asset Class", "").strip() == "Equity" and re.fullmatch(r"[A-Za-z.\-]{1,6}", r.get("Ticker", "").strip() or "")]
        if len(got) >= 90: ticks = sorted(set(got)); src = f"iShares S&P 100 ETF holdings file, read {pd.Timestamp.now():%Y-%m-%d}"; extra = sorted(set(ticks) - set(FIXED)); gone = sorted(set(FIXED) - set(ticks)); print(f"  holdings file read: {len(ticks)} equities. Not on Claude's fixed list: {extra or 'none'}. On the fixed list but not in the file: {gone or 'none'}.")
        else: print(f"  the holdings file answered but gave {len(got)} equities -- the fixed list is used")
    except Exception as e: print(f"  the holdings file could not be read ({type(e).__name__}) -- the fixed list is used")
    FS = A._sec(); cmap = json.loads(FS.get(FS.TICKERS)); look = {v["ticker"].upper(): (str(v["cik_str"]).zfill(10), v.get("title", "")) for v in cmap.values()}; rows = []; miss = []
    for t in ticks:
        if t in ("GOOGL",): continue
        if t in look: rows.append(dict(ticker=t, cik=look[t][0], name=look[t][1], in_et1=t in ET1))
        else: miss.append(t)
    U = pd.DataFrame(rows); PROC.mkdir(exist_ok=True); U.to_csv(PROC / "universe100.csv", index=False); ROOT.mkdir(parents=True, exist_ok=True); U.to_csv(ROOT / "universe100.csv", index=False)
    print(f"{len(U)} companies ({int((~U.in_et1).sum())} new, {int(U.in_et1.sum())} already in ET-1). Source: {src}. Not found in the SEC's ticker file: {miss or 'none'}. NOTE: this is TODAY's list applied to past years -- companies that shrank or disappeared since 2018 are missing. -> processed/universe100.csv")
    (PROC / "universe100_source.txt").write_text(src + "\n")


def cmd_filings(since: str):
    if not os.environ.get("SEC_CONTACT"): raise SystemExit("SEC_CONTACT is not set")
    FS = A._sec(); U = pd.read_csv(PROC / "universe100.csv", dtype=str); U = U[U.in_et1 != "True"]; rows = []; bad = []
    for r in U.itertuples():
        try: F, _ = A._all_filings(FS, r.cik)
        except Exception as e: bad.append(r.ticker); print(f"  {r.ticker}: filing list FAILED ({type(e).__name__})"); continue
        F = F[F["filing_date"] >= since]; items = F["items"].fillna(""); k = F[(F.form.str.upper() == "8-K") & ~items.str.contains("2.02", regex=False) & items.apply(lambda x: any(i.strip() in A.KEEP_ITEMS for i in x.split(",")))]
        rows += [dict(ticker=r.ticker, cik=r.cik, form=x.form, items=x.items, filing_date=x.filing_date, accepted_raw=x.accepted_raw, accession=x.accession, primary=x.primary) for x in k.itertuples()]; time.sleep(0.15)
    M = pd.DataFrame(rows); M["accepted_ny"] = A._ny(M["accepted_raw"]); M = M.sort_values(["ticker", "accepted_ny"]); M.to_csv(PROC / "events100_filings.csv", index=False); ROOT.mkdir(parents=True, exist_ok=True); M.to_csv(ROOT / "filings.csv", index=False)      # the second copy is the one that is pushed (processed/ is not)
    it = pd.Series([i.strip() for x in M["items"].astype(str) for i in x.split(",") if i.strip() in A.KEEP_ITEMS]).value_counts(); hm = M.accepted_ny.dt.hour * 60 + M.accepted_ny.dt.minute; wk = M.accepted_ny.dt.dayofweek >= 5
    print(f"{len(M)} event filings (8-K without results) of {M.ticker.nunique()} companies since {since}" + (f"; failed: {bad}" if bad else "") + ". Per year: " + ", ".join(f"{y} {n}" for y, n in M.groupby(M.accepted_ny.dt.year).size().items()))
    print("By item: " + "; ".join(f"{A.KEEP_ITEMS[k_]} {v}" for k_, v in it.items()))
    print(f"When the SEC accepted them (New York): before the open {int((~wk & (hm < 570)).sum())}, during the session {int((~wk & (hm >= 570) & (hm < 960)).sum())}, after the close {int((~wk & (hm >= 960)).sum())}, weekend {int(wk.sum())}. No text was downloaded and no price was used. -> processed/events100_filings.csv")


def cmd_texts(limit: int | None):
    if not os.environ.get("SEC_CONTACT"): raise SystemExit("SEC_CONTACT is not set")
    FS = A._sec(); TXT.mkdir(parents=True, exist_ok=True); M = pd.read_csv(PROC / "events100_filings.csv", dtype=str); n_new = n_short = n_fail = 0; t0 = time.time(); meta = ROOT / "texts.csv"
    done = {r["accession"]: r for r in csv.DictReader(meta.open())} if meta.exists() else {}; todo = [r for r in M.itertuples() if r.accession not in done]; todo = todo if limit is None else todo[:limit]
    print(f"{len(M)} filings; {len(done)} texts already on disk; {len(todo)} to download now (about {len(todo) * 0.6 / 60:.0f} minutes). It can be stopped with Ctrl-C and run again: it continues where it stopped.")
    with meta.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["accession", "ticker", "words", "press", "file"])
        if not done: w.writeheader()
        for k, r in enumerate(todo, 1):
            accn = r.accession.replace("-", ""); f = TXT / f"{r.ticker}_{accn}.txt"; press = 0; body = ""
            try:
                body = FS.clean(FS.get(FS.ARCH.format(cik=str(int(r.cik)), acc=accn, doc=r.primary))) if isinstance(r.primary, str) and r.primary else ""; time.sleep(0.12)
                names = [i.get("name", "") for i in json.loads(FS.get(f"https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/{accn}/index.json"))["directory"]["item"]]; time.sleep(0.12)
                for nme in [x for x in names if x != r.primary and x.lower().endswith((".htm", ".html", ".txt")) and re.search(r"ex-?_?99|press|release|exhibit99|ex99", x.lower())][:2]:
                    try: body += "\n\n[EXHIBIT]\n" + FS.clean(FS.get(FS.ARCH.format(cik=str(int(r.cik)), acc=accn, doc=nme))); press = 1
                    except Exception: pass
                    time.sleep(0.12)
            except KeyboardInterrupt: raise
            except Exception: n_fail += 1; continue
            words = len(body.split())
            if words < 80: n_short += 1; w.writerow(dict(accession=r.accession, ticker=r.ticker, words=words, press=press, file="")); continue
            f.write_text(f"[{r.ticker} {r.form} items: {r.items or 'n/a'}]\n\n{body}"); w.writerow(dict(accession=r.accession, ticker=r.ticker, words=words, press=press, file=str(f))); n_new += 1
            if k % 250 == 0: fh.flush(); print(f"  {k} of {len(todo)} ({(time.time() - t0) / 60:.0f} min)")
    print(f"done: {n_new} texts downloaded now, {n_short} too short to read, {n_fail} failed (run again to retry). No cost. -> {TXT}")


def _rows(press_only=False):
    M = pd.read_csv(PROC / "events100_filings.csv", parse_dates=["accepted_ny"], dtype={"accession": str}); X = pd.read_csv(ROOT / "texts.csv", dtype={"accession": str}); X = X[X.file.notna() & (X.file != "")]
    D = M.merge(X[["accession", "words", "press", "file"]], on="accession"); return D[D.press.astype(int) == 1] if press_only else D


def cmd_cost():
    for lab, po in (("ALL event filings with a text", False), ("only those that carry a press release", True)):
        D = _rows(po); todo = [r for r in D.itertuples() if not (READS / f"{Path(r.file).stem}__{A.PV2}.json").exists()]
        tin = sum(len(A._release_body(r.file, A.CHARS2)) / A._TOK + 1100 for r in todo); lo = tin / 1e6 * A.IN_RATE + len(todo) * A.OUT2 / 1e6 * A.OUT_RATE; hi = tin / 1e6 * A.IN_RATE + len(todo) * 2 * A.OUT2 / 1e6 * A.OUT_RATE
        print(f"  {lab}: {len(D)} filings, {len(todo)} still to read: between about US${lo:.2f} and US${hi:.2f} (the lower figure uses the answer length measured on ET-1's events; the upper doubles it).")
    print("Nothing was read.")


def cmd_score(max_usd: float, press_only: bool, workers: int = 1):
    """1 Jan 2027: several filings can be read at the same time (--workers), because the founder's credit ran out that day; a request that is refused for speed is tried again up to 8 times"""
    from src.news_events2 import _client
    import threading
    from concurrent.futures import ThreadPoolExecutor
    _client(); from anthropic import Anthropic
    client = Anthropic(max_retries=8); A.READS = READS; READS.mkdir(parents=True, exist_ok=True); D = _rows(press_only).sort_values("accepted_ny", ascending=False); st = dict(tin=0, tout=0, n=0, bad=0, stop=False); lock = threading.Lock(); cost = lambda: st["tin"] / 1e6 * A.IN_RATE + st["tout"] / 1e6 * A.OUT_RATE
    todo = [r for r in D.itertuples() if not (READS / f"{Path(r.file).stem}__{A.PV2}.json").exists()]; print(f"ET-2 reading: {len(D):,} filings{' with a press release' if press_only else ''}, {len(D) - len(todo):,} read, {len(todo):,} to read; {workers} at a time; limit US${max_usd:.2f}. Safe to stop with Ctrl+C and to run again.", flush=True)
    def one(r):
        if st["stop"]: return
        stem = Path(r.file).stem
        try: d, a, b = A._ask2(client, A.SYS2, f"BASELINE: No scored results release is on file before this event.\n\nEVENT ({r.ticker}, filed {str(r.accepted_ny)[:16]} New York; 8-K items {r.items}):\n{A._release_body(r.file, A.CHARS2)}", stem, A.PV2)
        except SystemExit: st["stop"] = True; return
        with lock:
            st["tin"] += a; st["tout"] += b; st["bad" if d is None else "n"] += 1
            if d is not None and st["n"] % 100 == 0: print(f"  {st['n']:,} of {len(todo):,} read, about US${cost():.2f} (that leads to US${cost() / st['n'] * len(todo):.0f} for all)", flush=True)
            if cost() >= max_usd and not st["stop"]: st["stop"] = True; print(f"  cap US${max_usd:.2f} reached after {st['n']} filings; run again to continue", flush=True)
    try:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex: list(ex.map(one, todo))
    except KeyboardInterrupt: st["stop"] = True; print("  stopped by you; what was read is kept", flush=True)
    n = st["n"]; bad = st["bad"]
    left = sum(1 for r in D.itertuples() if not (READS / f"{Path(r.file).stem}__{A.PV2}.json").exists()); rows = []
    for r in _rows(False).itertuples():
        f = READS / f"{Path(r.file).stem}__{A.PV2}.json"
        if f.exists(): d = json.loads(f.read_text()); rows.append(dict(ticker=r.ticker, accepted_ny=r.accepted_ny, accession=r.accession, items=r.items, press=r.press, **{k: d.get(k) for k in ("event_type", "material", "fcf_outlook", "uncertainty", "own_stock", "market")}))
    if rows: S = pd.DataFrame(rows); S.to_csv(PROC / "events100_scores.csv", index=False); S.to_csv(ROOT / "scores.csv", index=False); m = pd.to_numeric(S.material, errors="coerce"); print(f"scores on file: {len(S)}; material 0.2 or more: {int((m >= 0.2).sum())}; by type (material 0.2+): " + ", ".join(f"{k} {v}" for k, v in S[m >= 0.2].event_type.value_counts().items()))
    print(f"done: {n} read now, {bad} failed now, {left} still unread, about US${cost():.2f} -> processed/events100_scores.csv")


# ================================================================ ET-2: the price test on free daily prices (TRACK 3.182)
TDOC = Path("docs/events100_test.md"); TVERDICT = ROOT / "test_verdict.jsonl"; HORIZONS = (1, 2, 3, 5); T_MAT = 0.2; T_OWN = 0.2; T_MIN = 100; T_MIN_SIDE = 30; T_SEED = 20270102


def _place(t, idx):
    """where a filing's SEC time (New York) falls, and the first price a user can trade at: before the open -> that session's open; during the session -> that session's close;
    after the close, or on a day without trading -> the next session's open. Returns (position of that session, 'open' or 'close', the words) or None"""
    i = int(idx.searchsorted(t.normalize())); m = t.hour * 60 + t.minute
    if i >= len(idx): return None
    if idx[i] != t.normalize(): return i, "open", "after the close"
    if m < 570: return i, "open", "before the open"
    if m < 960: return i, "close", "during the session"
    return (i + 1, "open", "after the close") if i + 1 < len(idx) else None


def _flip(x) -> float:
    """is the average above 0 by more than luck: each value's sign is tossed 2,000 times; the share of tosses whose average is as large or larger"""
    import numpy as np
    x = np.asarray(x, dtype=float)
    if len(x) < 2: return float("nan")
    rng = np.random.RandomState(T_SEED); obs = x.mean(); return float(np.mean([(x * rng.choice([-1.0, 1.0], len(x))).mean() >= obs - 1e-12 for _ in range(2000)]))


def cmd_test():
    """ET-2, THE PRICE TEST. Each filing is traded at the first price a user can get after the SEC's time stamp, in the direction the reader gave for the company's own share, and held one session (also 2, 3, 5).
    Free daily opens and closes (the cache of the sell-off study); the market is SPY over the same stretch. Rules fixed in TRACK 3.182 before the first run"""
    import numpy as np
    from src import selloff_study as SS, real_cost as RC
    S = pd.read_csv(ROOT / "scores.csv"); PXD = SS._px(); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    if "SPY" not in PXD: raise SystemExit("The daily prices are not on this computer. Run first (free):  python -m src.selloff_study prices")
    spy = PXD["SPY"]; S["t"] = pd.to_datetime(S.accepted_ny); rows = []; nopx = set(); late = 0
    for r in S.itertuples():
        p = PXD.get(r.ticker)
        if p is None: nopx.add(r.ticker); continue
        pl = _place(r.t, p.index)
        if pl is None or pl[0] < 1 or pl[0] + max(HORIZONS) >= len(p.index): late += 1; continue
        i, side, where = pl; d0 = p.index[i]
        if d0 not in spy.index or p.index[i - 1] not in spy.index: continue
        pin = float(p.open.iloc[i] if side == "open" else p.close.iloc[i]); sin = float(spy.open.loc[d0] if side == "open" else spy.close.loc[d0]); out = {}
        for h in HORIZONS:
            k = i + h - 1 if side == "open" else i + h; dk = p.index[k]
            if dk in spy.index: out[h] = (float(p.close.iloc[k]), (float(p.close.iloc[k]) / pin - 1.0) * 1e4, (float(spy.close.loc[dk]) / sin - 1.0) * 1e4)
        gap = ((pin / float(p.close.iloc[i - 1]) - 1.0) - (sin / float(spy.close.loc[p.index[i - 1]]) - 1.0)) * 1e4 if side == "open" else float("nan")
        rows.append(dict(tk=r.ticker, day=str(d0)[:10], year=int(d0.year), where=where, press=int(r.press), type=str(r.event_type), mat=float(r.material), own=float(r.own_stock), pin=pin, out=out, gap=gap))
    def cell(h=1, own=T_OWN, mat=T_MAT, side=0, press=1, where=None, typ=None):
        """one trade a company and entry session: the sum of the reader's directions for that company's filings there"""
        G = {}
        for r in rows:
            if (press is not None and r["press"] != press) or r["mat"] < mat or abs(r["own"]) < own or (where and r["where"] != where) or (typ and r["type"] != typ) or h not in r["out"]: continue
            G.setdefault((r["tk"], r["day"]), []).append(r)
        T = []
        for (tk, day), g in sorted(G.items()):
            dr = int(np.sign(sum(x["own"] for x in g)))
            if dr == 0 or (side and dr != side): continue
            pout, ret, mk = g[0]["out"][h]; pin = g[0]["pin"]; size = RC.ACCOUNT if dr > 0 else RC.ACCOUNT / 2; fee, amt = RC.round_trip(pin, pout, size, short=(dr < 0))
            if amt <= 0: continue
            cbp = (fee + 2 * RC.SPREAD_BP["stock"] / 1e4 * amt) / amt * 1e4; T.append(dict(year=g[0]["year"], alone=dr * ret - cbp, abn=dr * (ret - mk), cbp=cbp))
        if not T: return dict(n=0)
        a = np.array([t["abn"] - t["cbp"] for t in T]); y = np.array([t["year"] for t in T]); e = a[y <= 2022]; l = a[y >= 2023]
        return dict(n=len(T), alone=float(np.mean([t["alone"] for t in T])), mkt=float(a.mean()), chance=_flip([t["abn"] for t in T]), early=float(e.mean()) if len(e) else float("nan"), late=float(l.mean()) if len(l) else float("nan"), won=float(100.0 * (a > 0).mean()))
    f = lambda c, k, fmt="+.1f": (format(c[k], fmt) if c.get("n") and c[k] == c[k] else "")
    old = None
    try: old = json.loads(TVERDICT.read_text().splitlines()[0])
    except Exception: pass
    P(f"ET-2, THE PRICE TEST ON DAILY PRICES, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC" + (f" (first read on {old.get('at', '?')}; this is a repeat run)" if old else " (first reading)") + f". Filings read: {len(S):,} ({int((S.press == 1).sum()):,} with a press release, all of them; {int((S.press == 0).sum()):,} without, the newest). With prices: {len(rows):,}" + (f"; no daily prices for {', '.join(sorted(nopx))}" if nopx else "") + (f"; {late} too close to the end of the price file" if late else "") + ".")
    P(f"A trade: the reader's direction for the company's own share (its number 'own_stock' at {T_OWN} or beyond, either way) on a filing it rated material at {T_MAT} or more; in at the first price after the SEC's time (the open, or the close for a filing during the session); long US$70,000, short US$35,000; after fees and spread. 'against the market' = less SPY over the same stretch. bp = hundredths of a percent.")
    M = {sd: cell(side=sd) for sd in (0, 1, -1)}
    P(""); P("1. THE MAIN CELL: filings with a press release, held one session"); P("| trades | number | average after cost, the share alone, bp | against the market, after cost, bp | years to 2022 | years from 2023 | won | reached by a coin toss on the direction |"); P("|---|---|---|---|---|---|---|---|")
    for sd, nm in ((0, "both sides (MAIN)"), (1, "UP only (the reader expects the share to rise)"), (-1, "DOWN only (it expects a fall)")): c = M[sd]; P(f"| {nm} | {c['n']} | {f(c, 'alone')} | {f(c, 'mkt')} | {f(c, 'early')} | {f(c, 'late')} | {f(c, 'won', '.0f')}% | {f(c, 'chance', '.1%')} |")
    P(""); P("2. OTHER VALUES (shown; they decide nothing). Each cell: trades, bp against the market after cost, by a coin toss."); cc = lambda c: f"{c['n']}, {f(c, 'mkt')}, {f(c, 'chance', '.1%')}" if c.get("n") else "0"
    P("| held, sessions | both sides | UP only | DOWN only |"); P("|---|---|---|---|")
    for h in HORIZONS: P(f"| {h}{' (MAIN)' if h == 1 else ''} | " + " | ".join(cc(cell(h=h, side=sd)) for sd in (0, 1, -1)) + " |")
    P("| the SEC's time | both sides | UP only | DOWN only |"); P("|---|---|---|---|")
    for w in ("before the open", "during the session", "after the close"): P(f"| {w} | " + " | ".join(cc(cell(where=w, side=sd)) for sd in (0, 1, -1)) + " |")
    P("| the reader's direction at or beyond | material 0 or more | material 0.2 or more | material 0.4 or more |"); P("|---|---|---|---|")
    for o in (0.1, 0.2, 0.3, 0.5): P(f"| {o} | " + " | ".join(cc(cell(own=o, mat=m)) for m in (0.0, 0.2, 0.4)) + " |")
    P(f"| filings WITHOUT a press release (the newest {int((S.press == 0).sum()):,}), the MAIN values | " + " | ".join(cc(cell(press=0, side=sd)) for sd in (0, 1, -1)) + " |")
    types = [t for t, n in Counter(r["type"] for r in rows if r["press"] == 1).most_common() if cell(typ=t).get("n", 0) >= T_MIN_SIDE]; bar = 0.05 / max(len(types), 1); TY = {}
    P(""); P(f"3. BY KIND OF ANNOUNCEMENT (the reader's kind; {T_MIN_SIDE} trades or more; {len(types)} kinds, so a kind passes under {bar:.2%})"); P("| kind | trades | against the market, after cost, bp | years to 2022 | from 2023 | by a coin toss | passes |"); P("|---|---|---|---|---|---|---|")
    for t in types:
        c = cell(typ=t); ok = bool(c["mkt"] > 0 and c["chance"] < bar and c["early"] > 0 and c["late"] > 0); TY[t] = dict(n=c["n"], mkt=c["mkt"], chance=c["chance"], yes=ok); P(f"| {t} | {c['n']} | {f(c, 'mkt')} | {f(c, 'early')} | {f(c, 'late')} | {f(c, 'chance', '.1%')} | {'YES' if ok else 'no'} |")
    g = [(np.sign(r["own"]) * r["gap"]) for r in rows if r["press"] == 1 and r["mat"] >= T_MAT and abs(r["own"]) >= T_OWN and r["gap"] == r["gap"]]; gone = dict(n=len(g), mean=float(np.mean(g)) if g else float("nan"), way=float(100.0 * np.mean(np.array(g) > 0)) if g else float("nan"), chance=_flip(g))
    P(""); P(f"4. WHAT WAS GONE BEFORE A USER COULD TRADE. Filings before the open or after the close ({gone['n']}): the move from the close before to the open at which the trade goes in, against the market, in the reader's direction: {gone['mean']:+.1f} bp on average; it went the reader's way on {gone['way']:.0f}%; by a coin toss {gone['chance']:.1%}. The move inside the session of a filing made during the session cannot be seen on daily prices.")
    b = M[0]; ok1 = bool(b.get("n", 0) >= T_MIN and b["alone"] > 0 and b["mkt"] > 0 and b["chance"] < 0.05 and b["early"] > 0 and b["late"] > 0); side_ok = {sd: bool(M[sd].get("n", 0) >= T_MIN_SIDE and M[sd]["mkt"] > 0 and M[sd]["chance"] < 0.05) for sd in (1, -1)}; yes = [t for t, v in TY.items() if v["yes"]]
    P(""); P("THE ANSWERS, by the rules fixed before the run (TRACK 3.182):")
    P(f"  1. Trading every material announcement in the reader's direction: {'PAYS' if ok1 else 'DOES NOT PAY'} ({b.get('n', 0)} trades; {f(b, 'alone')} bp the share alone, {f(b, 'mkt')} bp against the market, after cost; a coin toss does as well in {f(b, 'chance', '.1%')}; needed: {T_MIN} trades, above 0 both ways, under 5%, above 0 in both halves of the years).")
    P(f"  2. UP only: {'GAINS' if side_ok[1] else 'DOES NOT GAIN'} against the market ({M[1].get('n', 0)} trades, {f(M[1], 'mkt')} bp, {f(M[1], 'chance', '.1%')}). DOWN only: {'GAINS' if side_ok[-1] else 'DOES NOT GAIN'} ({M[-1].get('n', 0)} trades, {f(M[-1], 'mkt')} bp, {f(M[-1], 'chance', '.1%')}). Needed: {T_MIN_SIDE} trades, above 0, under 5%.")
    P(f"  3. Kinds of announcement that pass alone: {', '.join(yes) if yes else 'NONE'}.")
    P(f"  4. The reader's direction {'WAS' if gone['n'] >= T_MIN_SIDE and gone['mean'] > 0 and gone['chance'] < 0.05 else 'WAS NOT'} right on the move that is gone before the open ({gone['mean']:+.1f} bp, {gone['chance']:.1%}).")
    P("Limits: daily opens and closes only, so the first minutes after a filing are not tested; today's list of large companies applied to past years; prices adjusted for dividends and splits, so the fee per share is approximate; on the few half days a filing after 13:00 is treated as inside the session; the reader had no results baseline for these companies (3.91).")
    TDOC.parent.mkdir(exist_ok=True); TDOC.write_text("# ET-2: company announcements of about 100 large US companies, the price test\n\nFixed in TRACK 3.182 before its run.\n\n" + "\n".join(("\n" if x.startswith("| ") and i and not L[i - 1].startswith("|") else "") + x for i, x in enumerate(L)) + "\n", encoding="utf-8")
    if old is None: TVERDICT.write_text(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), filings=len(rows), main=M[0], up=M[1], down=M[-1], types=TY, gone=gone, pays=ok1, up_gains=side_ok[1], down_gains=side_ok[-1], kinds=yes)) + "\n")
    print(f"-> {TDOC}" + ("" if old else f", {TVERDICT} (the first reading, kept)"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["universe", "filings", "texts", "cost", "score", "test"]); ap.add_argument("--since", default=SINCE); ap.add_argument("--limit", type=int); ap.add_argument("--max-usd", type=float, default=20.0); ap.add_argument("--press-only", action="store_true"); ap.add_argument("--workers", type=int, default=1); a = ap.parse_args()
    {"universe": cmd_universe, "filings": lambda: cmd_filings(a.since), "texts": lambda: cmd_texts(a.limit), "cost": cmd_cost, "score": lambda: cmd_score(a.max_usd, a.press_only, a.workers), "test": cmd_test}[a.cmd]()
