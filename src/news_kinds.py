"""news_kinds.py -- THE KINDS OF NEWS (the founder's build of 1 Jan 2027).
Three parts. TEACHER: Claude reads a headline once and gives it one of 13 kinds (nine of them 'fundamental': they change how the company operates or
what it pays), a direction, a size and its sureness. STUDENT: a small neural network on this computer learns to give the same kind from the words of the
headline, so that every new headline is sorted free and at once (built next; it needs the teacher's labels first). JUDGE: the price tests say which
kinds move a share. This file holds the TEACHER today.
What is read: every distinct English headline that names a watched company, from the files of the press index on this computer
(data_provenance/press_index/raw). The first headlines of the stories come first; the rest in a fixed random order, so that a run stopped at its limit
has read a fair sample. What is kept: data_provenance/gemini/kind_reads.jsonl -- one row a headline with the company, a fingerprint of the headline
(not its text: the headlines belong to their publishers and stay on this computer), the kind, direction, size, sureness. Safe to stop and run again.
    python -m src.news_kinds plan                               # free: how many headlines wait, and the estimate
    python -m src.news_kinds read --max-usd 12 --workers 6      # PAID (Anthropic credit): the teacher's reading; stops by itself at the limit
    python -m src.news_kinds read --second --max-usd 2          # PAID: the first headlines of the stories read a second time (how often the teacher agrees with itself)
    python -m src.news_kinds read --model claude-sonnet-5-5 --max-usd 4   # PAID: the stories' first headlines read by ANOTHER model (the exam for 'upgrade by test')
    python -m src.news_kinds status                             # free: what is on file, by kind -> docs/news_kinds.md
    python -m src.news_kinds train                              # free: THE STUDENT. A small network learns the teacher's sorting; its exam -> docs/news_student.md
1 Jan 2027, 20:30: the first run cost 0.35 cent a headline, ten times the estimate, and kept 3,460 of 18,925 headlines asked. Cause: this model THINKS before it
answers unless told not to, the thinking is paid as output and counts toward the length limit of an answer, and the limit was 1,200 tokens, so most answers were
cut off after a few lines. Now: thinking is switched off where the model accepts it (it does for claude-sonnet-5), the run says which way it reads, counts the
answers that were cut off, and STOPS BY ITSELF when fewer than 70% of the headlines asked come back usable.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, random, re, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

RAW = Path("data_provenance/press_index/raw"); HIST = Path("data_provenance/press_index/history_stories.jsonl"); OUT = Path("data_provenance/gemini/kind_reads.jsonl"); OUT2 = Path("data_provenance/gemini/kind_reads_second.jsonl"); OUT3 = Path("data_provenance/gemini/kind_reads_exam.jsonl"); DOC = Path("docs/news_kinds.md")
MODEL = "claude-sonnet-5"; PRICE = (2.0, 10.0)
PRICES = {"claude-sonnet-5": (2.0, 10.0), "claude-sonnet-5-5": (5.0, 25.0), "claude-haiku-5-5": (2.0, 10.0)}      # US$ a million tokens in and out. Only the first row is the table used since 28 Dec; the other two are ASSUMED and set high on purpose, so that a limit stops early rather than late
PROMPT_V = "kinds-v3-2027-01-01"; BATCH = 25; SEED = 20270101      # US$ a million tokens in and out, the table of the readings of 28 Dec to 1 Jan
KINDS = {      # code: (name, fundamental in the founder's meaning)
    "FIN": ("financing and credit: debt, credit rating, interest cost, credit lines", True),
    "RES": ("results and guidance: earnings, sales figures, forecasts by the company", True),
    "PRD": ("products and services: a launch, a change in how something is made, sold or priced, a recall, an outage, a technical step", True),
    "CUS": ("customers, orders, contracts and partnerships", True),
    "SUP": ("supply, capacity and costs: plants, suppliers, shortages, input prices, capital spending", True),
    "LAW": ("law and regulation: a court ruling, a probe, a fine, export controls, a tax or tariff on it", True),
    "MGT": ("management, staff and governance: a change at the top, layoffs, a strike, the board", True),
    "DEAL": ("deals and capital: a purchase or sale of a business, a stake, a spin-off, a buyback, a dividend", True),
    "ECO": ("economy and sector conditions that bear on the company: interest rates, demand or prices in its market, a rival's step that changes its position", True),
    "OPN": ("opinion on the share: an analyst's rating or target price, a stock-tip article, what an investor bought or sold", False),
    "RCP": ("recap of a price move or a market wrap", False),
    "NOISE": ("noise: consumer tips, shopping deals, reviews, entertainment, how-to, a local incident, trivia", False),
    "NOT": ("not about the company: its name is only a word in the headline", False),
}
SYSTEM = ("You sort news headlines for a trader in shares. Each line gives a listed company and a headline that names it. Judge every headline ONLY from its own words; you do not know what happened afterwards. "
          "Give each headline exactly one KIND from this list:\n" + "\n".join(f"{k} = {v[0]}" for k, v in KINDS.items()) + "\n"
          "Take the kind of the main fact of the headline. An article that gives an opinion about a fact ('here is what I think', 'should you buy') is OPN. "
          "Then: DIR = the direction in which this news by itself should push the company's share during the rest of the same trading day: u (up), d (down) or n (none). "
          "SIZE = how large the effect on the company's value could be: 0 none, 1 small, 2 medium, 3 large. SURE = how sure you are of DIR, one digit 0 to 9. "
          "Answer ONLY with one line per headline, in the same order, in this exact form and nothing else:  number|KIND|DIR|SIZE|SURE   for example:  1|LAW|d|2|7")
LINE = re.compile(r"^\W*(\d+)\b.*?\b(" + "|".join(KINDS) + r")\s*\|\s*([udnUDN])\w*\s*\|\s*([0-3])\s*\|\s*(\d)", re.M)      # the asked form, and the same line with a bullet, a table bar or the headline repeated before the kind
FATAL = ("credit balance", "authentication", "invalid x-api-key", "permission", "billing", "not_found_error")


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            try: out.append(json.loads(l))
            except Exception: pass
    return out
def key(tk: str, title: str) -> str: return hashlib.sha1(f"{tk}|{title[:150]}".encode("utf-8")).hexdigest()[:16]


def items() -> tuple:
    """every distinct (company, headline) on this computer: the stories' first headlines first, then the rest in a fixed random order. Returns (list, number of story headlines)"""
    seen = set(); first = []; rest = []
    for h in _jl(HIST):
        k = key(h["tk"], h["head"])
        if k not in seen: seen.add(k); first.append((h["tk"], h["head"][:300]))
    for f in sorted(RAW.glob("files_*.jsonl")) + sorted(RAW.glob("live_*.jsonl")):
        for r in _jl(f):
            t = str(r.get("title", "")).strip(); tks = r.get("tk") or []
            for tk in ([tks] if isinstance(tks, str) else tks):
                k = key(tk, t)
                if t and k not in seen: seen.add(k); rest.append((tk, t[:300]))
    random.Random(SEED).shuffle(rest); return first + rest, len(first)


