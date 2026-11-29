# Decision log

Running record of data and design decisions. Each entry: decision, reason, consequence. 

## Raw data received and loaded (notebook 01)

- 12 donation files received from the data collection (`master_2104149_{2,3,4,5,7,8,9,11,12,13,14,20}.json`). The gaps in the numbering suggest that only a few actually succesfully donated the data, from the larger pool of invited donors; the files received are taken as the sample.
- Raw files are never modified. All processing writes to `data_clean/`, `data_enriched/` and `output/`. Data folders are excluded from Git (personal data, GDPR; GitHub 100 MB limit).
- Every clean table carries `donor_id` (parsed from the file name) as its first column before tables of different donors are stacked.
- Browsing-history timestamps are kept in UTC (`watched_at`) with a converted local time (`watched_at_local`, Europe/Amsterdam) for time-of-day measures.
- The 19-digit video ID is extracted from the URL and is the key for all joins and for enrichment.
- Observed limits of the export: no ad or sponsored flag, no watch duration, like list capped at 6,000 rows (7 donors at the cap), comments without video URL. Durations and branded flags must come from Pyktok.

## Exact duplicate rows removed (notebook 02)

- 12,604 rows (1.30 percent) identical in donor, timestamp and video were dropped. They carry no information and would create zero-second gaps in session and attention measures. Later views of the same video (replays) are kept.

## Pilot observation window: 20 April to 19 May 2026 (notebook 02)

**Decision.** Enrichment and the first analysis use a 30-day window: 20 April to 19 May 2026. The final window will be decided after the meeting on 6/11/2026; the candidate is the full common window 19 April to 23 August 2026 (127 days).

**Reasons.**
1. Full data: 705,999 unique videos. At a realistic Pyktok rate of about 3 seconds per video this is several weeks of collection and is not feasible before the first data presentation (6/11/2026).
2. Donors are observed over different periods (earliest start June 2025, latest start 19 April 2026 for donor 14; earliest end 23 August 2026 for donor 20). Only days on which all donors are observed allow between-donor comparison of usage intensity, following the sampling guidance of Boegershausen et al. (2022, challenge 2.2). The common window has about 227,000 unique videos.
3. A 30-day window inside the common window has about 63,000 unique videos, roughly 3 to 4 days of collection, and every video enriched in it is reused when the window is extended. 20 April was chosen as the first full day on which all donors are observed; the 30-day length is a practical limit, not a theoretical one.
4. Seeds are ordered by number of views in the window (descending), so a partially completed collection covers the largest possible share of views. In the pilot window the first 40,000 seeds cover 70.7 percent of views.

**Consequences and caveats.**
- Donors 2 and 20 effectively drop out: donor 2 has a few dozen views per month in every month; donor 20 has zero views from March to June 2026 and only 1,655 in July and August (almost all of their 78,389 views are from 2025). Any 2026 window therefore rests on 10 donors, and the pilot window has 11 donors with views but only 10 with 200 or more. Donors 4 (457 views, 5 active days) and 13 (627 views, 15 active days) are thin in the pilot window.
- Usage intensity computed on 30 days is a short-run measure; the Chapter 3 draft refers to a 90-day window. When the window is extended, the usage index should be recomputed and the 30-day results, must, as such, be treated as the pilot.

## 2026-11-01 Enrichment design (notebook 03, `src/enrich_pilot.py`)

- Pyktok 0.0.31, function `alt_get_tiktok_json`, with the cookies of the local Chrome browser. The donation URLs (`tiktokv.com/share/video/<id>/`) are passed as they are; they redirect to the video page.
- One JSON Lines record per video with `status` (`ok`, `not_available`, `error`), TikTok status code, extraction timestamp, a flat set of fields (duration, description, hashtags, isAd, author, engagement counts, music, image-post flag) and the raw TikTok item record pruned of streaming URLs.
- Politeness pause of 1.5 to 3 seconds per request; after 10 consecutive errors a 10-minute pause; after three such pauses the run stops. Finished videos are skipped on restart; errors are retried.
- Coverage (share of views in the window whose video has `ok` metadata) is reported, together with the share of videos no longer available, as part of the data description.

## Speed test result and parallel collection

