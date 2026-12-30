# Sharp moves within minutes: how many questions the Gemini detector GM-1 would send

Made 2026-12-30 12:27 Taipei. Registered in TRACK 3.158 before the first run. 20 pool stocks, 23 weekdays of 1-minute prices (2026-11-25 to 2026-12-29; Yahoo, regular and extended hours). A trigger = the price is the limit or more above or below the price of the window earlier; after a trigger the stock is quiet for 30 minutes. 'A month' = the count per weekday times 21. The founder's setting (19 Dec) is 2% within 5 minutes.

| limit % | window, minutes | triggers, regular session after 09:35 | first 5 minutes after the open | before and after the session | all, a month | regular session only, a month |
|---|---|---|---|---|---|---|
| 1 | 5 | 409 | 129 | 266 | 734 | 373 |
| 1 | 10 | 727 | 117 | 401 | 1,137 | 664 |
| 1 | 30 | 1358 | 138 | 861 | 2,152 | 1,240 |
| 1.5 | 5 | 131 | 86 | 120 | 308 | 120 |
| 1.5 | 10 | 291 | 84 | 167 | 495 | 266 |
| 1.5 | 30 | 635 | 101 | 338 | 981 | 580 |
| 2 (founder) | 5 | 47 | 52 | 79 | 163 | 43 |
| 2 | 10 | 125 | 58 | 103 | 261 | 114 |
| 2 | 30 | 334 | 73 | 194 | 549 | 305 |
| 3 | 5 | 9 | 14 | 51 | 68 | 8 |
| 3 | 10 | 39 | 22 | 60 | 110 | 36 |
| 3 | 30 | 137 | 22 | 95 | 232 | 125 |

## The founder's setting, every trigger (2% within 5 minutes): 178 in 23 weekdays

A question goes to Gemini only when the listener holds no item of that company published in the 60 minutes before. Questions: 174 of 178 triggers, about 159 a month. Google lists 5,000 grounded questions a month free and US$14 per 1,000 after that: about US$0 a month at this rate. Only the listener's own items are compared here (not the market-wide wire).