def _names() -> dict:
    try:
        from src import press_index as PI
        return {tk: (v[0] if isinstance(v, (list, tuple)) and v else str(v)) for tk, v in PI.names().items()}
    except Exception: return {}


def cmd_plan():
    I, nf = items(); done = {r["k"] for r in _jl(OUT) if r.get("p") == PROMPT_V}; todo = sum(1 for tk, t in I if key(tk, t) not in done)
    print(f"Distinct headlines that name a watched company on this computer: {len(I):,} ({nf:,} are the first headlines of stories). Read with prompt {PROMPT_V}: {len(I) - todo:,}. Waiting: {todo:,}.")
    print(f"Cost: NOT measured for this prompt. My estimate is 0.02 to 0.05 cent a headline (the answer is one short line, not a block as on 31 Dec), so US${todo * 0.0002:.0f} to US${todo * 0.0005:.0f} for all of them. The run measures the real price on its first requests and prints it with the total it leads to; it stops at the limit you give.")


def _ask(client, model, body, think_off):
    """one request. Thinking off is sent as a plain field of the request, so that it works with any version of the library"""
    kw = dict(model=model, max_tokens=700 if think_off else 6000, system=SYSTEM, messages=[{"role": "user", "content": body}])
    if think_off: kw["extra_body"] = {"thinking": {"type": "disabled"}}
    return client.messages.create(**kw)


