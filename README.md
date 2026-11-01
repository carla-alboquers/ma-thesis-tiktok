# TikTok usage, attentional engagement and ad response

MSc Marketing Analytics thesis, Tilburg University (TiSEM), Fall 2026.
Author: Carla Alboquers Coll.

The thesis studies how TikTok usage intensity relates to momentary attentional
engagement and to ad engagement response, using 12 enriched TikTok data donations.
All findings are framed as predictive associations, not causal effects.

## Data
The raw donations (TikTok "Download your data" exports) are **not** included in this
repository for privacy reasons. Video metadata is collected with Pyktok
(github.com/dfreelon/pyktok).

## Folder structure
- `raw data/`       the 12 donation files as received (read-only, ignored by Git)
- `notebooks/`      numbered analysis notebooks, run in order
- `src/`            reusable Python functions imported by the notebooks
- `data_clean/`     tidy tables built from the raw donations (ignored by Git)
- `data_enriched/`  Pyktok output (ignored by Git)
- `output/`         figures and tables used in the thesis

## Setup
Open `notebooks/00_setup.ipynb` in Jupyter and run all cells. It installs the
packages into the Python that Jupyter uses and writes `requirements.txt`.
