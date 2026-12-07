# TikTok Usage Intensity, Share Watched and Engagement with Branded Content: Evidence from Data Donations

MSc thesis in Marketing Analytics, Tilburg School of Economics and Management (TiSEM), Tilburg University, Fall 2026.

- Author: Carla Alboquers Coll (SNR 2104149)
- Supervisor: Javier Torralba Flores
- Second reader: Shrabastee Banerjee

## About the study
The thesis examines whether TikTok usage intensity in the previous week is associated with
share watched (the share of a video's length that a user watches before moving on, a
behavioural proxy for attention), and whether share watched is in turn associated with
engagement with branded content (liking or saving a branded video). It also tests whether
share watched mediates the association between usage intensity and engagement.

The data are 12 TikTok data donations (957,318 video views after removing logging duplicates),
enriched with video metadata collected with Pyktok. The models compare each donor with
themselves across weeks and use 10 of the 12 donors (donors 2 and 4 used TikTok for less than
one minute per day and are left out of the models, but kept in the cleaned data).
All findings are framed as predictive associations, not causal effects.

## Data
The data are **not** included in this repository: they contain personal data (GDPR) and are
too large for GitHub. The raw, enriched and cleaned data are handed in separately to the
supervisor and the second reader. To reproduce the analysis, place them in the project folder
as follows:

- `raw data/master-2/`  the 12 anonymised donation files as received (`master_2104149_<donor>.json`)
- `data_enriched/`      the Pyktok output (video metadata) and the seed files
- `data_clean/`         the tables built from the donations, including the analysis file

These folders, and the files in `output/`, are listed in `.gitignore`.

## Folder structure
- `notebooks/`  Python notebooks for data collection and data preparation, numbered in run order
- `src/`        Python scripts for the long Pyktok collection runs
- `analysis/`   R script that estimates the models
- `output/`     tables and figures written by the notebooks and the R script

## Pipeline
Run the steps in this order, with the project folder as the working directory.

**1. Data collection (Python)**

| Step | What it does | Main output |
|---|---|---|
| `01_load_and_inspect` | loads the 12 donation files into one table per data type and adds a donor number | `data_clean/*.csv`, `data_enriched/seeds.json` |
| `02_pilot_window_and_seeds` | removes logging duplicates and lists the videos for the first (pilot) collection rounds | `data_enriched/seeds_pilot_30d.json`, `seeds_pilot_60d.json` |
| `02b_full_history_seeds` | lists all remaining videos of the full watch history | `data_enriched/seeds_full.json` |
| `03_enrich_pyktok` | collects the video metadata with Pyktok (the long runs use `src/enrich_pilot.py` and `src/enrich_fast.py`) | `data_enriched/videos_*.jsonl` |

The metadata collection took about 57 hours. To reproduce the analysis, use the handed-in
`data_enriched/` folder instead of collecting the metadata again.

**2. Data preparation (Python)**

| Step | What it does | Main output |
|---|---|---|
| `10_clean_views` | one row per video view, with the video metadata | `data_clean/views_clean.csv` |
| `11_sessions_share_watched` | viewing sessions (new session after a gap of more than 105 seconds) and share watched | `data_clean/views_sessions.csv` |
| `12_branded_engagement` | branded content flag and likes, saves and shares per view | `data_clean/views_full.csv`, `engagement_coverage.csv` |
| `13_usage_intensity` | usage intensity per donor and week (minutes and sessions per day) | `data_clean/usage_weekly.csv`, `usage_donor.csv` |
| `14_codebook` | codebook of the final files | `output/codebook.csv` |
| `15_analysis_file` | one row per view that can enter the models, with the two sample flags | `data_clean/analysis_views.csv` |
| `16_descriptives` | descriptive tables and figures of the two samples | `output/table_descriptives.csv`, `table_donors.csv`, `figure_share_watched.png`, `figure_weekly_usage.png` |

**3. Analysis (R)**

`analysis/20_models.R` reads `data_clean/analysis_views.csv` and estimates the models with
standard errors clustered by donor-week.

| Output file | Content | In the thesis |
|---|---|---|
| `table_model1.csv` | Model 1: linear regression of share watched (H1) | Table 3 |
| `table_model2.csv` | Model 2: logistic regression of engagement with branded content (H2, H3) | Table 4 |
| `table_model1_h4.csv` | Model 1 on the Model 2 sample, first path of the mediation (H4) | Table 5 |
| `table_robust_a_model1_sessions.csv`, `table_robust_a_model2_sessions.csv` | sessions per day instead of minutes per day | Appendix D |
| `table_robust_b_model2_shares.csv` | shares added to the dependent variable | Appendix D |
| `table_robust_c_model1_12donors.csv` | Model 1 with all 12 donors | Appendix D |
| `plot_model1_histogram.png`, `plot_model1_residuals.png` | residual checks of Model 1 | not reported |

The descriptive statistics (Table C1) come from `output/table_descriptives.csv`, Figure 2 from
`output/figure_share_watched.png`, and the codebook in Appendix B from `output/codebook.csv`.

## Setup
- Python 3.13.5 (Anaconda, macOS): `pip install -r requirements.txt`
- R 4.5.1: `install.packages(c("sandwich", "lmtest", "car"))`