def cmd_read(max_usd: float, workers: int, second: bool = False, model: str = MODEL):
    I, nf = items(); exam = model != MODEL; out = OUT3 if exam else OUT2 if second else OUT; price = PRICES.get(model, (5.0, 25.0)); done = {r["k"] for r in _jl(out) if r.get("p") == PROMPT_V and r.get("m", MODEL) == model}; I = I[:nf] if (second or exam) else I
    if exam: random.Random(SEED).shuffle(I)      # the exam in a fixed random order, so that a run stopped at its limit has read a fair sample of the stories
    todo = [(tk, t) for tk, t in I if key(tk, t) not in done]; NM = _names()
    what = f" BY ANOTHER MODEL ({model}; the stories' first headlines; price ASSUMED at US${price[0]:.0f} / US${price[1]:.0f} a million tokens, set high on purpose)" if exam else " (second time, the stories' first headlines)" if second else ""
    print(f"THE TEACHER'S READING{what}: {len(I):,} headlines, {len(I) - len(todo):,} read, {len(todo):,} to read. Model {model}, prompt {PROMPT_V}, {BATCH} headlines a request, {workers} requests at a time. Limit US${max_usd:.2f}; it stops by itself. Safe to stop with Ctrl+C and to run again.", flush=True)
    if not todo: return
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip(): raise SystemExit("ANTHROPIC_API_KEY is not set in this window. Type it yourself:  export ANTHROPIC_API_KEY=...   (leave that line out when you paste output). Then run the same command again.")
    from anthropic import Anthropic
    client = Anthropic(max_retries=8); lock = threading.Lock(); st = dict(usd=0.0, n=0, asked=0, req=0, bad=0, cut=0, stop=False, t0=time.time(), off=True, first=""); B = [todo[i:i + BATCH] for i in range(0, len(todo), BATCH)]; out.parent.mkdir(parents=True, exist_ok=True); f = out.open("a", encoding="utf-8")
    mk = lambda b: "\n".join(f"{j + 1}. [{NM.get(tk, tk)}, ticker {tk}] {t}" for j, (tk, t) in enumerate(b))
    def keep(b, r):
        text = "".join(x.text for x in r.content if getattr(x, "type", "") == "text"); cost = (r.usage.input_tokens * price[0] + r.usage.output_tokens * price[1]) / 1e6; got = {int(m.group(1)): m for m in LINE.finditer(text)}
        with lock:
            st["usd"] += cost; st["req"] += 1; st["asked"] += len(b); st["cut"] += getattr(r, "stop_reason", "") == "max_tokens"; st["first"] = st["first"] or text[:400]
            for j, (tk, t) in enumerate(b):
                m = got.get(j + 1)
                if m is None: continue
                f.write(json.dumps(dict(k=key(tk, t), tk=tk, kind=m.group(2), d=m.group(3).lower(), s=int(m.group(4)), c=int(m.group(5)), p=PROMPT_V, m=model, e="off" if st["off"] else "on")) + "\n"); st["n"] += 1
            f.flush()
            if st["req"] in (4, 12) or st["req"] % 40 == 0:
                per = st["usd"] / max(st["n"], 1); el = time.time() - st["t0"]; left = (len(todo) - st["n"]) * el / max(st["n"], 1) / 60
                print(f"  {st['n']:,} of {len(todo):,} headlines read ({100.0 * st['n'] / max(st['asked'], 1):.0f}% of those asked came back usable); US${st['usd']:.2f} so far = {per * 100:.3f} cent a headline, which leads to US${per * len(todo):.2f} for all; about {left:.0f} minutes left", flush=True)
            if st["req"] >= 8 and st["n"] < 0.7 * st["asked"] and not st["stop"]: st["stop"] = True; print("!" * 60 + f"\nSTOPPED BY ITSELF: only {st['n']} of {st['asked']} headlines asked came back usable ({st['cut']} answers were cut off at the length limit). US${st['usd']:.2f} spent. The first answer began:\n{st['first']}\nPaste this to Claude.\n" + "!" * 60, flush=True)
            if st["usd"] >= max_usd and not st["stop"]: st["stop"] = True; print(f"  STOPPED at the limit of US${max_usd:.2f}.", flush=True)
    def fail(e):
        s_ = f"{type(e).__name__}: {e}"
        with lock:
            st["bad"] += 1
            if any(m in s_.lower() for m in FATAL) and not st["stop"]: st["stop"] = True; print("!" * 60 + f"\nSTOPPED -- {s_[:300]}\nWhat was read is kept.\n" + "!" * 60, flush=True)
            elif st["bad"] <= 5: print(f"  a request failed ({s_[:140]}); its headlines are read at the next run", flush=True)
    # the first request decides the way of reading: thinking off if the model accepts it
    try: r = _ask(client, model, mk(B[0]), True); keep(B[0], r)
    except Exception as e:
        if any(w in f"{type(e).__name__}: {e}".lower() for w in ("400", "invalid_request", "not supported", "thinking")):
            st["off"] = False
            try: r = _ask(client, model, mk(B[0]), False); keep(B[0], r)
            except Exception as e2: fail(e2)
        else: fail(e)
    print("  " + ("Thinking is switched OFF for this reading (the model accepts it): the answer is the short lines only." if st["off"] else "This model does not accept 'thinking off': it thinks before it answers, and the thinking is paid as output. Room for it is left in each answer.") + (f" First request: {st['n']} of {len(B[0])} headlines usable, US${st['usd']:.4f}." if st["req"] else ""), flush=True)
    if st["req"] and st["n"] < 0.5 * len(B[0]) and not st["stop"]: st["stop"] = True; print("!" * 60 + f"\nSTOPPED BY ITSELF after the first request: only {st['n']} of {len(B[0])} headlines came back usable. US${st['usd']:.4f} spent. The answer began:\n{st['first']}\nPaste this to Claude.\n" + "!" * 60, flush=True)
    def one(b):
        if st["stop"]: return
        try: keep(b, _ask(client, model, mk(b), st["off"]))
        except Exception as e: fail(e)
    try:
        if st["req"] and not st["stop"]:
            with ThreadPoolExecutor(max_workers=max(1, workers)) as ex: list(ex.map(one, B[1:]))
    except KeyboardInterrupt: st["stop"] = True; print("  stopped by you; what was read is kept", flush=True)
    f.close(); print(f"{st['n']:,} headlines read in {st['req']:,} requests ({st['asked'] - st['n']:,} asked but not usable; {st['cut']} answers cut off at the length limit), US${st['usd']:.2f} by {'the ASSUMED price' if exam else 'the list price'} ({st['usd'] / max(st['n'], 1) * 100:.3f} cent a headline); {st['bad']} requests failed; {len(todo) - st['n']:,} still waiting. -> {out}", flush=True)
    if not second and not exam: cmd_status()