- Speed test (20 most-viewed seeds, pause 1.5 to 3 s): 7.4 s per video, of which about 5 s is TikTok serving the page. One collector would need about 130 hours for 62,958 seeds.
- Decision: pause shortened to 0.5 to 1.5 s and three collectors run in parallel on interleaved thirds of the seed list (`src/enrich_pilot.py --part k --of 3`), each writing its own file. Expected effective rate about 2 s per video, about 35 hours. Blocking protection unchanged per collector.
- Finding: the first seed (43 views, 3 donors) returned TikTok status 10240 "item is dark post", and 12 of the 20 most-viewed seeds were unavailable. A dark post is a paid advertisement not published on any profile. TikTok's status code is therefore a direct, platform-provided ad indicator for part of the branded content, complementing the hashtag dictionary planned in Chapter 3. Status 10240 is recorded as `status = 'dark_post'`; such videos have no duration, so share watched cannot be computed for them (to be discussed: treat as branded exposure with missing attention measure).

## Second enrichment round and the analysis dataset (notebook 04)

**Enrichment, both rounds.** Round 2 (2 to 3 November) extended the window to 60 days, 20 April to 18 June 2026 (`pilot_60d`). 122,986 unique videos, all attempted: 101,593 with metadata, 15,999 unavailable (including 1,565 empty records that TikTok returned as status 0 without content, reclassified), 5,322 dark posts, 23 network errors. Views covered: 79.2 percent metadata, 12.5 percent unavailable, 8.3 percent dark posts. Round 2 shares are close to round 1 (84.7 / 11.4 / 3.9 percent of videos), so extending the window did not change the composition.

**Sample.** Donor 2 (72 views in 60 days) is excluded by the minimum of 200 views; donor 20 has no views in the window. Analysis sample: 10 donors, 154,205 views, 6,020 sessions. Donor 4 is thin (640 views on 7 active days).

**Sessions.** Data-driven threshold from a two-component Gaussian mixture on log gaps: 123 seconds (component means 5.8 s and 78.3 s). The fixed 105 s rule gives a similar split (6,850 versus 6,020 sessions) and is kept as robustness definition.

**Zero gaps.** 10.1 percent of views are logged in the same second as the next, different video. Timestamps have one-second resolution, and bursts of up to eight videos per second show that many are logging artefacts. They are concentrated in donor 12 (33.1 percent of views, against 1.7 to 8.0 percent for the other donors). Decision: share watched is missing for zero-gap views in the main measure; `share_watched_incl0` (zero gaps = 0) is the robustness version. The decision matters mainly for donor 12 (mean share watched 0.42 versus 0.28); for the other donors the difference is 1 to 3 percentage points, and the branded-versus-other contrast holds in both versions.

**Attention measure.** Share watched is defined for 95,832 views (62.1 percent). It is undefined for unavailable videos, dark posts (no duration), photo carousels (duration 0), the last view of each session and zero gaps. Capped at 1; 15.6 percent of defined views loop past 100 percent (`replay`). Distribution is U-shaped (many very short views and a large mass at full completion), mean 0.40, median 0.25.

**Branded content: platform signals replace the hashtag dictionary as main measure.** `branded` = dark post (status 10240) OR TikTok `isAd` flag OR disclosure in hashtags/description. Views: 12,868 dark posts, 11,186 `isAd`, 888 disclosure (739 of which also `isAd`); 24,203 branded views in total, 15.7 percent. The hashtag/description disclosure alone would have found 3.7 percent of branded views. Chapter 3 section on branded content must be rewritten accordingly.

**Engagement outcome.** Likes, saves and shares are attributed to the most recent view of the same video by the same donor at or before the event, within one hour. Matched in the window: 6,572 likes, 820 saves, 1,469 shares. Donor 12's like list (capped at 6,000) only starts on 1 September 2026, so their likes in the window are missing (set to NA, not zero); donor 12 also has no favourites table. Donor 12 therefore has no usable engagement outcome. Engagement rate: 6.5 percent of views with complete likes.

**Usage intensity.** Mean of z-scores of sessions per day, minutes per day and average session length over the 60 days. Component correlations across donors: 0.80, 0.82, 0.35 (sessions per day and session length capture different things).

**Donor 12 is the main data-quality concern**: highest unavailability (21 percent of views), zero-gap artefacts (33 percent), no like or save data in the window, and the second-highest usage intensity. Every main result should be checked with donor 12 excluded.

**Descriptive pattern, not a test.** In 9 of 10 donors branded content is watched to a lower share than other content (overall 0.26 versus 0.42); donor 12 is the exception. With 10 donors, donor-level correlations are descriptive only; hypotheses are tested at view level with mixed models (notebook 05).

## Provisional models for the data presentation (notebook 05)

**Status.** Provisional. Notebook 05 exists to show preliminary results on 6 November 2026 meeting; the final models will be rebuilt once the window, usage index and outcome are decided with the supervisor.