| time (New York) | stock | move % | part of the day | item on file in the 60 minutes before |
|---|---|---|---|---|
| 2026-11-25 04:05 | TSM | +2.7 | extended | no -> a question to Gemini |
| 2026-11-25 08:10 | ORCL | +5.3 | extended | no -> a question to Gemini |
| 2026-11-25 09:28 | NVDA | -2.4 | extended | no -> a question to Gemini |
| 2026-11-25 09:30 | CRWD | +2.7 | open | no -> a question to Gemini |
| 2026-11-25 09:30 | TXN | -2.1 | open | no -> a question to Gemini |
| 2026-11-25 09:31 | INTC | -3.1 | open | no -> a question to Gemini |
| 2026-11-25 09:34 | AMD | -2.6 | open | no -> a question to Gemini |
| 2026-11-25 09:34 | AVGO | -2.1 | open | no -> a question to Gemini |
| 2026-11-25 09:35 | MU | -2.2 | regular | no -> a question to Gemini |
| 2026-11-25 09:35 | ORCL | -2.4 | regular | no -> a question to Gemini |
| 2026-11-25 09:37 | SNDK | -2.5 | regular | no -> a question to Gemini |
| 2026-11-25 09:56 | QCOM | +2.1 | regular | no -> a question to Gemini |
| 2026-11-25 09:57 | META | +2.1 | regular | no -> a question to Gemini |
| 2026-11-25 10:08 | CRWD | -2.0 | regular | no -> a question to Gemini |
| 2026-11-25 10:08 | MU | -2.2 | regular | no -> a question to Gemini |
| 2026-11-25 10:08 | SNDK | -2.4 | regular | no -> a question to Gemini |
| 2026-11-25 16:37 | TSM | +4.4 | extended | no -> a question to Gemini |
| 2026-11-25 16:41 | ORCL | +119.5 | extended | no -> a question to Gemini |
| 2026-11-27 04:12 | AMD | +2.2 | extended | no -> a question to Gemini |
| 2026-11-27 08:09 | AMZN | -2.9 | extended | no -> a question to Gemini |
| 2026-11-27 08:09 | MSFT | -2.2 | extended | no -> a question to Gemini |
| 2026-11-27 09:21 | AVGO | -2.0 | extended | no -> a question to Gemini |
| 2026-11-27 09:30 | SNDK | -2.5 | open | no -> a question to Gemini |
| 2026-11-27 09:33 | AMD | -2.0 | open | no -> a question to Gemini |
| 2026-11-27 09:33 | NVDA | -2.5 | open | no -> a question to Gemini |
| 2026-11-27 09:34 | CRWD | -2.3 | open | no -> a question to Gemini |
| 2026-11-27 09:34 | MU | -2.3 | open | no -> a question to Gemini |
| 2026-11-27 10:38 | AMD | +2.0 | regular | no -> a question to Gemini |
| 2026-11-27 10:46 | SNDK | +2.0 | regular | no -> a question to Gemini |
| 2026-11-27 12:56 | SNDK | +2.3 | regular | no -> a question to Gemini |
| 2026-11-27 12:59 | INTC | +2.9 | regular | no -> a question to Gemini |
| 2026-11-27 13:57 | TSM | -6.0 | regular | no -> a question to Gemini |
| 2026-11-27 14:00 | ORCL | -5.3 | regular | no -> a question to Gemini |
| 2026-11-27 14:19 | GE | +3.5 | regular | no -> a question to Gemini |
| 2026-11-30 09:31 | CRWD | +2.0 | open | no -> a question to Gemini |
| 2026-11-30 09:31 | SNDK | +2.6 | open | no -> a question to Gemini |
| 2026-11-30 09:35 | MU | +2.2 | regular | no -> a question to Gemini |
| 2026-11-30 16:49 | TSM | -3.7 | extended | no -> a question to Gemini |
| 2026-11-30 17:13 | ORCL | -3.7 | extended | no -> a question to Gemini |
| 2026-12-01 07:03 | AMZN | -2.2 | extended | no -> a question to Gemini |
| 2026-12-01 09:30 | CRWD | +2.7 | open | no -> a question to Gemini |
| 2026-12-01 09:34 | SNDK | -2.3 | open | no -> a question to Gemini |
| 2026-12-01 09:36 | ORCL | -2.3 | regular | no -> a question to Gemini |
| 2026-12-01 09:48 | AMD | +2.1 | regular | no -> a question to Gemini |
| 2026-12-01 10:03 | MU | -2.5 | regular | no -> a question to Gemini |
| 2026-12-01 10:04 | SNDK | -2.8 | regular | no -> a question to Gemini |
| 2026-12-01 16:17 | TXN | +2.1 | extended | no -> a question to Gemini |
| 2026-12-01 16:52 | TSM | +5.5 | extended | no -> a question to Gemini |
| 2026-12-01 17:22 | IBM | -3.1 | extended | no -> a question to Gemini |
| 2026-12-01 17:22 | TSM | -8.6 | extended | no -> a question to Gemini |
| 2026-12-02 09:03 | INTC | +2.0 | extended | no -> a question to Gemini |
| 2026-12-02 09:33 | MU | +2.3 | open | no -> a question to Gemini |
| 2026-12-02 09:48 | SNDK | +2.6 | regular | no -> a question to Gemini |
| 2026-12-02 16:35 | ORCL | -2.6 | extended | no -> a question to Gemini |
| 2026-12-02 16:36 | TSM | -5.0 | extended | no -> a question to Gemini |
| 2026-12-02 16:40 | GE | -6.5 | extended | no -> a question to Gemini |
| 2026-12-02 17:07 | TSM | -5.0 | extended | no -> a question to Gemini |
| 2026-12-03 04:07 | IBM | +3.0 | extended | no -> a question to Gemini |
| 2026-12-03 08:01 | META | +2.4 | extended | no -> a question to Gemini |
| 2026-12-03 09:30 | CRWD | +2.5 | open | no -> a question to Gemini |
| 2026-12-03 09:30 | SNDK | +2.7 | open | no -> a question to Gemini |
| 2026-12-03 09:48 | MU | -2.3 | regular | no -> a question to Gemini |
| 2026-12-03 16:19 | SNDK | +2.2 | extended | no -> a question to Gemini |
| 2026-12-03 16:44 | TSM | +2.3 | extended | no -> a question to Gemini |
| 2026-12-03 17:07 | ORCL | +43.1 | extended | no -> a question to Gemini |
| 2026-12-03 17:14 | TSM | -5.6 | extended | no -> a question to Gemini |
| 2026-12-04 08:58 | NVDA | -2.0 | extended | no -> a question to Gemini |
| 2026-12-04 08:59 | SNDK | -2.5 | extended | no -> a question to Gemini |
| 2026-12-04 09:32 | AMD | -2.2 | open | no -> a question to Gemini |
| 2026-12-04 09:32 | SNDK | +2.3 | open | no -> a question to Gemini |
| 2026-12-04 09:33 | META | +2.5 | open | no -> a question to Gemini |
| 2026-12-04 09:39 | ORCL | -2.4 | regular | no -> a question to Gemini |
| 2026-12-04 10:03 | SNDK | -2.5 | regular | no -> a question to Gemini |
| 2026-12-04 10:47 | SNDK | -2.3 | regular | no -> a question to Gemini |
| 2026-12-04 16:46 | NVDA | -2.2 | extended | no -> a question to Gemini |
| 2026-12-04 16:47 | TSM | +6.1 | extended | no -> a question to Gemini |
| 2026-12-04 16:59 | GE | -4.0 | extended | no -> a question to Gemini |
| 2026-12-04 17:13 | ORCL | +5.8 | extended | no -> a question to Gemini |
| 2026-12-07 09:30 | MU | -2.2 | open | no -> a question to Gemini |
| 2026-12-07 09:30 | SNDK | -4.7 | open | no -> a question to Gemini |
| 2026-12-07 09:33 | CRWD | -2.4 | open | no -> a question to Gemini |
| 2026-12-07 09:33 | INTC | -2.2 | open | no -> a question to Gemini |
| 2026-12-07 09:34 | CSCO | +2.8 | open | no -> a question to Gemini |
| 2026-12-07 09:34 | META | +2.3 | open | no -> a question to Gemini |
| 2026-12-07 10:15 | CRWD | -2.0 | regular | no -> a question to Gemini |
| 2026-12-07 17:01 | TSM | +7.0 | extended | no -> a question to Gemini |
| 2026-12-08 09:35 | ORCL | +2.0 | regular | no -> a question to Gemini |
| 2026-12-08 16:12 | IBM | -6.2 | extended | no -> a question to Gemini |
| 2026-12-08 16:17 | ORCL | -2.6 | extended | no -> a question to Gemini |
| 2026-12-08 16:50 | TSM | +7.1 | extended | no -> a question to Gemini |
| 2026-12-09 09:30 | SNDK | +2.8 | open | no -> a question to Gemini |
| 2026-12-09 09:31 | INTC | +2.1 | open | no -> a question to Gemini |
| 2026-12-09 09:31 | MU | +2.9 | open | no -> a question to Gemini |
| 2026-12-09 09:34 | AMD | +2.7 | open | no -> a question to Gemini |
| 2026-12-09 09:37 | NVDA | +2.1 | regular | no -> a question to Gemini |
| 2026-12-09 15:19 | SNDK | -2.1 | regular | no -> a question to Gemini |
| 2026-12-09 15:57 | MU | +2.0 | regular | no -> a question to Gemini |
| 2026-12-09 15:58 | INTC | +2.4 | regular | no -> a question to Gemini |
| 2026-12-09 16:17 | AVGO | +2.2 | extended | yes: Broadcom Inc. Announces Fourth Quarter and Fiscal Year 2026 Financial  |
| 2026-12-09 16:40 | NVDA | -2.9 | extended | yes: 8-K items 5.02 |
| 2026-12-09 16:45 | AMD | +2.1 | extended | no -> a question to Gemini |
| 2026-12-09 16:45 | ORCL | +2.0 | extended | no -> a question to Gemini |
| 2026-12-09 16:49 | TSM | +4.8 | extended | no -> a question to Gemini |
| 2026-12-10 09:30 | AVGO | +4.4 | open | no -> a question to Gemini |
| 2026-12-10 09:30 | MU | +2.6 | open | no -> a question to Gemini |
| 2026-12-10 09:30 | SNDK | +2.5 | open | no -> a question to Gemini |
| 2026-12-10 09:40 | ORCL | +2.4 | regular | no -> a question to Gemini |
| 2026-12-10 10:08 | SNDK | -2.1 | regular | no -> a question to Gemini |
| 2026-12-10 16:47 | TSM | +2.2 | extended | no -> a question to Gemini |
| 2026-12-10 17:16 | ORCL | +3.3 | extended | no -> a question to Gemini |
| 2026-12-11 09:35 | SNDK | -2.0 | regular | no -> a question to Gemini |
| 2026-12-11 09:59 | MU | -2.1 | regular | no -> a question to Gemini |
| 2026-12-11 10:23 | SNDK | +2.2 | regular | no -> a question to Gemini |
| 2026-12-11 16:49 | ORCL | +2.2 | extended | no -> a question to Gemini |
| 2026-12-11 16:56 | TSM | -2.8 | extended | no -> a question to Gemini |
| 2026-12-11 17:00 | GE | -3.2 | extended | no -> a question to Gemini |
| 2026-12-14 08:26 | GE | +2.5 | extended | no -> a question to Gemini |
| 2026-12-14 09:30 | CRWD | +2.5 | open | no -> a question to Gemini |
| 2026-12-14 09:31 | CSCO | +2.1 | open | no -> a question to Gemini |
| 2026-12-14 09:31 | SNDK | +2.3 | open | no -> a question to Gemini |
| 2026-12-14 09:32 | AVGO | +2.1 | open | no -> a question to Gemini |
| 2026-12-14 09:34 | AMD | +2.1 | open | no -> a question to Gemini |
| 2026-12-14 09:34 | MU | +2.6 | open | no -> a question to Gemini |
| 2026-12-14 15:56 | MU | -2.1 | regular | no -> a question to Gemini |
| 2026-12-14 16:05 | ORCL | +6.1 | extended | yes: Oracle announces Strong Q2 Results, beating revenue guidance by nearly |
| 2026-12-14 16:52 | ORCL | -2.7 | extended | yes: 8-K items 2.02,8.01,9.01 |
| 2026-12-14 16:54 | TSM | +4.7 | extended | no -> a question to Gemini |
| 2026-12-15 08:57 | META | +2.0 | extended | no -> a question to Gemini |
| 2026-12-15 09:32 | CRWD | -2.8 | open | no -> a question to Gemini |
| 2026-12-15 09:34 | AMD | +2.2 | open | no -> a question to Gemini |
| 2026-12-15 09:34 | CSCO | -2.2 | open | no -> a question to Gemini |
| 2026-12-15 09:35 | ORCL | +2.1 | regular | no -> a question to Gemini |
| 2026-12-15 09:38 | SNDK | -2.2 | regular | no -> a question to Gemini |
| 2026-12-15 16:45 | TSM | -5.0 | extended | no -> a question to Gemini |
| 2026-12-15 17:16 | TSM | +6.7 | extended | no -> a question to Gemini |
| 2026-12-16 09:02 | ORCL | -3.2 | extended | no -> a question to Gemini |
| 2026-12-16 09:30 | SNDK | +3.0 | open | no -> a question to Gemini |
| 2026-12-16 09:35 | ORCL | +3.0 | regular | no -> a question to Gemini |
| 2026-12-16 10:05 | SNDK | +2.3 | regular | no -> a question to Gemini |
| 2026-12-16 17:00 | ORCL | -2.5 | extended | no -> a question to Gemini |
| 2026-12-16 17:12 | TSM | +2.2 | extended | no -> a question to Gemini |
| 2026-12-17 09:31 | INTC | +2.1 | open | no -> a question to Gemini |
| 2026-12-17 09:31 | QCOM | +2.3 | open | no -> a question to Gemini |
| 2026-12-17 09:34 | AMD | +2.0 | open | no -> a question to Gemini |
| 2026-12-17 09:35 | SNDK | -2.2 | regular | no -> a question to Gemini |
| 2026-12-17 15:57 | MU | +3.1 | regular | no -> a question to Gemini |
| 2026-12-17 16:03 | SNDK | -2.1 | extended | no -> a question to Gemini |
| 2026-12-17 16:58 | IBM | -6.0 | extended | no -> a question to Gemini |
| 2026-12-17 16:59 | GE | -7.0 | extended | no -> a question to Gemini |
| 2026-12-17 17:16 | TSM | +6.7 | extended | no -> a question to Gemini |
| 2026-12-18 09:32 | CRWD | +2.5 | open | no -> a question to Gemini |
| 2026-12-18 09:44 | SNDK | +2.1 | regular | no -> a question to Gemini |
| 2026-12-18 16:01 | EMR | -2.0 | extended | no -> a question to Gemini |
| 2026-12-18 16:55 | ORCL | -4.1 | extended | no -> a question to Gemini |
| 2026-12-18 17:03 | TSM | +6.2 | extended | no -> a question to Gemini |
| 2026-12-21 09:31 | AVGO | +2.8 | open | no -> a question to Gemini |
| 2026-12-21 09:32 | SNDK | -2.7 | open | no -> a question to Gemini |
| 2026-12-21 15:59 | INTC | +2.1 | regular | no -> a question to Gemini |
| 2026-12-21 17:29 | TSM | +6.4 | extended | no -> a question to Gemini |
| 2026-12-21 17:34 | IBM | -3.4 | extended | no -> a question to Gemini |
| 2026-12-21 17:54 | ORCL | -3.7 | extended | no -> a question to Gemini |
| 2026-12-22 08:44 | GE | +2.0 | extended | no -> a question to Gemini |
| 2026-12-22 08:44 | TSM | +4.7 | extended | no -> a question to Gemini |
| 2026-12-22 09:31 | AMD | -2.2 | open | no -> a question to Gemini |
| 2026-12-22 09:31 | INTC | -2.4 | open | no -> a question to Gemini |
| 2026-12-22 09:36 | MU | +2.1 | regular | no -> a question to Gemini |
| 2026-12-22 16:47 | TSM | +4.1 | extended | no -> a question to Gemini |
| 2026-12-22 17:18 | TSM | -3.5 | extended | no -> a question to Gemini |
| 2026-12-23 16:53 | TSM | +2.0 | extended | no -> a question to Gemini |
| 2026-12-23 16:59 | ORCL | +6.6 | extended | no -> a question to Gemini |
| 2026-12-24 09:36 | SNDK | +2.1 | regular | no -> a question to Gemini |
| 2026-12-28 08:48 | MU | -2.4 | extended | no -> a question to Gemini |
| 2026-12-28 08:48 | SNDK | -2.2 | extended | no -> a question to Gemini |
| 2026-12-28 16:52 | TSM | +4.2 | extended | no -> a question to Gemini |
| 2026-12-28 17:23 | TSM | -6.4 | extended | no -> a question to Gemini |
| 2026-12-29 09:31 | SNDK | +2.2 | open | no -> a question to Gemini |
| 2026-12-29 16:50 | TSM | +6.0 | extended | no -> a question to Gemini |
| 2026-12-29 17:21 | TSM | -5.7 | extended | no -> a question to Gemini |
