# Source register — every place the engine listens, and every place the founder has asked for

**Why this file exists (founder, 20 Nov 2026):** "I am very sure I have mentioned a lot of the sources previously and these should have been recorded
somewhere … so that I avoid mentioning the list to add many times." Checked on 20 Nov: SemiAnalysis and Hunterbrook were NOT written in any project
file before today (the files held only the data-source list in `SPEC_GRID.md` §3 and the 'provisional source pool' idea of the blind-spot monitor).
From now on every source named by the founder is written here the day it is named, with its status.

**Rules.** (1) A source is scored only on items published AFTER its admission date; an item that made the founder add the source is not credited to
it. (2) Company and official sources are primary. A THIRD PARTY (research firm, or an investor that publishes and may hold a position, such as a short
seller) is admitted as its own class: every item is labelled "third-party report, claims unverified", scored by its own reader, never pooled with
company news, and has no trading rule until one is tested. (3) Anonymous posts and unsourced rumours are not admitted. (4) Never Wikipedia.

## Live listener (`src/news_listener.py`)

| class | source | route | admitted | status |
|---|---|---|---|---|
| company | NVIDIA newsroom | company feed | 15 Nov 2026 | live |
| company | AMD investor page | company feed | 15 Nov 2026 | live |
| company | Meta investor page | company feed | 15 Nov 2026 | live |
| company | SK Hynix newsroom | company feed | 15 Nov 2026 | live |
| wire | PR Newswire (all releases; earnings) | wire feed | 15 Nov 2026 | live (carries Meta, Oracle, Broadcom, Microsoft) |
| regulator | SEC filings of all fourteen companies | SEC filing list | 15 Nov 2026 | live; the backup for every company, minutes later |
| central bank | Federal Reserve monetary-policy press releases | Fed feed | 15 Nov 2026 | live |
| third party | **Hunterbrook** (publishes investigations and may trade on them) | publisher feed (candidate addresses; `once` shows which answers) | **20 Nov 2026** | added; first item to be seen live |
| third party | **SemiAnalysis** (semiconductor and AI research) | publisher feed (candidates) | **20 Nov 2026** | added; paid articles are scored from the public part only |
| third party | **Grizzly Research** (publishes short reports; may hold a short position) | publisher feed | **21 Nov 2026** | live as ALERTS (no rule); admitted after SR-1 (TRACK 3.85) |
| third party | **Blue Orca** (short and some long reports; may hold a position) | publisher feed | **21 Nov 2026** | live as ALERTS (no rule) |
| third party | **Fuzzy Panda** (publishes short reports; may hold a short position) | publisher feed | **21 Nov 2026** | live as ALERTS (no rule) |
| wire | Business Wire (Intel, Amazon, CrowdStrike, SanDisk) | refuses scripts | — | not reachable live; SEC route used |
| wire | GlobeNewswire (NVIDIA, AMD, Micron) | refuses scripts | — | not reachable live; company feeds / SEC route used |

## Asked for by the founder, not yet connected