**Design.** Views nested in donors, random intercept per donor (statsmodels MixedLM, REML, Powell optimiser: the default L-BFGS optimiser collapsed the donor variance to zero). Share watched in percentage points, usage intensity standardised across donors, engagement as a linear probability (0 or 100) so coefficients read as percentage points. H2 also estimated as a logistic model with donor fixed effects. H4 = a (H1 without donor 12) times b, Monte Carlo interval with 20,000 draws, seed 2026.

**Results on pilot_60d (associations only).**
- Variance of share watched: 6.0 percent between donors, 9.5 percent between sessions; most variation is from video to video.
- H1: usage intensity +4.1 points per SD (95% CI -1.0 to 9.2), opposite to the expected sign and not distinguishable from zero; same picture in all robustness checks (without donor 12, 105 s sessions, zero gaps as 0, replays to 200). Exploratory within-donor version (minutes per day in the previous 7 days, relative to the donor's own average): -0.18 points per SD (p = 0.054), expected sign but very small.
- Branded content is watched 21 points less than other content of the same length; the gap is about 2 points smaller per SD of usage intensity.
- H2: branded views watched 10 points more than the donor's usual are 1.3 points more likely to be liked, saved or shared (logit odds ratio 1.49). Caveat: engaging keeps the donor on the video longer, so part of this is mechanical.
- H3: usage intensity -0.2 points (CI -3.3 to 2.9): no association.
- H4: indirect association 1.1 points (CI -1.6 to 5.3) with the between-donor b-path; not distinguishable from zero and, given H1, not in the expected (negative) direction.
- Only 250 engagements with branded content (2.75 percent of 9,098 branded views with share watched, 9 donors, two donors with none).

**Open questions for the supervisor.** Number of donors and reliance on within-donor variation; operationalisation and window of usage intensity; dark posts (the ads themselves) have no share watched; timing overlap between engagement and share watched; donor 12; sessions as a third level.

## 13 November 2026: enrichment of the full donation history

**Decision.** Enrich every unique video in the browsing history (705,999 videos, 16 June 2025 to 18 October 2026), not only a window.

**Reason.** The pilot windows were a time constraint before the 6 November presentation, not a design choice. Having all videos enriched keeps every window option open (common window, longer donor-specific periods, robustness checks outside the common window) and avoids a second collection round later.

**Order.** `notebooks/02b_full_history_seeds.ipynb` writes `data_enriched/seeds_full.json` in two priority blocks: (1) the 227,444 videos seen in the full common window 19 April to 23 August 2026, (2) the 478,555 videos seen only outside it. Most-viewed first inside each block. If the collection is blocked or stopped early, the candidate analysis window is complete first. The 122,963 videos enriched in the pilot rounds are skipped, not requested again.

**Expected duration.** About 34 hours for the rest of the common window (104,481 videos) and about 155 hours for priority 2, at 3.5 seconds per video per collector with three collectors in parallel (`output/seeds_full_overview.csv`).

**Known limitations to report.** Videos are collected months after they were watched; older videos are more likely to be deleted or private, so the share of unavailable videos is expected to rise with view age, and engagement counts (plays, likes) reflect the collection date, not the viewing date. Collection dates are stored per record (`fetched_at`). Donors are observed over different periods, so analyses outside the common window are not balanced across donors.

**Faster collector (13 November 2026).** Following the supervisor's note "Speeding Up TikTok Metadata Scraping" (6 November 2026), the full run uses `src/enrich_fast.py` instead of three copies of `src/enrich_pilot.py`. Adopted: one process with 8 threads and one kept-alive connection pool; an adaptive shared delay (starts at 0.25 s, minus 0.02 s per success, times 1.6 and a 5 s pause after a failed page load, ceiling 8 s); chunks of 1,000 handled as each request finishes; technical errors retried in later runs but given up after 3 runs. Already in place and kept: unique video IDs, dead videos (not available, dark posts) never retried, append-only output, skipping of all videos finished in any earlier file. Added beyond the note: 50 failed page loads in a row are treated as a TikTok block; the run stops and those errors are logged separately (`blocked_log_full.jsonl`) so a block does not make videos count as given up. Not adopted: the note's CSV output and its rule that every loaded page without a video is "unavailable" (the pilot status codes, including dark post 10240, are kept so notebook 04 works unchanged). Request headers and parsing match pyktok 0.0.31, so the full-run records are comparable with the pilot records.

**Automatic pause after a block (14 November 2026).** The first full run collected 20,000 videos in about 1.5 hours (3.8 videos per second with 8 workers) and was then blocked by TikTok (312 failed page loads in a row), after which it stopped until restarted manually. `src/enrich_fast.py` now waits 60 minutes after a block, puts the blocked videos back at the front of the queue, and continues; it stops only after 6 blocks in a row without a successful chunk in between. Blocked attempts are still logged separately and do not count towards giving up on a video.
