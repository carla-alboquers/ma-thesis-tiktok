# Open questions and decisions to confirm (data presentation, 6 November 2026)

Everything below was checked against the data on 5 November 2026 (pilot window 20 April to 18 June 2026, 10 donors, unless stated otherwise). Items marked **[confirm]** are decisions already taken that the supervisor should approve; **[open]** are questions without an answer yet; **[flag]** are inconsistencies found in the process.

## A. Sample and observation window

**A1 [open] Final window: is "the full 127 days" the right window?**
- The 127-day window (19 April to 23 August 2026) was defined on 1 November as "the days on which all donors are observed". Its end date, 23 August, is **donor 20's last view**. Donor 20 has since been dropped (no views from March to June 2026). **[flag]** So 23 August no longer has a reason.
- Without donors 2 and 20, the last day on which all 10 remaining donors are observed is set by **donor 7 (last view 8 September 2026, 23:07 UTC)**. The common window for the 10 donors is therefore **20 April to 7 September 2026 (141 full days)**.
- 19 April is not a full day: donor 14's history starts 19 April at 14:59 UTC. The window should start on 20 April. **[flag]**
- Videos still to enrich (beyond the 122,986 already done): 20 April to 23 August, about 100,600 videos; 20 April to 7 September, about 122,200 videos. Rounds 1 and 2 (about 60,000 videos each) each took about 12 hours with three collectors (file timestamps), so 141 days means roughly one full day of collection. Chapter 4 is due for the 20 November meeting, so this is feasible.
- Caveat to state: videos are enriched in November 2026, months after viewing. Older views may have more deleted videos; this is not yet checked.
- **Question for Javier:** 20 April to 23 August (126 days) or 20 April to 7 September (141 days)?

**A2 [confirm] 10 donors.** Donor 2 (72 views in the pilot window) is below the 200-view minimum; donor 20 has no views in the window. No more donations are coming. The minimum of 200 views per donor is our own choice (no source); confirm.

**A3 [open] Donor 12: keep or drop?** Facts:
- 33.1 percent zero gaps (other donors 1.7 to 8.0 percent): many views logged in the same second as the next one.
- 21 percent of views are videos no longer online (highest of all donors).
- Like list starts 1 September 2026 (capped at 6,000), so **no likes for any window before September**; no favourites (saves) table at all; only 5 shares in the share history.
- Second-highest usage intensity (96 minutes per day).
- The only donor who watches branded content to a higher share than other content.
- Current handling: kept in H1 (results unchanged without donor 12), automatically excluded from H2 to H4 (no engagement outcome).
- **Question:** keep in H1 with a robustness check (current), or drop from all analyses for one consistent sample?

**A4 [open] Donor 4 is thin.** 640 views on 7 active days in the 60-day window (2,028 views in the 127-day window). Only 7 likes in the whole like list (last one December 2025), so donor 4 has zero likes in the window; we cannot tell whether that is real or an export gap. Keep with a robustness check?

## B. Usage intensity

**B1 [flag] The index in the code differs from the index in Chapter 2.** Chapter 2 (draft of 20 September) defines usage intensity with four indicators: session frequency, average session duration, late-night usage share and longest uninterrupted run. Notebook 04 uses three: sessions per day, minutes per day and average session length. Late-night share is computed but not in the index; longest run is not computed. Across the 10 donors, sessions per day and minutes per day correlate 0.80, minutes per day and session length 0.82, sessions per day and session length 0.35. One version must be chosen and the chapter and code aligned. Chapter 2 also still has a [SOURCE NEEDED] for late-night share and longest run.

