# Sprints 4 and 5

Machine Learning Project for DSCI 4350 Fall 2026
Project Members: Jimmy Phan, Andi Covel, Ethan Mote
Sprint 4 and 5 work: Andi Covel

This folder holds the Sprint 4 and Sprint 5 notebooks. They build on the Sprint 3 modeling notebook (`ground_truth_modeling.ipynb` in the project root) and use the same ML ready dataset, `./ml_ready_datasets/ml_dataset3.csv`. For where to get the dataset and how to set up the environment, read the main README in the project root.

The goal is predicting the soil organic carbon (SOC) difference between a treatment plot and its control plot at the same site (`target_b_soc_diff`, treatment − control) from practices, soil and site variables.

TODO: TEST BEFORE FINISHING PROJECT AS THINGS MIGHT CHANGE

## Folder Contents

**sprint4_subgroups_sites_regions/**
`subgroup.site.ipynb`: subgroup inference (which practices change SOC), moderators (which site conditions go with larger gains), per-site models and regional models.

**sprint5_quantization_tuning/**
`quantization.tuning.ipynb`: practice coding (one-hot vs ordinal vs yes/no), quantized target (decrease / little change / increase) and nested tuning of per-site models.

## How to Run the Notebooks

0. Set up the environment (SHOULD BE DONE ALREADY!)
Follow the Project Environment Setup steps in the main README: activate the virtual environment, install requirements.txt and select the "Python (SOC Modeling)" kernel.

1. Make sure the dataset is in place
`ml_dataset3.csv` should be in `./ml_ready_datasets/` in the project root. The Sprint 5 notebook searches the folders above it for the file, so it will find it from inside this folder.

2. Install Optuna (Optional, Sprint 5 only)
Section 4 of the Sprint 5 notebook uses Optuna for tuning. Without it, the notebook falls back to random search and still runs.
$ pip install optuna

3. Run the notebook top to bottom
Open the notebook from its own folder and run all cells in order. Results (CSV tables) are saved to `results/` and figures to `figures/`, next to the notebook.

- Sprint 5 runs on its own. Section 4.2 (nested tuning) takes about 7 minutes.
- Sprint 4 needs the Sprint 3 helper functions (`load_clean`, `split_holdout`, `build_features`, etc.) to be loaded first.
TODO: add a Sprint 3 helper cell to the top of the Sprint 4 notebook, like the one in Sprint 5, so it runs on its own.

Both notebooks use the tuned random forest settings from Sprint 3, which are written into them, so `results/best_params.json` is not required.

## Results Summary

Sprint 3's tuned random forest remains the main model. It is the best option for the real-world case: predicting SOC change at a site with no measurements yet. Sprints 4 and 5 tried regional models, different practice codings and heavily tuned local models, and none of them beat it for new sites.

| Question | Best approach | Result |
|---|---|---|
| SOC change at a new site (no data from that site) | Sprint 3 global tuned RF | best for new sites; not beaten in Sprints 4–5 |
| SOC change at a site that already has some comparisons | Sprint 4 local ridge (confirmed in Sprint 5) | RMSE 0.24 vs 0.33 for the global model on the same sites |
| Direction only (decrease / little change / increase) | Sprint 5 classifiers | quadratic-weighted kappa ≈ 0.2 (weak to fair) |

Sprint 4:
- Tillage disturbance is the one comparison type with a clear SOC gain (about +0.17, or +13%), positive in every region.
- Finer-textured soils go with larger gains, and tillage gains are smaller at warmer sites.
- A few comparisons from a site cut prediction error by about a quarter (RMSE 0.33 → 0.24, better at all 12 large sites).
- No region clearly benefits from its own model. The global model clearly beats predicting zero only in the Midwest.

Sprint 5:
- One-hot coding is slightly better than ordinal or yes/no coding for the random forest, but no coding makes these feature sets predict new sites better than the average.
- Classifiers reach kappa ≈ 0.2 but predict the opposite direction about 20% of the time. Binned regression is less accurate but in the wrong direction only 5% of the time.
- Every tuning round chose ridge. The tuned model ties Sprint 4's RidgeCV (RMSE 0.2405 vs 0.2407), so the simpler model is kept.

Note: the dataset includes 16 sites in Mexico (239 rows) as well as U.S. sites.
