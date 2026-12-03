# QGIS – Sprint 3 SOC map

Maps the Sprint 3 tuned random forest's results (`target_b_soc_diff`) by site.

| File | What it is |
|---|---|
| `export_for_qgis.py` | Retrains the final RF (Sprint 3 best params), makes out-of-fold + holdout predictions, writes the CSV/GeoJSON below |
| `site_coordinates.csv` | Real lat/lon for all 78 sites (hand-collected input, not generated) |
| `site_results.csv` / `.geojson` | One row per site: actual vs predicted SOC change, model MAE vs predicting zero, climate |
| `comparisons.csv` | One row per control/treatment pair (771) with coordinates and predictions |
| `load_in_qgis.py` | Builds the styled layers inside QGIS (basemap, SOC change, model vs zero, comparisons) |
| `sprint3_soc.qgz` | Saved QGIS project with those layers already styled |

## Regenerate the outputs
Run from the repo root (paths are relative to it):
```
python qgis/export_for_qgis.py
```
Needs `ml_ready_datasets/ml_dataset3.csv`.

## Open the map
- Easiest: open `qgis/sprint3_soc.qgz` in QGIS.
- Or: QGIS → Plugins → Python Console → Show Editor → open `load_in_qgis.py` → Run.
- No QGIS: click `site_results.geojson` on GitHub to see the sites on a map.
