# TikTok usage intensity, share watched and engagement with branded content

MSc Marketing Analytics thesis, Tilburg University (TiSEM), Fall 2026.
Author: Carla Alboquers Coll.

The thesis studies how TikTok usage intensity relates to the share of each video
that users watch (a behavioural proxy for attention) and to their engagement with
branded content, using 12 enriched TikTok data donations.
All findings are framed as predictive associations, not causal effects.

## Data
The raw donations (TikTok "Download your data" exports) are **not** included in this
repository for privacy reasons. Video metadata is collected with Pyktok
(github.com/dfreelon/pyktok).

## Folder structure
- `raw data/`       the 12 donation files as received (read-only, ignored by Git)
- `notebooks/`      numbered notebooks, run in order
- `src/`            Python scripts for the long metadata collection runs
- `data_clean/`     tables built from the raw donations (ignored by Git)
- `data_enriched/`  Pyktok output (ignored by Git)
- `output/`         tables written by the notebooks (ignored by Git)

## Notebooks
Data collection:
- `01_load_and_inspect`         loads the donation files into one table per data type
- `02_pilot_window_and_seeds`   removes exact duplicates and lists the videos for the first collection rounds
- `02b_full_history_seeds`      lists all remaining videos of the full watch history
- `03_enrich_pyktok`            collects the video metadata (long runs: `src/enrich_pilot.py`, `src/enrich_fast.py`)

Dataset:
- `10_clean_views`              one row per video view, with the video metadata
- `11_sessions_share_watched`   sessions and share watched
- `12_branded_engagement`       branded content flags and likes, saves and shares per view
- `13_usage_intensity`          usage intensity per donor and week
- `14_codebook`                 codebook of the final files

## Analysis
The data preparation is done in Python. The models are estimated in R; the script
will be added to this repository.

## Setup
Install the packages with `pip install -r requirements.txt` (Python 3.13, Anaconda).
