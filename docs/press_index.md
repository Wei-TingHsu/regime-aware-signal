# The free press route: the GDELT Project's news index

Written by `python -m src.press_index` (TRACK 3.173). Information only: nothing here is scored, sent to a paid model, or shown on the page. A story is counted by how many different publishers carried a headline with the same words. Times are the index's own (the minute it SAW an article, in steps of 15 minutes), not the minute of publication. Headlines belong to their publishers. Index: the GDELT Project, https://www.gdeltproject.org/.

## How late is the index?

HOW LATE IS THE FREE INDEX? (asked 2026-12-29T03:07:40+00:00 UTC)
| story | true time, New York | the index first saw it | minutes late | first publisher | 2 publishers after, minutes | 3 publishers after, minutes | publishers within 30 / 60 minutes |
|---|---|---|---|---|---|---|---|
| S&P Global cut NVIDIA's credit rating to AA- | 12-22 12:05 | 22 Dec 13:15 | 70 | reflector.com | 1285 |  | 0 / 0 |
| Bloomberg: NVIDIA's revenue-sharing terms for overseas cloud providers | 12-17 13:40 | no answer from the index | | | | | |
| Oracle's results of 14 Dec ('fully funded') | 12-14 16:05 | 14 Dec 22:30 | 385 | aol.com |  |  | 0 / 0 |
| Micron's results of 17 Dec (US$36 billion more for buybacks) | 12-17 16:01 | no answer from the index | | | | | |
| Micron and Wolfspeed: US$600 million collaboration | 12-17 09:05 | NOT FOUND with the words [Micron Wolfspeed] | | | | | |
-> 2 of 5 questions got no answer (the index was busy): run the check again later for those.
-> Found 2 of 5. Minutes late: middle 228, least 70, most 385. The index works in steps of 15 minutes, so under 15 is as fast as it can be.
Read with care: 'minutes late' is the index's own clock in steps of 15 minutes; a story 'not found' can be the words asked, not the index; five stories are a first look.

## The watcher: questions and answers, by New York day (last 10 days)

| day | questions | answered | 'too many requests' | no network | other | answered in % |
|---|---|---|---|---|---|---|
| 2026-12-28 | 37 | 9 | 15 | 13 | 0 | 24% |
| 2026-12-29 | 419 | 139 | 135 | 144 | 1 | 33% |

## Stories by the number of publishers reached, by New York day (last 10 days)

| day | reached 2 | reached 3 | reached 5 | middle minutes from the index's first sight to 3 publishers | middle minutes the watcher was behind the index |
|---|---|---|---|---|---|
| 2026-12-29 | 66 | 17 | 6 | 209 | 2 |

Of the 17 stories that reached 3 publishers in the last 7 days, the listener had 1 and did not have 16.

### The newest 40 stories with 3 or more publishers