def cmd_status():
    R = [r for r in _jl(OUT) if r.get("p") == PROMPT_V]; L = []
    def P(x=""): print(x, flush=True); L.append(x)
    if not R: print("No reading on file yet. Run:  python -m src.news_kinds read --max-usd 12 --workers 6"); return
    c = Counter(r["kind"] for r in R); fund = sum(v for k, v in c.items() if KINDS[k][1]); n = len(R)
    P(f"THE KINDS OF NEWS, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Headlines read by the teacher (prompt {PROMPT_V}, model {MODEL}): {n:,}. Fundamental (the first nine kinds): {fund:,} = {100.0 * fund / n:.0f}%. No price is joined to any of this.")
    P(""); P("| kind | what it is | fundamental | headlines | share | read as up | down | none | size 2 or 3 |"); P("|---|---|---|---|---|---|---|---|---|")
    for k, (nm, fu) in KINDS.items():
        X = [r for r in R if r["kind"] == k]; P(f"| {k} | {nm} | {'yes' if fu else 'no'} | {len(X):,} | {100.0 * len(X) / n:.1f}% | {sum(r['d'] == 'u' for r in X):,} | {sum(r['d'] == 'd' for r in X):,} | {sum(r['d'] == 'n' for r in X):,} | {sum(r['s'] >= 2 for r in X):,} |")
    by = Counter(r["tk"] for r in R); bf = Counter(r["tk"] for r in R if KINDS[r["kind"]][1]); P(""); P("Fundamental of all, by company: " + ", ".join(f"{tk} {bf[tk]:,} of {v:,}" for tk, v in by.most_common()) + ".")
    on = sum(1 for r in R if r.get("e", "on") == "on"); P(""); P(f"Read with thinking on (the first run of 1 Jan): {on:,}; with thinking off: {n - on:,}.")
    M1 = {r["k"]: r for r in R}; agree = lambda X: (100.0 * sum(a["kind"] == b["kind"] for a, b in X) / len(X), 100.0 * sum(KINDS[a["kind"]][1] == KINDS[b["kind"]][1] for a, b in X) / len(X), 100.0 * sum(a["d"] == b["d"] for a, b in X) / len(X))
    E = [r for r in _jl(OUT3) if r.get("p") == PROMPT_V]
    for mo in sorted({r["m"] for r in E}):
        X = [(M1[r["k"]], r) for r in E if r["m"] == mo and r["k"] in M1]
        if X: g = agree(X); P(f"The exam, {mo} against the teacher ({MODEL}) on {len(X):,} of the stories' first headlines: the same kind on {g[0]:.1f}%, the same fundamental-or-not on {g[1]:.1f}%, the same direction on {g[2]:.1f}%. Which of the two is RIGHT is decided by the price tests, not by this.")
    S2 = _jl(OUT2); X = [(M1[r["k"]], r) for r in S2 if r.get("p") == PROMPT_V and r["k"] in M1 and r.get("e", "on") != M1[r["k"]].get("e", "on")]
    if X: g = agree(X); P(f"Thinking on against thinking off, the same model, {len(X):,} headlines: the same kind on {g[0]:.1f}%, the same fundamental-or-not on {g[1]:.1f}%, the same direction on {g[2]:.1f}%.")
    S = {r["k"]: r for r in S2 if r.get("p") == PROMPT_V and r.get("e", "on") == M1.get(r["k"], {}).get("e", "on")}; both = [(r, S[r["k"]]) for r in R if r["k"] in S]
    if both: P(""); P(f"Read twice the same way: {len(both):,} headlines. The teacher gave the same kind both times on {100.0 * sum(a['kind'] == b['kind'] for a, b in both) / len(both):.1f}%, the same fundamental-or-not on {100.0 * sum(KINDS[a['kind']][1] == KINDS[b['kind']][1] for a, b in both) / len(both):.1f}%, the same direction on {100.0 * sum(a['d'] == b['d'] for a, b in both) / len(both):.1f}%. No student can be asked to agree with the teacher more often than the teacher agrees with itself.")
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("# The kinds of news: the teacher's reading\n\nFixed in TRACK 3.178. The headlines themselves stay on the founder's computer; this record holds a fingerprint of each with its kind.\n\n" + "\n".join(L) + "\n", encoding="utf-8"); print(f"-> {DOC}")


