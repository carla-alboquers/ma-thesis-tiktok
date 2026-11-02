# Decision log

Running record of data and design decisions, newest at the bottom. Each entry: date, decision, reason, consequence. To be reused in Chapter 3 (method) and discussed with the supervisor.

## 2026-11-01 Raw data received and loaded (notebook 01)

- 12 donation files received from the supervisor (`master_2104149_{2,3,4,5,7,8,9,11,12,13,14,20}.json`). The gaps in the numbering suggest a larger pool of invited donors; the files received are taken as the sample.
- Raw files are never modified. All processing writes to `data_clean/`, `data_enriched/` and `output/`. Data folders are excluded from Git (personal data, GDPR; GitHub 100 MB limit).
- Every clean table carries `donor_id` (parsed from the file name) as its first column before tables of different donors are stacked.
- Browsing-history timestamps are kept in UTC (`watched_at`) with a converted local time (`watched_at_local`, Europe/Amsterdam) for time-of-day measures.
- The 19-digit video ID is extracted from the URL and is the key for all joins and for enrichment.
- Observed limits of the export: no ad or sponsored flag, no watch duration, like list capped at 6,000 rows (7 donors at the cap), comments without video URL. Durations and branded flags must come from Pyktok.

## 2026-11-01 Exact duplicate rows removed (notebook 02)

- 12,604 rows (1.30 percent) identical in donor, timestamp and video were dropped. They carry no information and would create zero-second gaps in session and attention measures. Later views of the same video (replays) are kept.

## 2026-11-01 Pilot observation window: 20 April to 19 May 2026 (notebook 02)

**Decision.** Enrichment and the first analysis use the 30-day window 20 April to 19 May 2026. The final window will be decided with the supervisor; the candidate is the full common window 19 April to 23 August 2026 (127 days).

**Reasons.**
1. Full data: 705,999 unique videos. At a realistic Pyktok rate of about 3 seconds per video this is several weeks of collection and is not feasible before the first data presentation (Friday 6 November 2026).
2. Donors are observed over different periods (earliest start June 2025, latest start 19 April 2026 for donor 14; earliest end 23 August 2026 for donor 20). Only days on which all donors are observed allow between-donor comparison of usage intensity, following the sampling guidance of Boegershausen et al. (2022, challenge 2.2). The common window has about 227,000 unique videos.
3. A 30-day window inside the common window has about 63,000 unique videos, roughly two to three days of collection, and every video enriched in it is reused when the window is extended. 20 April was chosen as the first full day on which all donors are observed; the 30-day length is a practical limit, not a theoretical one, and must be stated as such in the thesis.
4. Seeds are ordered by number of views in the window (descending), so a partially completed collection covers the largest possible share of views. In the pilot window the first 40,000 seeds cover 70.7 percent of views.

**Consequences and caveats.**
- Donors 2 and 20 effectively drop out: donor 2 has a few dozen views per month in every month; donor 20 has zero views from March to June 2026 and only 1,655 in July and August (almost all of their 78,389 views are from 2025). Any 2026 window therefore rests on 10 donors, and the pilot window has 11 donors with views but only 10 with 200 or more. Donors 4 (457 views, 5 active days) and 13 (627 views, 15 active days) are thin in the pilot window.
- The like list cap (6,000 most recent likes) is not binding inside the pilot window for most donors, but must be checked per donor when likes are used as an outcome (oldest like per donor is in `output/` from notebook 01).
- Usage intensity computed on 30 days is a short-run measure; the Chapter 3 draft refers to a 90-day window. When the window is extended, the usage index should be recomputed and the 30-day results treated as the pilot.

## 2026-11-01 Enrichment design (notebook 03, `src/enrich_pilot.py`)

- Pyktok 0.0.31, function `alt_get_tiktok_json`, with the cookies of the local Chrome browser. The donation URLs (`tiktokv.com/share/video/<id>/`) are passed as they are; they redirect to the video page.
- One JSON Lines record per video with `status` (`ok`, `not_available`, `error`), TikTok status code, extraction timestamp, a flat set of fields (duration, description, hashtags, isAd, author, engagement counts, music, image-post flag) and the raw TikTok item record pruned of streaming URLs.
- Politeness pause of 1.5 to 3 seconds per request; after 10 consecutive errors a 10-minute pause; after three such pauses the run stops. Finished videos are skipped on restart; errors are retried.
- Coverage (share of views in the window whose video has `ok` metadata) is reported, together with the share of videos no longer available, as part of the data description.