**B2 [open] Use variation within donors (Carla's proposal).** With no new donors, a usage intensity score per donor gives only 10 data points for H1 and H3, and only 6.0 percent of the variance in share watched is between donors. Proposal: measure usage intensity per donor per week (or over the previous 7 days) and split it into the donor's average (between) and the week-to-week deviation (within). With 141 days that is about 20 weeks for each of the 10 donors. It still matches the plain macro definition Javier asked for (how much and how often a user uses TikTok, measured across days and sessions, not within a session). Provisional result of the 7-day version: minus 0.18 percentage points of share watched per SD of within-donor usage (p = 0.054). **Question:** is a time-varying usage intensity acceptable for H1 and H3?

**B3 [flag] Usage intensity and share watched come from the same gaps.** Minutes per day and session length are built from the time between views, and share watched is also built from the time between views. Javier earlier flagged shared measurement between constructs. Using the previous week's usage for the current week's views (B2) reduces this overlap. To discuss.

**B4 [confirm] Time zone.** All timestamps are converted to Europe/Amsterdam. App languages in the settings are English (8 donors), Spanish (donor 11) and Dutch (donor 7); common hashtags include Spanish and Italian ones (#parati, #perte). If any donor lived outside Central European Time, their hour-of-day and late-night measures shift. **Question:** does Javier know where the donors live?

## C. Attention (share watched)

**C1 [confirm] Definition.** Share watched = time until the next view / video duration, capped at 100 percent, replay flag above 100 percent (15.6 percent of views). Assumptions: the browsing timestamp marks the start of viewing, and the user keeps watching until the next video. Pauses, reading comments or leaving the app inflate it.

**C2 [confirm] Where share watched is missing (37.9 percent of views):** videos no longer online 12.5 percent, dark posts 8.3 percent, photo carousels 7.6 percent, zero gaps 6.4 percent, last view of a session 3.0 percent, plus 72 videos with duration 0 and 69 enrichment errors.

**C3 [confirm] Zero gaps.** 10.1 percent of views have a gap of 0 seconds (counted before the session-end and missing-duration exclusions). Main measure: missing; robustness: counted as 0 percent. The H1 result does not change.

**C4 [open] Dark posts (the ads themselves).** 12,868 views (8.3 percent), 5,322 videos. TikTok returns no duration or metadata, so share watched cannot be computed. They are seen 2.4 times per video on average against 1.2 for other videos; 70 of the 110 donor-video pairs seen 10 or more times are dark posts. In 11,212 dark-post views with a known engagement outcome there are 0 likes, 5 saves and 0 shares. Options:
1. Keep them as branded exposure but outside the attention models (current).
2. Use time on the ad in seconds (not share) as the attention measure for branded content.
3. Study ad repetition (frequency) as an exploratory analysis.
- **Question:** which option? And are likes on dark posts possible at all, or are they not exported?

**C5 [open] Photo carousels.** 11,743 views (7.6 percent). Duration is 0, so share watched is undefined; they are excluded now. 3.2 percent of carousel views are branded; 7.0 percent are liked, saved or shared (6.5 percent for other views). Options: keep excluded, or use seconds on the post. **Question:** which?

**C6 [open] Timestamp meaning.** Of the likes in the window, 68 have no view in the hour before them, but a view of the same video logged up to one hour **after** the like; for 26 more, the only view is logged more than one hour after. This suggests the browsing timestamp may sometimes be logged later than the start of viewing. If so, share watched is shifted. Small, but worth asking whether Javier knows how TikTok logs it.

## D. Branded content

**D1 [flag] Chapter 3 says hashtag dictionary; the data say platform signals.** Branded = dark post OR TikTok's `isAd` flag OR disclosure in hashtags or description. In the pilot window: 12,868 dark-post views, 11,186 `isAd` views, 888 disclosure views (739 of them also `isAd`); 24,203 branded views (15.7 percent). Disclosure alone would find 3.7 percent of branded views. Chapter 3 must be rewritten.

**D2 [flag] Manual check not done.** Chapter 3 promises a manual check of 100 flagged and 100 unflagged videos. Not done yet.

**D3 [open] Meaning of `isAd`.** It is a field in TikTok's page data, read through Pyktok, with no official documentation that we have. `adAuthorization` (creator videos authorised for ads) is stored but not used. **Question:** is `isAd` acceptable as a branded flag without documentation, after the manual check?

**D4 [flag] "Branded" means different things in different analyses.** Dark posts have no share watched, so in H1, H2 and H4 "branded" is mostly `isAd` and disclosure videos, not dark posts. This must be stated.

## E. Engagement outcome

**E1 [confirm] Matching.** A like, save or share counts for the most recent view of the same video by the same donor in the hour before it. Matched in the pilot window: likes 6,572 of 6,673 (98.5 percent), saves 820 of 834 (98.3 percent), share rows 1,469 of 1,538 (95.5 percent). Unmatched events are mostly views logged after the event (C6); 7 likes and 1 share are of videos that are not in the browsing history at all.

**E2 [flag] Share counts.** The decision log reports 1,469 shares matched. That is share events (sharing one video to several chats counts several times); 1,039 views have at least one share. Both are correct; the thesis should use views.

**E3 [open] Share history looks incomplete.** Each donor's share history starts at a different date between 13 March and 15 June 2026. Donor 9 has 13 shares in the share history, but the activity summary reports 7,186 videos shared since registration; donor 5 has 1,627 against 39,230. So the share history seems to cover only a recent period. For donors 4, 9, 12, 13 and 14 it starts after 20 April (22 April, 28 May, 15 June, 30 April and 21 April), so shares are incomplete for the start of the window for at least donors 9, 12 and 13. **Question:** use likes and saves only, with shares as robustness?

**E4 [confirm] Like cap.** The like list holds at most 6,000 likes; 7 donors are at the cap. For all donors except donor 12 the oldest like predates 20 April, so likes are complete in the window for 8 of 10 donors (donor 12 missing, donor 4 has none). Saves are not capped. Comments have no video link and cannot be used.

**E5 [flag] Outcome definition differs from the framework.** The conceptual framework says ad engagement response is measured "relative to the user's own baseline". The code uses a yes/no per view (liked, saved or shared); the donor's baseline enters through the donor intercept and the within-donor split. Confirm this is what is meant.

**E6 [open] Few engagements with branded content.** 250 engagements in 9,098 branded views with share watched (2.75 percent), across 9 donors; donors 4 and 13 have none. This is the feasibility risk named in Chapter 3. The fallback (all views, branded as moderator) is in notebook 05.

**E7 [open] H2 partly mechanical.** Liking or sharing keeps the donor on the video longer, which raises share watched. Options: subtract a few seconds per engagement action, or present H2 as an upper bound.

## F. Models

**F1 [open] H1 has the opposite sign.** Plus 4.1 percentage points per SD (95 percent CI minus 1.0 to 9.2), the same in all robustness checks. With 10 donors this cannot be called a finding either way. How to report it?

**F2 [flag] Model choices differ from Chapter 3.** Chapter 3 plans a logistic mixed model for H2 and H3; notebook 05 uses a linear probability mixed model plus a logistic model with donor fixed effects. To decide.

**F3 [open] H4 b-path.** Between-donor (Chapter 3 design; 9 data points) or within-donor coefficient.

**F4 [open] Sessions as third level.** 9.5 percent of the variance in share watched is between sessions (donor differences included), 6.0 percent between donors.

**F5 [flag] Estimation detail.** The default optimiser set the donor variance to zero; notebook 05 uses Powell. Final models should be checked with a second optimiser or package.

## G. Other

- **G1 [flag]** Video metadata (play counts, availability) is from November 2026, not from the moment of viewing.
- **G2 [open]** Ethics review: still open from the October decision list.
- **G3 [flag]** Notebook 02's text still describes the 30-day pilot and file names `seeds_pilot.json` / `browsing_pilot.csv`; the code writes `seeds_<label>.json`. To clean up.
- **G4 [idea]** The activity summary has "videos watched to the end since account registration" for 8 donors. It covers a different period, so it cannot validate share watched directly, but it could be mentioned as a TikTok-side measure of completion.
- **G5 [flag]** Settings are a snapshot at export: donor 12 has a daily screen-time limit set to 30 (unit not stated) and averaged 96 minutes per day; donor 8 has a limit of 60 and averaged 42, and has personalised ads switched off. We do not know when these settings were made.
