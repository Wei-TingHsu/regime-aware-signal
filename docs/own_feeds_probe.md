# The slow companies' own investor feeds: the probe

Asked once each on 2026-11-30 07:33 New York (TRACK 3.150). USABLE = it answers as a feed, prints the time of day on at least half of its items, and its newest item is under 120 days old. 'Feed earlier by' = the SEC's stamp minus the feed's time for a results release found in both; a plus means the feed's time is earlier.

| company | address | answer | items | time of day on | newest (New York) | feed earlier than the SEC stamp, minutes (middle; releases) | usable |
|---|---|---|---|---|---|---|---|
| INTC | https://www.intc.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| INTC | https://www.intc.com/rss/pressrelease.aspx | HTTPError: HTTP Error 404: Not Found | | | | | no |
| INTC | https://www.intc.com/news-events/press-releases/rss | answers | 12 | 12 of 12 | 2026-11-23 16:30 | 8; 1 | YES |
| INTC | https://www.intc.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://ir.aboutamazon.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://ir.aboutamazon.com/rss/pressrelease.aspx | answers | 10 | 9 of 10 | 2026-10-29 16:01 | 18; 4 | YES |
| AMZN | https://ir.aboutamazon.com/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://ir.aboutamazon.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://press.aboutamazon.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://press.aboutamazon.com/rss/pressrelease.aspx | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://press.aboutamazon.com/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| AMZN | https://press.aboutamazon.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| CRWD | https://ir.crowdstrike.com/rss/news-releases.xml | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| CRWD | https://ir.crowdstrike.com/rss/pressrelease.aspx | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| CRWD | https://ir.crowdstrike.com/news-events/press-releases/rss | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| CRWD | https://ir.crowdstrike.com/feed/ | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| SNDK | https://investor.sandisk.com/rss/news-releases.xml | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| SNDK | https://investor.sandisk.com/rss/pressrelease.aspx | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| SNDK | https://investor.sandisk.com/news-events/press-releases/rss | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| SNDK | https://investor.sandisk.com/feed/ | HTTPError: HTTP Error 403: Forbidden | | | | | no |
| MU | https://investors.micron.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| MU | https://investors.micron.com/rss/pressrelease.aspx | answers | 10 | 10 of 10 | 2026-11-19 16:01 | 1; 1 | YES |
| MU | https://investors.micron.com/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| MU | https://investors.micron.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| NVDA | https://investor.nvidia.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| NVDA | https://investor.nvidia.com/rss/pressrelease.aspx | answers | 10 | 10 of 10 | 2026-11-23 08:55 | none matched | YES |
| NVDA | https://investor.nvidia.com/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| NVDA | https://investor.nvidia.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| GOOG | https://abc.xyz/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| GOOG | https://abc.xyz/rss/pressrelease.aspx | answers | 10 | 10 of 10 | 2026-10-28 13:01 | none matched | YES |
| GOOG | https://abc.xyz/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| GOOG | https://abc.xyz/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://investor.tsmc.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://investor.tsmc.com/rss/pressrelease.aspx | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://investor.tsmc.com/news-events/press-releases/rss | TimeoutError: The read operation timed out | | | | | no |
| TSM | https://investor.tsmc.com/feed/ | TimeoutError: The read operation timed out | | | | | no |
| TSM | https://pr.tsmc.com/rss/news-releases.xml | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://pr.tsmc.com/rss/pressrelease.aspx | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://pr.tsmc.com/news-events/press-releases/rss | HTTPError: HTTP Error 404: Not Found | | | | | no |
| TSM | https://pr.tsmc.com/feed/ | HTTPError: HTTP Error 404: Not Found | | | | | no |

**Companies with a usable own feed: AMZN, GOOG, INTC, MU, NVDA. Without one: CRWD, SNDK, TSM.**