| the watcher saw 3 publishers (New York) | company | headline of the first article | the index first saw it | first publishers |
|---|---|---|---|---|
| 2026-12-29 22:22 | MSFT | [AI could surpass human capabilities by end-2027: Microsoft AI CEO Mustafa Suleyman warns](http://www.afghanistansun.com/news/279532630/ai-could-surpass-human-capabilities-by-end-2027-microsoft-ai-ceo-mustafa-suleyman-warns) | 29 Dec 22:01 | afghanistansun.com, shanghainews.net, tucsonpost.com |
| 2026-12-29 22:22 | NVDA | [Nvidia’s grip on the AI market loosens as Huang faces mounting challenges](https://www.thenews.com.pk/latest/1429573-nvidias-grip-on-the-ai-market-loosens-as-huang-faces-mounting-challenges) | 29 Dec 14:02 | thenews.com.pk, bnnbloomberg.ca, asiaone.com |
| 2026-12-29 22:22 | GOOG | [Google hit by AI hack; Woolies suspends facial recognition; tech giants to face grilling](https://www.geelongadvertiser.com.au/business/technology/ai/hackers-steal-code-google-as-woolworths-suspends-facial-recognition-tech-giants-to-face-congress/news-story/fb026d376c401aa035df56fd6f47e1e3&memtype=anonymous&mode=premium&nk=b161f34fce4d3982547d9e50a14b200a-1798587110) | 29 Dec 18:31 | geelongadvertiser.com.au, cairnspost.com.au, townsvillebulletin.com.au |
| 2026-12-29 20:18 | IBM | [IBM to Collaborate with State of California to Advance Its Quantum Ecosystem](https://www.finanznachrichten.de/nachrichten-2026-12/70486791-ibm-to-collaborate-with-state-of-california-to-advance-its-quantum-ecosystem-008.htm) | 29 Dec 19:46 | finanznachrichten.de, prnewswire.com, wallstreet-online.de |
| 2026-12-29 20:06 | META | [Meta AI chief calls humans ‘retards,’ says tech renders them obsolete in 45-minute rant: report](https://nypost.com/2026/12/29/business/meta-ai-chief-calls-humans-retards-says-tech-renders-them-obsolete-in-45-minute-rant-report/) | 29 Dec 16:32 | nypost.com, smh.com.au, theage.com.au |
| 2026-12-29 19:48 | META | [At private retreat, Meta AI chief says AI will supplant humans](https://www.boston.com/news/technology/2026/12/29/at-private-retreat-meta-ai-chief-says-ai-will-supplant-humans/) | 29 Dec 17:31 | boston.com, chicagotribune.com, inquirer.com |
| 2026-12-29 18:18 | ORCL | [Oracle Commodity Holding Corp.: Oracle Commodity Closes Non-Brokered Private Placement for Gross Proceeds of $150,000](https://www.finanznachrichten.de/nachrichten-2026-12/70486557-oracle-commodity-holding-corp-oracle-commodity-closes-non-brokered-private-placement-for-gross-proceeds-of-dollar-150-000-296.htm) | 29 Dec 17:31 | finanznachrichten.de, simcoereformer.ca, elliotlakestandard.ca |
| 2026-12-29 18:03 | META | [Could AI make human entrepreneurs obsolete? NYT on Meta AI chief's 'unsparing' comments](https://abc3340.com/news/nation-world/could-ai-make-human-entrepreneurs-obsolete-nyt-on-meta-ai-chiefs-unsparing-comments) | 29 Dec 18:01 | abc3340.com, mynews4.com, fox4beaumont.com |
| 2026-12-29 15:18 | META | [Prince Alwaleed's Kingdom Holding Sells $2.07 Billion in Global Stakes Including Citigroup, Meta, Uber and Alibaba:](https://hedgeco.net/news/12/2026/prince-alwaleeds-kingdom-holding-sells-2-07-billion-in-global-stakes-including-citigroup-meta-uber-and-alibaba.html) | 29 Dec 11:47 | hedgeco.net, fool.com, aol.com |
| 2026-12-29 14:19 | ANTHROPIC | [Anthropic pulls Claude’s hidden device check, but the cleanup isn’t over · Digg](https://digg.com/ai/0c1xyzzq) | 29 Dec 09:01 | digg.com, dailypioneer.com, iclarified.com |
| 2026-12-29 13:34 | GOOG | [Botetourt supervisors approve revised Google data center agreement despite public pushback](https://wset.com/news/local/botetourt-supervisors-approve-revised-google-data-center-agreement-despite-public-pushback-botetourt-center-at-greenfield-in-the-amsterdam-district-virginia-december-2026) | 29 Dec 09:32 | wset.com, newsadvance.com, wsls.com |
| 2026-12-29 11:04 | GOOG | [Google says attacker stole code of two Gemini AI models in testing environment breach](https://www.933thedrive.com/2026/12/29/google-says-attacker-stole-code-of-two-gemini-ai-models-in-testing-environment-breach/) | 29 Dec 09:47 | 933thedrive.com, moneycontrol.com, theguardian.com |
| 2026-12-29 10:44 | MSFT | [AI to reach Indias small businesses in 2027 the way UPI did : Microsoft India President](https://www.livemint.com/technology/ai-to-reach-indias-small-businesses-in-2027-the-way-upi-did-microsoft-india-president-11798543810215.html) | 29 Dec 07:45 | livemint.com, dailypioneer.com, telecom.economictimes.indiatimes.com |
| 2026-12-29 09:48 | ANTHROPIC | [Anthropic withdraws Claude fraud - prevention test amid privacy concerns , says data will be deleted](http://www.bignewsnetwork.com/news/279531122/anthropic-withdraws-claude-fraud-prevention-test-amid-privacy-concerns-says-data-will-be-deleted) | 29 Dec 02:15 | bignewsnetwork.com, prokerala.com, seekingalpha.com |
| 2026-12-29 06:25 | ANTHROPIC | [Former OpenAI , Anthropic researchers detail effort to lower safety standards , court documents show](https://bworldonline.com/technology/2026/12/29/803712/former-openai-anthropic-researchers-detail-effort-to-lower-safety-standards-court-documents-show/) | 28 Dec 22:15 | bworldonline.com, rnz.co.nz, deccanchronicle.com |
| 2026-12-29 06:25 | OPENAI | [Former OpenAI , Anthropic researchers detail effort to lower safety standards , court documents show](https://bworldonline.com/technology/2026/12/29/803712/former-openai-anthropic-researchers-detail-effort-to-lower-safety-standards-court-documents-show/) | 28 Dec 22:15 | bworldonline.com, rnz.co.nz, deccanchronicle.com |
| 2026-12-29 06:25 | NVDA | [Singapore charges Megaspeed over alleged illegal transfers of Nvidia AI chips](https://www.santafenewmexican.com/ap/business/singapore-charges-megaspeed-over-alleged-illegal-transfers-of-nvidia-ai-chips/article_a4b97766-d36c-5316-b1ce-0c6be5a6a57b.html) | 28 Dec 23:15 | santafenewmexican.com, decaturdaily.com, deccanchronicle.com |

## The press of the past sessions

Files of 10 whole days on this computer (1.0 GB downloaded). 80 share-days covered; 8,125 headlines that name the company, 517 stories with 2 or more publishers.

