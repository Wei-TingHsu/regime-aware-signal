# Stories with and without a price jump: the listener and Gemini together

Made 27 Dec 2026 in the chat, from files in the repository (commit 1c9df91): `data_provenance/gemini/quiz_answers.jsonl` (every Gemini answer that came with a search), `data_provenance/live/events.jsonl` (the listener's log) and `docs/minute_moves.md` (every move of 2% within 5 minutes, 25 Nov to 23 Dec). No Gemini credit was used.

**What was counted.** The stock-days on which both collectors were asked: NVIDIA on 9, 10, 16, 17, 18, 21 and 22 Dec; Oracle on 14 and 15 Dec; Micron on 17 and 18 Dec (11 stock-days). These are busy days (a crisis, two results days), so the counts are the upper end, not an average day. OpenAI has no share price and is left out (19 more stories).

**Repeats.** Gemini returned 448 story lines for these days because the same questions were asked in 23 sittings; they are 93 different stories. The listener held 6 items on these days, 4 different stories (NVIDIA's 8-K and 10-Q of 9 Dec, Oracle's results, Oracle's Universal Credits); Gemini returned all 4. Every number below counts a story once.

**A jump** = the share moved 2% or more within 5 minutes, at some minute from 5 minutes before the story to 60 minutes after it (a story published when no price is made: up to 09:35 of the next session). A story with a day but no clock time is counted as without a jump only when the share had no such move on that day at all; otherwise its time is unknown.

**My reading of each story.** Touches the business = a new fact or action about results, filings, customers and orders, financing, supply, credit rating, laws and government action, investigations, management, or a rival's concrete win. Analyst = a rating, target price or fair value. Other = recaps of a price move, opinion articles, law firms' adverts, routine insider forms, marketing posts, minor updates.

| | stories | touches the business | analyst's opinion | other |
|---|---|---|---|---|
| With a price jump | 8 | 6 | 1 | 1 |
| Without a price jump | 69 | 31 | 12 | 26 |
| Time unknown on a day with a jump | 16 | 6 | 3 | 7 |
| All | 93 | 43 | 16 | 34 |

| stock | trading days | stories without a jump that touch the business | a day |
|---|---|---|---|
| NVDA | 7 | 26 | 3.7 |
| ORCL | 2 | 3 | 1.5 |
| MU | 2 | 2 | 1.0 |
| all three | 11 | 31 | 2.8 |

56 of the 93 stories were returned by gemini-4-carbon only.

## Without a price jump and touching the business

| stock | time (New York) | story | publishers named | lines |
|---|---|---|---|---|
| MU | 17 Dec 09:05 | Micron and Wolfspeed announce $600 million strategic collaboration including $200 million equity investment | Business Wire, GlobeNewswire | 6 |
| MU | 17 Dec 09:20 | Micron to invest $25 billion in Marcy, New York for advanced high-bandwidth memory packaging site | GlobeNewswire, Office of Governor Kat, Office of Oneida Count | 9 |
| NVDA | 09 Dec 17:00 | Nscale temporarily pausing construction at sprawling Monarch Compute Campus as company seeks to finalize financing for data centers | Bloomberg, Financial Times, Reuters | 6 |
| NVDA | 10 Dec 00:30 | TSMC reports November 2026 revenue jumped 63.5% year over year to NT$561.91 billion | TSMC | 1 |
| NVDA | 10 Dec 09:00 | Jensen Huang tells House Intelligence Committee Nvidia will retain ownership of overseas AI systems to stop diversion | Associated Press, Axios, Bloomberg | 17 |
| NVDA | 16 Dec 11:21 | Anthropic in talks for $17 billion financing to buy Nvidia chips, source says | Bloomberg, Bloomberg News, Reuters | 8 |
| NVDA | 16 Dec 19:15 | Trump tells Reuters he and Xi discussed AI safeguards, chip cooperation | Reuters | 2 |
| NVDA | 16 Dec 22:00 | Customer SpaceX weighs three in-house AI ASIC development paths with Taiwan design firms | DigiTimes, Reuters | 2 |
| NVDA | 17 Dec 04:31 | Nvidia's H200 is most advanced chip US will sell to China but limit will rise, Bessent says | Reuters, Stocktwits | 3 |
| NVDA | 17 Dec 04:45 | Rep. Jamie Raskin probes whether DOJ and FBI shielded Nvidia CEO in chip-smuggling case | Reuters | 2 |
| NVDA | 17 Dec 06:43 | Senate Banking Committee summons Nvidia board chair, directors and general counsel to testify publicly | Reuters, The Wall Street Journa | 2 |
| NVDA | 17 Dec 07:29 | Activist shareholders file proposals at Nvidia seeking easier director removal and lobbying disclosure | Reuters, The New York Times | 3 |
| NVDA | 17 Dec 10:53 | Commerce Secretary Howard Lutnick faces combative Senate Banking Committee questioning over Nvidia chip exports | Associated Press, Bureau of Industry and, CBS News | 24 |
| NVDA | 17 Dec 13:41 | Nvidia proposes new revenue-sharing terms to cloud providers for overseas servers | Bloomberg | 2 |
| NVDA | 20 Dec 21:00 | Nvidia supercharged Southeast Asia chip sales to customers renting AI compute to China | The Wall Street Journa | 1 |
| NVDA | 20 Dec 21:45 | Rival Huawei's Atlas 950 SuperCluster links 256,000 Ascend chips to challenge Nvidia in China | Reuters, Wired | 2 |
| NVDA | 21 Dec 04:06 | Memory supplier Samsung plans massive expansion of monthly HBM4E capacity to 160,000 wafers | The Korea Economic Dai | 1 |
| NVDA | 21 Dec 07:47 | Singapore widens Megaspeed probe over alleged Nvidia chip smuggling to three more companies | Reuters | 1 |
| NVDA | 21 Dec 08:14 | US Democratic senators urge Department of Justice to scrutinize and block Nvidia acquisition of Hugging Face | ANI, Dealroom News, European Commission | 17 |
| NVDA | 21 Dec 12:19 | China vows resolute countermeasures if US proceeds with new AI chip export curbs | China Daily, China Ministry of Comm | 2 |
| NVDA | 21 Dec 23:56 | Intel secures over two million AI chip commitments from Chinese tech giants as Nvidia pauses shipments | Reuters | 12 |
| NVDA | 22 Dec 06:00 | Jensen Huang outlines chip-leasing shift, compliance overhaul and emergency succession team in podcast interview | Associated Press, Bloomberg, CNBC | 16 |
| NVDA | 22 Dec 09:05 | SpaceX Will Pay 8.28% Interest to Rent AI Chips | The Motley Fool | 1 |
| NVDA | 22 Dec 09:10 | Nvidia and chip stocks slide as Congress passes legislation tightening artificial intelligence export controls to China | Al Jazeera, Associated Press, Axios | 66 |
| NVDA | 22 Dec 12:02 | S&P downgrades Nvidia credit rating to AA-minus with negative outlook over governance and export-control concerns | Anadolu Ajansı, CNBC, Reuters | 38 |
| NVDA | 22 Dec 16:00 | US chips made by Nvidia powered Iranian drones that attacked American forces | The New York Times | 1 |
| NVDA | day only | Singapore appoints inspector with broad statutory powers to investigate Nvidia customer Megaspeed | CBS News | 1 |
| NVDA | day only | New York Attorney General Letitia James opens investigation into Nvidia over CEO affairs and Megaspeed | The Wall Street Journa | 1 |
| ORCL | 15 Dec 14:34 | Nvidia provided Oracle's $15.7 billion vendor financing facility for data center equipment | Semafor | 1 |
| ORCL | 15 Dec 15:53 | Nvidia sweetens terms for US buyers to cushion export control blow | Semafor | 1 |
| ORCL | 15 Dec 16:10 | Form 10-Q: Oracle discloses $13.3 billion customer prepayment refunds and $15.7 billion supplier credit | SEC, SEC EDGAR | 4 |

## With a price jump

| stock | time (New York) | story | publishers named | lines |
|---|---|---|---|---|
| MU | 17 Dec 16:01 | Micron reports record fiscal first-quarter 2027 results and authorizes $36 billion increase to share repurchase program | CNBC, GlobeNewswire, Micron Technology | 24 | (touches the business)
| NVDA | 09 Dec 16:41 | Nvidia files delayed 10-Q, warning of potential material fines over Taiwan deliveries and ineffective disclosure controls | AFP, Bloomberg, Reuters | 16 | (touches the business)
| NVDA | 09 Dec 16:39 | Chief Commercial Officer Nicholas Parker files Form 4 reporting 89,977 restricted stock units awarded | Reuters, SEC EDGAR, U.S. Securities and Ex | 11 | (touches the business)
| NVDA | 09 Dec 16:15 | Broadcom beats Q4 estimates and lifts fiscal 2027 AI semiconductor revenue guidance to $125 billion | Broadcom, PR Newswire | 3 | (touches the business)
| NVDA | 09 Dec 16:42 | Erroneous Bloomberg alert stating Jensen Huang resigned triggers massive after-hours trading whipsaw | Bloomberg | 1 | (other)
| ORCL | 14 Dec 16:05 | Oracle confirms Microsoft wound down cloud GPU contract, immediately resold cluster at 12% premium | Oracle, PR Newswire, Reuters | 21 | (touches the business)
| ORCL | 14 Dec 16:13 | Oracle to refund $13.3bn to customers after US tightens AI chip export rules | Financial Times, Reuters, The Register | 3 | (touches the business)
| ORCL | 15 Dec 02:45 | BMO Capital lowers Oracle price target to $135 from $195, keeps Outperform rating | AktienCheck, FinancialJuice, Price Target | 10 | (analyst)

## Without a price jump: analysts' opinions

| stock | time (New York) | story | publishers named | lines |
|---|---|---|---|---|
| MU | 17 Dec 05:11 | Wells Fargo downgrades Micron to Equal Weight and cuts price target to $860 on peak cycle fears | TheFly, Wells Fargo | 3 |
| MU | 18 Dec 00:23 | JPMorgan lowers Micron price target to $1,075 from $1,540, citing NAND normalization while maintaining Overweight | JPMorgan, MT Newswires, Needham | 10 |
| MU | 18 Dec 05:44 | Morgan Stanley lowers Micron price target to $1,000 from $1,080 on mixed memory demand | StreetInsider, TheFly | 3 |
| MU | 18 Dec 06:26 | Bank of America lifts Micron price target to $1,100 from $950, reaffirming Buy rating | BofA Securities, TheFly | 3 |
| MU | 18 Dec 08:58 | Micron price target lowered to $990 from $1,500 at Raymond James | TheFly | 1 |
| NVDA | 09 Dec 04:05 | Canaccord Genuity initiates coverage on Nvidia with a Buy rating and $180 price target | Benzinga, TheFly | 2 |
| NVDA | 10 Dec 03:38 | Rosenblatt trims Nvidia | Price Target, Rosenblatt Securities | 3 |
| NVDA | 17 Dec 02:25 | Wells Fargo lowers Nvidia price target to $200 from $250, keeps Overweight rating | GuruFocus, The Fly, Wells Fargo | 5 |
| NVDA | 22 Dec 03:52 | Evercore ISI Adjusts Price Target on Nvidia to $184 From $151 | MT Newswires, MarketScreener | 2 |
| ORCL | 15 Dec 04:26 | Piper Sandler lowers Oracle price target to $175 from $225, maintains Overweight rating | TheFly | 4 |
| ORCL | 15 Dec 06:28 | Evercore ISI Group maintains Oracle at Outperform, lowers price target to $200 from $245 | TheFly, TradingView | 3 |
| ORCL | 15 Dec 13:55 | Oracle price target raised to $300 from $165 at KeyBanc | TheFly | 2 |

## Without a price jump: other

| stock | time (New York) | story | publishers named | lines |
|---|---|---|---|---|
| MU | 17 Dec 19:20 | Samsung, SK hynix stocks dip as Micron signals cracks in NAND demand | Korea JoongAng Daily | 1 |
| MU | 18 Dec 05:10 | Micron shares slide as export curbs, weak China demand cloud outlook | Reuters | 1 |
| NVDA | 09 Dec 11:04 | China Semiconductor Industry Association urges Beijing to consider sanctions and tariffs over US chip bill | National Business Dail, Reuters | 3 |
| NVDA | 09 Dec 16:48 | Director John Dabiri reports sale of 439 shares for $56,947 on Form 4 | SEC EDGAR | 1 |
| NVDA | 10 Dec 11:39 | Nvidia: The Dark Days Are Over (Rating Upgrade) | Seeking Alpha | 1 |
| NVDA | 16 Dec 17:04 | General Counsel Timothy Teter files Form 4 reporting sale of 30,463 shares | SEC, SEC / EDGAR | 2 |
| NVDA | 17 Dec 06:42 | Foxconn cooperating with police after reported Nvidia chip theft in Taiwan | Reuters | 1 |
| NVDA | day only | Nvidia, Amazon, Anthropic and others post job openings for energy traders and contract negotiators | Bloomberg | 1 |
| NVDA | 21 Dec 22:44 | Custom AI chips projected to outsell AI GPUs in 2027 as Google nears Nvidia HBM share | Chosun Ilbo, DigiTimes Research, The Chosun Daily | 4 |
| NVDA | 22 Dec 01:56 | Japan says US chip curbs could hurt other nations' sovereignty | Bloomberg | 1 |
| NVDA | 22 Dec 02:02 | Broadcom CEO Hock Tan says custom AI chips are taking share from Nvidia GPUs | The Motley Fool | 2 |
| NVDA | 22 Dec 03:46 | European Union and Netherlands push back on new US chip restrictions | Associated Press, Reuters, The Washington Post | 4 |
| NVDA | 22 Dec 05:00 | Aptiv Expands NVIDIA Collaboration with Global Channel Program and Broader Commercial Linux Support for Jetson | Business Wire | 2 |
| NVDA | 22 Dec 09:00 | Portnoy Law Firm announces investigation into Nvidia concerning potential securities fraud | GlobeNewswire | 2 |
| NVDA | 22 Dec 14:55 | Hagens Berman alerts investors to new reporting on Nvidia extended customer payment terms | PR Newswire | 1 |
| NVDA | day only | China summons memory chip makers CXMT, YMTC over US chip equipment curbs | Financial Times | 1 |
| NVDA | day only | Hygon's New AI Chip: Diamond Cooling vs. Nvidia B300 | ICT BYTE | 1 |
| NVDA | day only | Nvidia cancels Jetson product change notice 214301 Rev. B regarding alternate PCB materials and suppliers | NVIDIA Developer | 3 |
| NVDA | day only | TSMC evaluates 3D DRAM manufacturing and logic stacking at Nvidia's request | Commercial Times | 1 |
| NVDA | day only | Company publishes 2026 California Voluntary Carbon Market Disclosures Act greenhouse gas emissions report | NVIDIA | 1 |
| NVDA | day only | Mistral launches Mistral 5 open AI models co-pretrained with Nvidia | Mistral AI | 1 |
| NVDA | day only | Nvidia criticizes partner Anthropic for blocking Claude from LLM pretraining research | Axios | 1 |
| NVDA | day only | IREN launches managed AI services at Mackenzie data center with Nvidia B300 GPUs | Investing.com | 1 |
| ORCL | 15 Dec 05:00 | Oracle introduces Oracle Cloud Universal Credits single-contract purchasing model to accelerate AI adoption | PR Newswire | 5 |
| ORCL | 15 Dec 13:05 | Oracle Stock Rallies After Q2 Results: Here's Why Dan Ives Is Staying on the Sidelines | Benzinga | 1 |
| ORCL | 15 Dec 16:06 | Oracle's Larry Ellison has a 100,000 chips-for-China question | The Observer | 1 |

## Time unknown on a day with a jump

| stock | time (New York) | story | publishers named | lines |
|---|---|---|---|---|
| MU | day only | Commerce Secretary Lutnick Testifies to Senate on Micron $300B Investment and Chip Export Controls | TechPolicy.Press | 1 | (touches the business)
| MU | day only | Lynx Equity raises Micron price target to $1,575 from $1,325 | Price Target | 1 | (analyst)
| NVDA | day only | Nvidia says data leaked by cybercrime extortion group originated from third-party supplier | Reuters | 1 | (touches the business)
| NVDA | day only | Gigabyte subsidiary opens GAIFA AI factory deploying Nvidia GB300 NVL72 racks for compute leasing | GIGABYTE | 1 | (other)
| NVDA | day only | Rivals including AMD and Google co-invest in nearly half of Nvidia's 2026 startup portfolio | CB Insights | 1 | (other)
| NVDA | day only | Nvidia and board partners reportedly restart GeForce RTX 3070 Ti production for China market | Board Channels | 1 | (other)
| ORCL | day only | Morningstar trims Oracle fair value estimate to $191 from $195 following earnings | Morningstar | 1 | (analyst)
| ORCL | day only | ICYMI: Budzinski Presses Larry Ellison on Oracle VA Health Record Failures and $17.5 Billion Cost Increase | AI郵報, Legis1, Office of Congresswoma | 6 | (touches the business)
| ORCL | day only | December 2026 Critical Security Patch Update Released | Oracle | 1 | (other)
| ORCL | day only | Exadata System Software Updates – December 15 2026 | Oracle | 1 | (other)
| ORCL | day only | Meet the Veterans Helping Build and Operate The Barn Data Center | Oracle | 1 | (other)
| ORCL | day only | Democratic Senators Introduce Bill To Tax AI Data Centers On Power Usage | Bloomberg | 1 | (touches the business)
| ORCL | day only | Oracle removes contracts under US chip rule that also covers Brazil | BNamericas | 1 | (touches the business)
| ORCL | day only | Were SSNs Exposed in the University of Phoenix Breach? Deal Update | Settlement Insight | 1 | (other)
| ORCL | day only | Oracle completes Abilene data center for OpenAI early while New Mexico and Wisconsin sites delay | Financial Times | 1 | (touches the business)
| ORCL | day only | 77% Upside for Oracle? Morgan Stanley Thinks So, and Here's How | TIKR | 1 | (analyst)

## Limits

- The stories are as Gemini returned them; except for the 17 checked on the web on 22 to 27 Dec they are not verified one by one.
- The reading of what touches the business is Claude's, story by story; the founder can overrule any line.
- The times are Gemini's; where a story came back with several times the most frequent one is used.
- One month, three stocks, busy days. An ordinary day of an ordinary stock is not measured here; in the listener's log alone the 20 stocks had 0.12 stories without a jump per stock per day.