# ================================================================ THE STUDENT: a small neural network that learns the teacher's sorting (free, on this computer)
STUDENT = Path("processed/news_student.joblib"); SDOC = Path("docs/news_student.md"); SEXAM = Path("data_provenance/gemini/student_exam.jsonl"); EXAM_SHARE = 0.2


def items_days() -> dict:
    """fingerprint -> (company, headline, the first day the headline is on file). The headlines are read from this computer only"""
    D = {}
    def put(tk, t, day):
        k = key(tk, t); old = D.get(k)
        if old is None or (day and day < old[2]): D[k] = (tk, t[:300], day)
    for f in sorted(RAW.glob("files_*.jsonl")) + sorted(RAW.glob("live_*.jsonl")):
        day = f.stem.split("_", 1)[1]
        for r in _jl(f):
            t = str(r.get("title", "")).strip(); tks = r.get("tk") or []
            for tk in ([tks] if isinstance(tks, str) else tks):
                if t: put(tk, t, day)
    for h in _jl(HIST):
        if key(h["tk"], h["head"]) not in D: put(h["tk"], h["head"], h.get("day", ""))
    return D


def cmd_train():
    """THE STUDENT. x = one number for each word and pair of words of the headline (how typical the word is of this headline, 'TF-IDF'); h = max(0, W1 * x + b1), 64 numbers;
    z = W2 * h + b2, one number a kind; the chance of kind k = exp(z_k) / sum of exp(z_j); the kind with the highest chance is taken. Training sets W1, b1, W2, b2 so that
    the chances fit the teacher's labels. THE EXAM: the headlines first seen on the LAST fifth of the days; the network never sees them in training. (Not a random fifth:
    the same story is printed by many sites in nearly the same words, so a random fifth would hold copies of what was learned.) Rule fixed in TRACK 3.180 before the first run"""
    import numpy as np, joblib
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.neural_network import MLPClassifier
    from sklearn.linear_model import LogisticRegression
    L = []
    def P(x=""): print(x, flush=True); L.append(x)
    D = items_days(); T = {r["k"]: r for r in _jl(OUT) if r.get("p") == PROMPT_V}; rows = [(k, *D[k], T[k]) for k in T if k in D and D[k][2]]
    if len(rows) < 500: raise SystemExit(f"Only {len(rows)} labelled headlines could be joined to their text on this computer (the teacher's record holds {len(T):,}). The headlines are in data_provenance/press_index/raw; run this on the computer that downloaded them.")
    days = sorted({r[3] for r in rows}); cut = days[int(len(days) * (1 - EXAM_SHARE))]; tr = [r for r in rows if r[3] < cut]; te = [r for r in rows if r[3] >= cut]; text = lambda r: f"{r[1]} | {r[2]}"; fund = lambda k: KINDS[k][1]
    P(f"THE STUDENT, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Headlines with the teacher's label and their text on this computer: {len(rows):,} of {len(T):,}, first seen on {len(days)} days ({days[0]} to {days[-1]}).")
    P(f"Training: the {len(tr):,} headlines first seen before {cut}. THE EXAM: the {len(te):,} headlines first seen from {cut} on ({len([d for d in days if d >= cut])} days); the student never sees them in training.")
    t0 = time.time(); vec = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, max_features=30000, sublinear_tf=True); Xtr = vec.fit_transform([text(r) for r in tr]); Xte = vec.transform([text(r) for r in te]); print(f"   words and word pairs kept: {Xtr.shape[1]:,}. Training two networks and two plain models (a few minutes, free) ...", flush=True)
    M = {}; pred = {}
    for tg in ("kind", "d"):
        ytr = [r[4][tg] for r in tr]; net = MLPClassifier(hidden_layer_sizes=(64,), activation="relu", early_stopping=True, validation_fraction=0.1, max_iter=40, random_state=SEED).fit(Xtr, ytr); print(f"   network for the {'kind' if tg == 'kind' else 'direction'}: trained, {time.time() - t0:.0f} seconds so far", flush=True)
        base = LogisticRegression(max_iter=400, C=4.0).fit(Xtr, ytr); print(f"   plain model for the {'kind' if tg == 'kind' else 'direction'}: trained, {time.time() - t0:.0f} seconds so far", flush=True)
        M[tg] = net; pred[tg] = dict(net=list(net.predict(Xte)), plain=list(base.predict(Xte)), common=[Counter(ytr).most_common(1)[0][0]] * len(te))
    pct = lambda a, b: 100.0 * sum(x == y for x, y in zip(a, b)) / max(len(a), 1); tk_ = [r[4]["kind"] for r in te]; td_ = [r[4]["d"] for r in te]
    sc = {w: (pct(pred["kind"][w], tk_), pct([fund(x) for x in pred["kind"][w]], [fund(x) for x in tk_]), pct(pred["d"][w], td_)) for w in ("net", "plain", "common")}
    P(""); P("THE EXAM: how often the answer is the same as the teacher's, on headlines never seen in training."); P("| who answers | the same kind (13 kinds) | the same fundamental-or-not | the same direction |"); P("|---|---|---|---|")
    for w, nm in (("net", "THE STUDENT (the network)"), ("plain", "a plain model with no middle layer"), ("common", "always the most common answer (no reading at all)")): P(f"| {nm} | {sc[w][0]:.1f}% | {sc[w][1]:.1f}% | {sc[w][2]:.1f}% |")
    # the paid readers on the SAME headlines: the stories' first headlines among the exam days
    idx = {r[0]: i for i, r in enumerate(te)}; E = [r for r in _jl(OUT3) if r.get("p") == PROMPT_V]; same = {}
    for mo in sorted({r["m"] for r in E}):
        X = [(r, idx[r["k"]]) for r in E if r["m"] == mo and r["k"] in idx]
        if len(X) >= 50: same[mo] = dict(n=len(X), paid=(pct([r["kind"] for r, i in X], [tk_[i] for r, i in X]), pct([fund(r["kind"]) for r, i in X], [fund(tk_[i]) for r, i in X]), pct([r["d"] for r, i in X], [td_[i] for r, i in X])),
                                       student=(pct([pred["kind"]["net"][i] for r, i in X], [tk_[i] for r, i in X]), pct([fund(pred["kind"]["net"][i]) for r, i in X], [fund(tk_[i]) for r, i in X]), pct([pred["d"]["net"][i] for r, i in X], [td_[i] for r, i in X])))
    for mo, v in same.items(): P(f"| {mo} (paid), on the {v['n']:,} story headlines of the exam days | {v['paid'][0]:.1f}% | {v['paid'][1]:.1f}% | {v['paid'][2]:.1f}% |"); P(f"| the student on the same {v['n']:,} headlines | {v['student'][0]:.1f}% | {v['student'][1]:.1f}% | {v['student'][2]:.1f}% |")
    S2 = {r["k"]: r for r in _jl(OUT2) if r.get("p") == PROMPT_V}; X = [(T[k], S2[k]) for k in S2 if k in T and S2[k].get("e", "on") == T[k].get("e", "on")]
    if X: P(f"| the teacher read a second time ({len(X):,} headlines; the most any reader can reach) | {pct([a['kind'] for a, b in X], [b['kind'] for a, b in X]):.1f}% | {pct([fund(a['kind']) for a, b in X], [fund(b['kind']) for a, b in X]):.1f}% | {pct([a['d'] for a, b in X], [b['d'] for a, b in X]):.1f}% |")
    P(""); P("By kind, on the exam (the teacher's kind; how often the student gives the same):"); P("| kind | exam headlines | the student gives the same kind | what it gives most often otherwise |"); P("|---|---|---|---|")
    for k in KINDS:
        ii = [i for i, x in enumerate(tk_) if x == k]; oth = Counter(pred["kind"]["net"][i] for i in ii if pred["kind"]["net"][i] != k).most_common(1)
        if ii: P(f"| {k} | {len(ii):,} | {100.0 * sum(pred['kind']['net'][i] == k for i in ii) / len(ii):.0f}% | {(oth[0][0] + ' (' + str(oth[0][1]) + ')') if oth else ''} |")
    cheap = same.get("claude-haiku-5-5"); ok = bool(cheap and cheap["student"][1] >= cheap["paid"][1] and cheap["student"][0] >= cheap["paid"][0])
    P(""); P("THE RULE (TRACK 3.180): the free network may do the daily sorting when, on the same story headlines of the exam days, it agrees with the teacher at least as often as the cheap paid model (claude-haiku-5-5) does, on the kind AND on fundamental-or-not.")
    if cheap: P(f"-> {'PASSES' if ok else 'DOES NOT PASS'}: kind {cheap['student'][0]:.1f}% against {cheap['paid'][0]:.1f}%; fundamental-or-not {cheap['student'][1]:.1f}% against {cheap['paid'][1]:.1f}%." + ("" if ok else " Until it passes, Claude does the sorting (0.029 cent a headline, measured 1 Jan)."))
    else: P("-> NOT DECIDED: fewer than 50 story headlines of the exam days were read by the cheap paid model.")
    P("Limits: the student copies the teacher, so it can be no better than the teacher; five weeks of news, in which a few long stories fill much of the record; a word it has never seen tells it nothing.")
    STUDENT.parent.mkdir(exist_ok=True); joblib.dump(dict(vec=vec, kind=M["kind"], d=M["d"], prompt=PROMPT_V, cut=cut, made=datetime.now(timezone.utc).isoformat(timespec="seconds")), STUDENT, compress=3)
    SDOC.write_text("# The student: a small network that learns the teacher's sorting\n\nRule fixed in TRACK 3.180 before its first run. The headlines stay on the founder's computer; the network file too (processed/, not pushed).\n\n" + "\n".join(L) + "\n", encoding="utf-8")
    with SEXAM.open("a", encoding="utf-8") as f: f.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), prompt=PROMPT_V, train=len(tr), exam=len(te), cut=cut, student=sc["net"], plain=sc["plain"], common=sc["common"], same=same, passes=ok)) + "\n")
    print(f"-> {SDOC}, {SEXAM} (one line a training, kept), {STUDENT} (the network; on this computer only). {time.time() - t0:.0f} seconds.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["plan", "read", "status", "train"]); ap.add_argument("--max-usd", type=float, default=0.0); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--second", action="store_true"); ap.add_argument("--model", default=MODEL); a = ap.parse_args()
    if a.cmd == "plan": cmd_plan()
    elif a.cmd == "status": cmd_status()
    elif a.cmd == "train": cmd_train()
    elif a.max_usd <= 0: raise SystemExit("this step spends credit: give a limit, for example --max-usd 12")
    else: cmd_read(a.max_usd, a.workers, a.second, a.model)
