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
| 2026-12-29 | 423 | 143 | 135 | 144 | 1 | 34% |
| 2026-12-30 | 641 | 99 | 0 | 541 | 1 | 15% |
| 2026-12-31 | 155 | 119 | 0 | 36 | 0 | 77% |
| 2027-01-01 | 27 | 27 | 0 | 0 | 0 | 100% |

## Stories by the number of publishers reached, by New York day (last 10 days; the watcher on the files only)

| day | reached 2 | reached 3 | reached 5 | middle minutes from the index's first sight to 2 publishers | to 3 publishers | middle minutes the watcher was behind the index |
|---|---|---|---|---|---|---|
| 2026-12-29 | 55 | 15 | 6 | 45 | 209 | 2 |
| 2026-12-30 | 83 | 32 | 21 | 45 | 398 | 3 |
| 2026-12-31 | 57 | 20 | 12 | 269 | 292 | 5 |
| 2027-01-01 | 5 | 2 | 1 | 120 | 464 | 2 |

Of the 69 stories that reached 3 publishers in the last 7 days, the listener had 2 and did not have 67.

### The newest 40 stories with 3 or more publishers

| the watcher saw 3 publishers (New York) | company | headline of the first article | the index first saw it | first publishers |
|---|---|---|---|---|
| 2027-01-01 01:33 | ANTHROPIC | [Anthropic to overhaul privacy practices, audit vendors after two incidents involving Claude users](http://www.bignewsnetwork.com/news/279536667/anthropic-to-overhaul-privacy-practices-audit-vendors-after-two-incidents-involving-claude-users) | 31 Dec 23:02 | bignewsnetwork.com, thehindubusinessline.com, rappler.com |
| 2027-01-01 00:03 | MU | [Micron Technology Currently Down Nine Consecutive Days, on Pace for Longest Losing Streak Since November 2015](https://www.morningstar.com/news/dow-jones/202612312597/micron-technology-currently-down-nine-consecutive-days-on-pace-for-longest-losing-streak-since-november-2015-data-talk) | 31 Dec 11:02 | morningstar.com, seekingalpha.com, fool.com |
| 2026-12-31 17:51 | ANTHROPIC | [How Elon Musk copied Anthropic’s AI and got caught](https://www.bostonglobe.com/2026/12/30/business/musk-spacex-anthropic-ai/) | 30 Dec 14:47 | bostonglobe.com, drudge.com, inquirer.com |
| 2026-12-31 16:37 | GOOG | [India delays UPI market-share cap, easing path for PhonePe, Google Pay](https://www.933thedrive.com/2026/12/31/india-delays-upi-market-share-cap-easing-path-for-phonepe-google-pay/) | 31 Dec 13:02 | 933thedrive.com, bdnews24.com, indiatimes.com |
| 2026-12-31 15:21 | GOOG | [Google Maps waterfall joke got 'a bit out of hand'](https://cedarnews.net/newstasks/1381723/google-maps-waterfall-joke-got-bit-out/) | 31 Dec 11:16 | cedarnews.net, bbc.co.uk, bbc.com |
| 2026-12-31 14:37 | MSFT | [Microsoft (MSFT) Stock Quotes, Company News And Chart Analysis](https://www.investors.com/news/technology/microsoft-msft-stock-quotes-company-news-and-chart-analysis/) | 30 Dec 15:02 | investors.com, seekingalpha.com, financialcontent.com |
| 2026-12-31 14:21 | OPENAI | [‘Artificial’ is a tragicomic portrait of progress, betrayal and the birth of OpenAI](https://macaudailytimes.com.mo/artificial-is-a-tragicomic-portrait-of-progress-betrayal-and-the-birth-of-openai.html) | 31 Dec 00:01 | com.mo, djc.com, taipeitimes.com |
| 2026-12-31 08:18 | MSFT | [Microsoft boss warns AI poses ‘greatest challenge our species has faced’](https://www.lbc.co.uk/article/microsoft-boss-warns-ai-greatest-challenge-species-5Hjdq8d_2/) | 31 Dec 02:01 | lbc.co.uk, breakingnews.ie, cityam.com |
| 2026-12-31 08:18 | AMZN | [Martin Lewis shares how to buy returned Amazon Christmas gifts for up to 50% off](https://www.mirror.co.uk/money/shopping-deals/martin-lewis-shares-how-buy-37956221) | 31 Dec 04:01 | mirror.co.uk, walesonline.co.uk, plymouthherald.co.uk |
| 2026-12-31 08:18 | GOOG | [Google reports theft of Gemini 4 AI model code – The New Statesman :: Ghana Oldest Mainstream Newspaper since 1949](https://thestatesmanonline.com/google-reports-theft-of-gemini-4-ai-model-code/) | 30 Dec 08:46 | thestatesmanonline.com, calcuttanews.net, laosnews.net |
| 2026-12-31 08:18 | GOOG | [Hacker breaks into Google cloud testing site, takes AI code](http://www.bangladeshsun.com/news/279532262/hacker-breaks-into-google-cloud-testing-site-takes-ai-code) | 31 Dec 04:01 | bangladeshsun.com, sydneysun.com, coloradostar.com |
| 2026-12-31 08:18 | NVDA | [Andhra Pradesh Launches AI Living Labs, Offers Nvidia H100 GPUs At ₹100/Hour: How Will Students & Startups Benefit?](https://www.freepressjournal.in/tech/andhra-pradesh-launches-ai-living-labs-offers-nvidia-h100-gpus-at-100hour-how-will-students-startups-benefit) | 30 Dec 08:32 | freepressjournal.in, telugupeople.com, jagranjosh.com |
| 2026-12-31 08:18 | NVDA | [Nvidia secures approval for NT$1.5 billion office development](https://focustaiwan.tw/business/202612300021) | 30 Dec 08:31 | focustaiwan.tw, taipeitimes.com, digitimes.com |
| 2026-12-31 08:18 | ANTHROPIC | ["Making security top priority": Anthropic CEO Dario Amodei says AI security a must even if development slows down](https://news.webindia123.com/news/Articles/Business/20261231/4538767.html) | 30 Dec 20:46 | webindia123.com, digg.com, freepressjournal.in |
| 2026-12-31 08:18 | ANTHROPIC | [Anthropic CEO says hack prevented, days after Google code stolen](https://www.freemalaysiatoday.com/category/business/2026/12/31/anthropic-ceo-says-hack-prevented-days-after-google-code-stolen) | 30 Dec 21:16 | freemalaysiatoday.com, breitbart.com, thehindu.com |
| 2026-12-31 08:18 | GOOG | [Anthropic CEO says hack prevented, days after Google code stolen](https://www.freemalaysiatoday.com/category/business/2026/12/31/anthropic-ceo-says-hack-prevented-days-after-google-code-stolen) | 30 Dec 21:16 | freemalaysiatoday.com, breitbart.com, thehindu.com |
| 2026-12-31 08:18 | NVDA | [Smugglers "paid off" Nvidia inspector in scheme to allow $2.5 billion worth of chips to reach China, lawsuit claims](https://www.cbsnews.com/news/smugglers-nvidia-scheme-china-chips-lawsuit/) | 30 Dec 14:47 | cbsnews.com, aol.com, hindustantimes.com |
| 2026-12-31 08:18 | GOOG | [Gemini Code Theft: Google Has Not Said Whether Christmas Hack Reached Model Weights](https://www.techtimes.com/articles/333170/20261230/gemini-code-theft-google-has-not-said-whether-christmas-hack-reached-model-weights.htm) | 30 Dec 20:46 | techtimes.com, techaeris.com, businessghana.com |
| 2026-12-31 08:18 | NVDA | [Nvidia employee 'paid off' to ignore evidence of Chip smuggling to China: Report](http://www.bignewsnetwork.com/news/279534727/nvidia-employee-paid-off-to-ignore-evidence-of-chip-smuggling-to-china-report) | 30 Dec 22:16 | bignewsnetwork.com, sandiegosun.com, webindia123.com |
| 2026-12-31 08:18 | MSFT | [Microsoft AI chief predicts major rogue AI incident, medical breakthroughs in 2027](https://www.bnnbloomberg.ca/business/artificial-intelligence/2026/12/30/microsoft-ai-chief-predicts-major-rogue-ai-incident-medical-breakthroughs-in-2027/) | 30 Dec 17:16 | bnnbloomberg.ca, cp24.com, dunyanews.tv |
| 2026-12-31 08:18 | GOOG | [Tag: Google – NBC Los Angeles](https://www.nbclosangeles.com/tag/google/) | 30 Dec 14:32 | nbclosangeles.com, nbcconnecticut.com, nbcnewyork.com |
| 2026-12-31 08:18 | GOOG | [FBI to investigate as Google says hacker stole software code from recently released AI models](https://www.livemint.com/companies/news/fbi-to-investigate-as-google-says-hacker-stole-software-code-from-recently-released-ai-models-11798598159619.html) | 29 Dec 22:01 | livemint.com, abc7.com, abc11.com |
| 2026-12-30 20:03 | META | [Judge rejects Google, Meta, TikTok bid to block California youth social media law](https://www.933thedrive.com/2026/12/30/judge-rejects-google-meta-tiktok-bid-to-block-california-youth-social-media-law/) | 30 Dec 18:32 | 933thedrive.com, wtvbam.com, thestar.com.my |
| 2026-12-30 20:03 | GOOG | [Judge rejects Google, Meta, TikTok bid to block California youth social media law](https://www.933thedrive.com/2026/12/30/judge-rejects-google-meta-tiktok-bid-to-block-california-youth-social-media-law/) | 30 Dec 18:32 | 933thedrive.com, wtvbam.com, thestar.com.my |
| 2026-12-30 19:49 | AVGO | [Oracle CFO Hilary Maxson told investors the company won't raise more money for AI data centres till 2030; now it is borr](https://timesofindia.indiatimes.com/technology/technology-news/oracle-cfo-hilary-maxson-told-investors-the-company-wont-raise-more-money-for-ai-data-centres-till-2030-now-it-is-borrowing-15-7-billion-from-broadcom-to-buy-openai-chips-and-if-it-fails-to-repay-broadcom-will-/articleshow/137170923.cms) | 30 Dec 09:01 | indiatimes.com, siliconangle.com, fool.com |
| 2026-12-30 18:49 | AAPL | [Three major changes to Apple Health could affect more than half a million adults in Washington state](http://www.chronline.com/stories/three-major-changes-to-apple-health-could-affect-more-than-half-a-million-adults-in-washington,414137) | 30 Dec 14:47 | chronline.com, nbcrightnow.com, khq.com |
| 2026-12-30 18:48 | ANTHROPIC | [Anthropic's Hidden Tracking Tool Could Monitor Keyboard Activity. The Claude Maker is Facing Backlash.](https://www.ibtimes.com/anthropic-claude-undisclosed-tracking-tool-privacy-backlash-3811375) | 29 Dec 11:02 | ibtimes.com, livemint.com, afr.com |
| 2026-12-30 18:34 | AMZN | [Power banks sold at Canada Computers and on Amazon recalled](https://www.niagarathisweek.com/news/canada-power-bank-recall/article_bf96b0ad-c024-58e7-b172-597e5cbc5f26.html) | 30 Dec 18:17 | niagarathisweek.com, yorkregion.com, insidehalton.com |
| 2026-12-30 16:48 | GOOG | [Tenney moves to new position at Google after successful five years leading Putnam County Development Authority](https://wvmetronews.com/2026/12/29/tenney-moves-to-new-position-at-google-after-successful-five-years-leading-putnam-county-development-authority/) | 29 Dec 18:01 | wvmetronews.com, wchstv.com, herald-dispatch.com |
| 2026-12-30 16:19 | META | [Meta drops appeal against €25 million fine for Italy election data collection, regulator says](https://www.933thedrive.com/2026/12/30/meta-drops-appeal-against-e25-million-fine-for-italy-election-data-collection-regulator-says/) | 30 Dec 08:47 | 933thedrive.com, bdnews24.com, geo.tv |
| 2026-12-30 16:04 | AVGO | [Oracle arranges $15.7 billion Broadcom loan to buy OpenAI's custom Jalapeño AI chips, report says](https://www.hindustantimes.com/world-news/us-news/oracle-arranges-15-7-billion-broadcom-loan-to-buy-openais-custom-jalape-o-ai-chips-report-says-101798636741159.html) | 30 Dec 10:16 | hindustantimes.com, ocbj.com, ventureburn.com |
| 2026-12-30 16:03 | ANTHROPIC | [Exclusive-Anthropic saw unsuccessful hacking attempts around same time as Google AI breach, source says](https://www.livemint.com/companies/exclusiveanthropic-saw-unsuccessful-hacking-attempts-around-same-time-as-google-ai-breach-source-says-11798655746989.html) | 30 Dec 14:17 | livemint.com, ksevradio.com, cinaradio.com |
| 2026-12-30 16:03 | GOOG | [Exclusive-Anthropic saw unsuccessful hacking attempts around same time as Google AI breach, source says](https://www.livemint.com/companies/exclusiveanthropic-saw-unsuccessful-hacking-attempts-around-same-time-as-google-ai-breach-source-says-11798655746989.html) | 30 Dec 14:17 | livemint.com, ksevradio.com, cinaradio.com |
| 2026-12-30 15:21 | OPENAI | [Inside the multimillion-dollar deal between OpenAI and Sydney’s top universities](https://www.smh.com.au/national/inside-the-multimillion-dollar-deal-between-openai-and-sydney-s-top-universities-20261231-p61bmo.html) | 30 Dec 13:32 | smh.com.au, brisbanetimes.com.au, theage.com.au |
| 2026-12-30 15:19 | AMZN | [California and other states look to fine Walmart, Amazon for low-wage workers on Medicaid](https://www.eastbaytimes.com/2026/12/30/states-look-to-fine-walmart-amazon-for-low-wage-workers-on-medicaid/) | 30 Dec 13:32 | eastbaytimes.com, pressdemocrat.com, spokesman.com |
| 2026-12-30 14:49 | AMZN | [Amazon Echo Show 8 Is Being Cleared Out at 50% Off, Making an Alexa Smart Home More Affordable Than Ever](https://gizmodo.com/amazon-echo-show-8-is-being-cleared-out-at-50-off-making-an-alexa-smart-home-more-affordable-than-ever-2000856880) | 29 Dec 10:01 | gizmodo.com, howtogeek.com, mashable.com |
| 2026-12-30 14:49 | GOOG | [Google Kills Off Camera Coach on Pixel 10 and 11](https://www.droid-life.com/2026/12/29/google-kills-off-camera-coach-on-pixel-10-and-11/) | 29 Dec 18:01 | droid-life.com, gizmodo.com, mashable.com |
| 2026-12-30 14:49 | AAPL | [Apple flagship MacBook Neo  fast and does it all  gets rare cheaper price](https://www.dailyrecord.co.uk/lifestyle/apples-flagship-macbook-neo-fast-38010471) | 29 Dec 07:00 | dailyrecord.co.uk, mlive.com, masslive.com |
| 2026-12-30 14:49 | GOOG | [Google Fitbit Air Makes Your New Year’s Fitness Resolution Cheaper, With Even the Stephen Curry Special Edition at a Rec](https://gizmodo.com/google-fitbit-air-makes-your-new-years-fitness-resolution-cheaper-with-even-the-stephen-curry-special-edition-at-a-record-low-2000857610) | 29 Dec 10:17 | gizmodo.com, cnet.com, mashable.com |
| 2026-12-30 14:19 | ANTHROPIC | [SpaceX, Tesla employee cut off from Anthropic AI models over Grok training: report](https://seekingalpha.com/news/4687601-anthropic-cuts-off-spacex-tesla-access-to-ai-models-over-alleged-misuse-report) | 30 Dec 11:46 | seekingalpha.com, econotimes.com, thenews.com.pk |

## The press of the past sessions

Files of 39 whole days on this computer (4.6 GB downloaded). 500 share-days covered; 64,261 headlines that name the company, 4,028 stories with 2 or more publishers.