| source | asked | note |
|---|---|---|
| Other funds and research houses that publish reports on the listed companies ("famous capital companies such as Hunterbrook") | 20 Nov 2026 | name each one here when the founder names it; each needs a feed that answers |
| Anthropic and OpenAI (companies) | 12 Nov 2026 | to join the company list once listed |
| Media reports of company events before the company files | 15 Nov 2026 (raised by the test's limits) | no free, timed, primary route found |

## Research data sources (not news): see `SPEC_GRID.md` §3.

## Trading costs and single-stock funds (22 Nov 2026)
| source | what it is used for | status |
|---|---|---|
| The founder's broker, fee board 'US shares, ordinary orders' (screenshots, 22 Nov 2026) | the real fees in `src/real_cost.py` | primary (the founder's own account) |
| Direxion, 'Single Stock ETFs List' (direxion.com/uploads/Single-Stock-ETFs-List.pdf) | which stocks have a 2x long or a 1x inverse fund | issuer's own list; each fund also checked against prices |
| GraniteShares, product guide (graniteshares.com) | 2x long and 2x short single-stock funds | issuer's own list; checked against prices |
| REX Shares, 'T-REX leveraged ETFs' (rexshares.com/t-rex-leveraged-etfs) | 2x long and 2x inverse single-stock funds | issuer's own list; checked against prices |
| Tradr (TSLQ, NVDS) | two more inverse funds | named from memory, claims unverified; used only if the price check agrees |
| Yahoo Finance daily prices with splits (free) | real share prices of each day, the funds' prices | secondary data vendor, free |
| TrendForce press centre, Semiconductors (trendforce.com/presscenter/news/Semiconductors; feed trendforce.com/feed/Semiconductors.html) | research releases on memory, foundry, servers | third party, claims unverified; date only, no time of day; free |
| Reuters, 'AI credit default swap spreads widen on unease over cash flow' (24 Nov 2026); Investing.com, 'U.S. chip stocks extend losses premarket as AI spending concerns resurface' (25 Nov 2026) | the event behind test LI-1 | news reports, headlines read; single-name credit default swap spreads themselves are sold data and not held |
| Federal Reserve Bank of Cleveland, Inflation Nowcasting (clevelandfed.org/indicators-and-data/inflation-nowcasting) | checked as a daily stand-in for core PCE (TRACK 3.119) -- NOT used | primary; page read 25 Nov 2026: no data file, and the core PCE figure changes only when new CPI or PCE data arrive |
| FRED: T5YIE, T10YIE, T5YIFR (market-based expected inflation), PCEPILFE (core PCE price index, Bureau of Economic Analysis) | test LI-1b, daily stand-ins for core PCE (TRACK 3.119) | primary, free; breakevens follow the CPI, not the PCE |
| NYSE Group, 'NYSE Group Announces 2026, 2027 and 2028 Holiday and Early Closings Calendar' (Intercontinental Exchange press release, ir.theice.com) | market holidays and 13:00 closes in the daily check of the sell-off rules (TRACK 3.121) | primary; read 25 Nov 2026 |
| Forte and Pena (2009), 'Credit spreads: An empirical analysis on the informational content of stocks, bonds, and CDS', Journal of Banking & Finance 33 | which market moves first: shares, CDS or bonds (TRACK 3.123) | peer-reviewed; read 26 Nov 2026 (copy at e-archivo.uc3m.es) |
| FINRA, Fixed Income Data User Agreement (finra.org/finra-data/fixed-income/user-agreement); FINRA API, Specific Terms for Fixed Income Data (developer.finra.org) | what may be done with FINRA's bond data (TRACK 3.123): website = personal, non-commercial, no robots; API = non-commercial personal or professional use, FINRA named, no extra fee | primary; read 26 Nov 2026 |
| market reports of 25 Nov 2026: The Motley Fool, InvestorPlace, FinScans, Finexus (market wraps) | reasons given for the recovery of 25 Nov (TRACK 3.123) | secondary, claims unverified; none gives a cause at 11:00 New York time |
| market-wide headlines (collected live from 26 Nov 2026): Federal Reserve Board feeds (press, speeches, testimony), TreasuryDirect auction results, White House (presidential actions; briefings and statements), Federal Register public-inspection list, USTR press releases, SEC press releases, BEA releases, EIA press | `data_provenance/live/market_wire.jsonl`; test MW-1 (TRACK 3.125-3.126) | primary; US federal government works |
| Regulation SBSR public CDS trade data (DTCC Data Repository; ICE Trade Vault) -- described by Clarus Financial Technology (clarusft.com) | a possible free, automatic source of single-company CDS spreads (TRACK 3.126) | the description is secondary, claims unverified; the data itself would be primary; terms of use NOT yet read; probe only |
| DTCC Data Repository public file of credit security-based swaps (pddata.dtcc.com, 'SEC cumulative credits', daily) | single-company CDS trades with the company, the time and the size; tests CDS-1 (TRACK 3.127) | primary, published under SEC Regulation SBSR (17 CFR 242.900(tt): 'on a non-fee basis'); terms for re-use NOT yet read -- own testing only, not uploaded, not on the page |
| SEC EDGAR submissions: debt filings (forms 424B2, 424B3, 424B5, FWP; 8-K item 2.03) of 17 large technology companies | test DN-1, new debt of the AI spenders against shares (TRACK 3.137); `data_provenance/debt_news/filings.csv` | primary, public domain |
| US Treasury: list of past auctions of notes and bonds (TreasuryDirect web service; Fiscal Data 'Treasury Securities Auctions Data') | test MW-1, first kind (TRACK 3.143); `data_provenance/market_wire/auctions.csv` | primary, US federal government work |
| GDELT Project: news index (DOC 2.0 API), https://www.gdeltproject.org/ | the missed-news detector `src/missed_news.py` (TRACK 3.145) -> `docs/MISSED_NEWS.md`; headlines belong to their publishers | index of third-party press; free for commercial use with credit (terms read 28 Nov 2026); times are when GDELT saw the article; claims unverified |
| OpenTimestamps (https://opentimestamps.org) and its Python client | the seal of the forward records, `src/forward_seal.py` (TRACK 3.157) | open standard; free calendar servers; proof anchored in the Bitcoin block chain |
| Micron: results release, deck and prepared remarks of 17 Dec 2026 (SEC 8-K exhibit 99.1; investors.micron.com) | the read-across example, TRACK 3.157 | primary, company |
| NVIDIA: Form 10-Q filed 9 Dec 2026 (sec.gov) | TRACK 3.157 | primary, SEC filing |
| Oracle: second-quarter fiscal 2027 results, 14 Dec 2026 (investor.oracle.com) | TRACK 3.157 | primary, company |
| CNBC and Yahoo Finance, 10 Dec 2026, on Nscale; several market sites of 17 and 18 Dec on NVIDIA's rise; articles on the rental model citing Bernstein | the missed stories of TRACK 3.157 | press; claims unverified |
| Google: Gemini API pricing page (ai.google.dev/gemini-api/docs/pricing), read 19 Dec 2026 | the cost of detector GM-1, TRACK 3.157 | primary, vendor price list; may change |
| Brav and Lehavy, 'An Empirical Analysis of Analysts' Target Prices', Journal of Finance 58(5), 2003 | test TP-1, TRACK 3.157 | peer-reviewed; abstract read |
| CFA Institute, GIPS Standards for Verifiers (gipsstandards.org) | what institutions use to check a record, TRACK 3.158 | primary, standard setter; the verifier's requirements read |
| Regulation (EU) No 910/2014 (eIDAS), Article 41(2): the legal effect of a qualified electronic time stamp | what a time-stamp proves, TRACK 3.158 | primary, law; the article's text read (eidas.pt) |
| AIMA, 'Casting the Net: How Hedge Funds are Using Alternative Data' | how buyers of data check a seller, TRACK 3.158 | industry association report; part read |
| GitHub Docs, 'GitHub Actions billing' (docs.github.com), read 19 Dec 2026 | the option to run the daily block on GitHub's machines, TRACK 3.158 | primary, vendor documentation; may change |
| Bloomberg, 'Nvidia Proposes New Revenue-Sharing Terms to Cloud Providers', 17 Dec 2026 18:40 UTC (exclusive); Investing.com's relay of 13:51 New York | the rental terms and test PR-2, TRACK 3.158 | press, people familiar; claims unverified; headline and first lines read |
| algotrader.ch, 'How to Check a Verified Track Record' (5 Nov 2026); sempersignum.com on the steps of a data buyer's evaluation; mosaiccpa.com and fintegrity.com on GIPS verification | TRACK 3.158 | third parties, vendors' own pages; claims unverified |
| Google, 'Grounding with Google Search' (ai.google.dev/gemini-api/docs/generate-content/google-search) and the Gemini price list (aistudio.google.com/docs/pricing), read 22 Dec 2026 | the Gemini watcher and its cost, TRACK 3.159 | primary, vendor documentation; may change |
| CNBC, 21 Dec 2026, 'House passes AI export control bills, sending them to Trump ...'; Yahoo News and Quartz, 22 Dec 2026 | S. 6088 and the fall before the open of 22 Dec, TRACK 3.159 | press; Congress's own record not read |
| Market sites of 22 Dec 2026 on OpenAI's chip-design model (cmelitegroup.com and others) and on Anthropic's Nasdaq listing (Yahoo Finance, GazeWire) | TRACK 3.159 | third parties; claims unverified; OpenAI's own post not read |
| Users' reports on Google's developer forum (discuss.ai.google.dev) that the free 5,000 searches were not applied to their bill | the worst-case cost of the watcher, TRACK 3.159 | users' reports; claims unverified |
| ABC News, 21 Dec 2026, 'House unanimously passes chip export control package after Nvidia chip-smuggling hearings' | how the passed text of S. 6088 differs from the defence bill's text, TRACK 3.160 | press; Congress's own record not read |
| Nasdaq.com and Yahoo Finance, 22 Dec 2026 (NVIDIA's close of 134.93; S&P Global's cut of its credit rating); GuruFocus, 22 Dec (OpenAI's model and hardware cost) | the session of 22 Dec, TRACK 3.160 | press and third parties; claims unverified |
| investingLive (press file on the laptop), 21 Dec 2026 09:44 New York, 'OpenAI's Skydive is sparking a re-think on AI demand' | the one item the engine held on the OpenAI story, seen 1,410 minutes late, TRACK 3.160 | press headline; article not read |
| Google, 'Billing' (ai.google.dev/gemini-api/docs/billing) and 'Google AI plans' (aistudio.google.com/docs/google-ai-plans), read 23 Dec 2026 | no automatic stop at the free searches; the spend cap; the billing cycle from the 1st, TRACK 3.161 | primary, vendor documentation; may change |
| The 10,000 most common English words from Google's count of web text (github.com/first20hours/google-10000-english) and the most frequent words of film and television subtitles (github.com/hermitdave/FrequencyWords, 2018, English) | the dictionary of ordinary words of the key-word pool, TRACK 3.161 | public word-frequency lists; fetched to an ignored folder, not uploaded |
| Google, the Gemini API's price list (aistudio.google.com/docs/pricing), read 24 Dec 2026 | the search tool by model and plan: 'Not available' on the free plan for 3.5 and 3.1 Flash-Lite; 5,000 free search requests a month on the paid plan; 500 requests a day free for 2.5 Flash-Lite, TRACK 3.165 | primary, vendor documentation; may change |
| Google, 'Billing' page of the Gemini API, copy stored 2 Nov 2026, read again 24 Dec 2026 | how a project moves to the paid plan; the minimum prepayment; credits expire after 12 months; error 402 at a balance of zero, TRACK 3.165 | primary, vendor documentation; a stored copy, may have changed |
| Google AI Developers Forum (discuss.ai.google.dev), threads on error 429 with the search tool, read 24 Dec 2026 | users' reports and staff answers: the search tool is refused on the free plan for models 3 and newer; a key may belong to an unpaid project; one report of a refusal on 2.5 Flash-Lite, TRACK 3.165 | vendor forum; users' reports, claims unverified |
| Google for Developers blog, 'Gemini API and Google AI Studio now offer Grounding with Google Search' (developers.googleblog.com), and a staff answer on the Google AI Developers Forum, read 26 Dec 2026 | the search tool can be tried free on the AI Studio website, under 'Tools', and is switched on there by default: the ground of the quiz by hand, TRACK 3.166 | primary, vendor; the blog post is of 2024, may have changed |
| The Next Web, Al Jazeera and International Business Times, 10 Dec 2026 (NVIDIA's 8-K of 9 Dec: Huang's salary of US$1); Business Wire as carried by Finviz, 17 Dec 2026 09:05 New York (Micron and Wolfspeed, US$600 million); 24/7 Wall St and Emergent citing Bloomberg, 21 and 22 Dec 2026 (technology companies hiring energy traders) | the check of the stories Gemini listed outside the quiz's key, TRACK 3.167 | press and one company release; claims unverified |
| Google, the Gemini API's price list, read again 26 Dec 2026 (gemini-4-carbon, gemini-4-neon, gemini-3.1-pro-preview; gemini-3.8-flash and 3.6-flash double in price on 1 Jan 2027) | the models above the flash family and their token prices; the cost quoted for the next quiz run, TRACK 3.168 | primary, vendor documentation; may change |
| Google, 'Grounding with Google Search' (ai.google.dev/gemini-api/docs/google-search), stored copy of 2 Nov 2026, read 26 Dec 2026 | the model itself decides whether to search and no setting forces a search; each search query is billed; another shape of request and answer than the watcher uses, TRACK 3.168 | primary, vendor documentation; a stored copy, may have changed |
| FinanceFeeds, 'Nvidia Just Lost Its AA Credit Rating. But 93% of the Stock's Drop Came Before the Downgrade' (financefeeds.com), read 27 Dec 2026 | the first headline of S&P's cut of NVIDIA at about 12:05 New York on 22 Dec 2026, with the share's price minute by minute; the ground for correcting the quiz's key, TRACK 3.169 | press; one source for the minute, claims unverified |
| Anthropic, 'Pricing' and 'Claude Sonnet 5' model page (platform.claude.com/docs), read 28 Dec 2026 | Claude Sonnet 5 at US$2 and US$10 per million tokens in and out; reliable knowledge to January 2026: the cost and the blindness of the headline readings, TRACK 3.171 | primary, vendor documentation; may change |
| GDELT Project: news index (DOC 2.0 API), https://www.gdeltproject.org/ -- second use | the free press route `src/press_index.py` (TRACK 3.173): the lateness check, the watcher of Window 4 (`data_provenance/press_index/stories.jsonl`), the press of the past sessions; headlines belong to their publishers | index of third-party press; free for commercial use with credit (terms read 28 Nov 2026); its times are the minute it saw an article, in steps of 15 minutes; claims unverified |
| apiserpent.com, 'GDELT vs a Google News API', and jentic.com's page on the GDELT DOC 2.0 API, read 29 Dec 2026 | that the index's search service refuses fast questions for everyone ('one every 5 seconds'), not only on the founder's connection, TRACK 3.174 | third parties; claims unverified |
| GDELT Project: Article List, one plain file a minute (data.gdeltproject.org/gdeltv3/gal), announced 6 Dec 2021 on blog.gdeltproject.org, read 29 Dec 2026 | the free press route on the files, `src/press_index.py` watch and history (TRACK 3.175); probed 29 Dec (TRACK 3.174); headlines belong to their publishers | list of third-party press; free for commercial use with credit (the project's terms, read 28 Nov 2026); the file's minute is when the project saw an article; claims unverified |
