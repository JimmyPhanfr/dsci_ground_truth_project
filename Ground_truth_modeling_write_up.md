# Sprint 3 modeling, tuning and validation

Ethan Mote, November 2026. All scripts are in this folder. They are run in numeric order from the repo root.

## Short version

- After cleaning 2 data issues (duplicates and post-treatment data as features), the out-of-the-box Random Forest performed no better than predicting no change in SOC on a held out site.
- Tuning had a positive effect: the tuned XGBoost on 26 held out sites showed R² of 0.21 (MAE 0.185), while the tuned Random Forest achieved R² of 0.06 (MAE 0.206). Predicting no change achieved R² of 0.00 and MAE of 0.195.
- The hold out is small: the 95% site bootstrap CI on XGBoost R² goes from -0.02 to 0.35 and on a third dev set XGBoost performed slightly negative. The tuned RF was positive on all checks but by a small margin. I would report both and would not claim a clear winner.
- The models are better ranking practices within a site (Spearman ρ around 0.4 - 0.5 on held out sites) and predicting the direction of SOC change (AUC around 0.68) than predicting the amount of change. I think this is better for the final report.

## 1. Data issues found in ml_dataset3

Duplicates: 161 of the 932 rows have duplicate (site, treatment, control) combinations with different `comparisontype` values. All other values are identical including the target. This is almost certainly due to the presence of the same `rr_lookup` row for two different comparisontypes. I have removed the duplicate rows and kept one row per (site, treatment, control) combination (771 rows in total). I also created a 0/1 column for each comparisontype (`cmp_*`) so the labels are still available. This does not create data leakage across folds because all duplicate observations are on the same site. However it does create a double-weighting for some comparisons.

Post-treatment data: `train_baseline.py` drops `treatment_b_soc` but retains `treatment_b_sand`, `_silt`, `_clay` and `treatment_bd_2mm`. These are measured on the treatment site at the same time as the SOC that we are trying to predict. This data will not be available when someone asks the question "what is the effect of changing from practice A to practice B?" Specifically bulk density is sensitive to tillage. The difference between bulk density on treatment and control is also correlated with the target by -0.48. The differences in texture between treatment and control (median is about 1.3 percentage points) are primarily due to differences in within-plot soil variation and can account for about 9% of the variability in the target under site-grouped cross-validation. This 9% is a sampling noise in the target and not a practice effect. All models used in the experiments below only use soil from the control site, site climate and practices.

Mirrored observations: 101 pairs of observations exist in both directions (A vs B and B vs A but with a negated target). These are kept because they are on the same site and can teach the model to flip the direction of the effect when switching practices. It is worth noting that these pairs exist.

Other data details: There are trailing spaces in the category values (e.g. `"none "`, `"synthetic "`). These have been stripped. All rows have the same irrigation value on control and treatment so irrigation cannot contribute to the practice effect. 284 of the data points are from Mexican sites (identified as `MX*`) but the project dataset card shows only U.S. sites are used. Either the data or the dataset card needs updating.

## 2. Validation setup

- Holdout: 26 sites (175 observations) are hold out and scored once at the end. Sites are randomly selected, but the 3 largest sites will remain in development so that a single site cannot dominate the test set. The site split is saved in `results/split_sites.json`.
- Development CV: 52 sites (596 observations) using 5-fold `GroupKFold` where groups are sites and fold assignments are fixed. Each experiment is then scored on the same folds.
- Repeats: All feature experiments are run 3 times with different site splits (seeds 42, 7, 2026). The spread across repeats was up to ±0.09 R². This is as large as many of the effect sizes in the experiments.
- Pooled R²: `train_baseline.py` uses a pooled R² across folds. With only a few sites per fold the R² is evaluated against the mean R² across folds in that fold. This results in penalizing the models as they are fit on small data. On the original data the fold mean R² was -0.10 while the pooled R² on out-of-fold predictions was +0.13. I use the pooled R² on out-of-fold predictions as the primary metric and include fold means in the metrics CSVs for comparison purposes with the checkpoint slides.

## 3. Why the baseline didn't look great

| Check (development sites, compact features) | Result |
|---|---|
| RF R², random 5-fold (rows mixed across sites) | 0.62 |
| RF R², site-grouped 5-fold | -0.02 |
| Direction of change (up/down), ROC AUC, site-grouped | 0.62 |
| Within-site rank correlation, regularized RF | 0.30 |

The models fit a site-specific pattern very well but did not transfer that pattern to new sites. Site-grouped evaluation is appropriate. A random split would have shown a misleading R² of 0.6. Some signal was transferred however regarding direction of change and ranking practices within a single site.

## 4. Feature experiments (Random Forest unless noted, 3 repeats)

| Experiment | Pooled R² | MAE |
|---|---|---|
| Predict zero change | -0.005 | 0.244 |
| RF, raw pre-treatment features | -0.035 | 0.254 |
| RF, engineered features (78 cols) | -0.045 | 0.253 |
| RF, compact set (24 cols) | -0.019 | 0.255 |
| Compact + lnRR target | -0.025 | 0.250 |
| Compact + site weights (1/√n) | -0.023 | 0.256 |
| Compact + site weights (1/n) | -0.077 | 0.260 |
| XGBoost compact (defaults) | -0.010 | 0.255 |
| LightGBM compact (defaults) | -0.159 | 0.278 |
| Ridge compact | -0.113 | 0.268 |
| RF with post-treatment columns (reference only) | +0.061 | 0.241 |

Engineered features (in `gt_common.build_features`):
- Tillage disturbance (none < minimum < moderate < intense) and residue removal
- Rotation length and flags for cover crops, legume cover, organic inputs, synthetic inputs, no fertilizer and perennial systems
- Differences of above variables between treatment and control
- A count of the number of practices changed
- Fine fraction (silt + clay), an aridity proxy (precip / (temp + 10)), SOC per unit fine fraction, SOC × precip, SOC × temp and a stock proxy for SOC
- Comparison types with fewer than 30 observations are grouped as "other"

With default settings none of these features have a positive effect. The compact set seemed the most stable so that was used for tuning. Weighting all sites equally (1/n) hurt so larger sites are informative and should not be fully down-weighted.

lnRR is ln(treatment SOC / control SOC). This is the effect size used in meta-analyses of soil data. Predictions are converted back to a change in SOC before scoring so all metrics are reported in units of % change in SOC.

## 5. Hyperparameter tuning

Tuning is performed with Optuna TPE and 50 trials per model (same budget for all three models). The objective is averaged RMSE across two fixed development sets. The target type is tuned as a parameter (diff or lnRR). A third development set is used to check for overfitting to the development sets used in tuning.

| Model | Tuning folds R² | Unseen dev split R² | Target | Key settings |
|---|---|---|---|---|
| RF | +0.029 | +0.056 | lnRR | max_depth 14, max_features 0.18, 500 trees |
| XGBoost | +0.078 | -0.024 | diff | depth 2, lr 0.025, 550 trees, subsample 0.64 |
| LightGBM | +0.047 | -0.096 | diff | 4 leaves, lr 0.028, 400 trees |

All tuners resulted in heavily constrained models. RF had very low `max_features` and small tree depth while LightGBM and XGBoost have either depth of 2 or 4 leaves. This makes sense as flexible models will tend to overfit to the site. Complete tuning information is available in `results/tuning_trials_*.csv` and the chosen parameter is in `results/best_params.json`.

## 6. Final evaluation on held out sites (scored once)

| Model | MAE | RMSE | R² (95% site-bootstrap CI) | Direction AUC | Within-site ρ |
|---|---|---|---|---|---|
| Predict zero change | 0.195 | 0.269 | -0.005 | 0.50 | n/a |
| Team baseline RF (no post-treatment cols) | 0.236 | 0.297 | -0.225 (-0.93 to 0.15) | 0.66 | 0.43 |
| RF tuned | 0.206 | 0.260 | 0.061 (-0.18 to 0.19) | 0.68 | 0.50 |
| XGBoost tuned | 0.185 | 0.238 | 0.213 (-0.02 to 0.35) | 0.68 | 0.42 |
| LightGBM tuned | 0.226 | 0.274 | -0.048 (-0.48 to 0.23) | 0.63 | 0.44 |

Goals from checkpoint: R² > 0, MAE < 0.249 and RMSE < 0.334. The tuned RF and tuned XGBoost achieve all three on the held out sites. It is worth noting that the 0.249 / 0.334 targets were set based on the original 932 row dataset and fold averaged metrics. Predicting zero change also satisfies these on the held out dataset. A more fair target would be to beat the zero change predictor. XGBoost achieves this on 17 of 26 held out sites. Errors by site can be found in `results/holdout_errors_by_site.csv`.

Within-site ρ is only computed for the 9 held out sites that have 5 or more observations.

## 7. What drives the predictions (SHAP, tuned XGBoost)

See `figures/shap_summary.png` and values in `results/shap_importance.csv`

- The amount of carbon already present in the soil is most important. A high ratio of control SOC to fine fraction (`soc_per_fine`, `control_b_soc`, `soc_x_precip`) leads to a lower predicted SOC change. This makes sense as soils rich in carbon have less potential for change because of SOC saturation or due to regression to the mean.
- A high ratio of organic inputs relative to the control has the largest positive effect.
- Wetter sites (aridity proxy) and tillage-disturbance comparisons have a positive effect.
- `d_residue_removed_ord` has a positive effect because more residue is removed → more SOC. This is backwards agronomically. I did a check and found that the "removed much more" rows are dominated by data from USMO02 (10 rows with an average change in SOC of +0.95) while "removed less" rows are dominated by data from USNC03 and USWI01 where SOC decreased. This is a good example for the final report of the effect of an individual site on a feature's apparent effect. Do not present this as a finding related to residue removal.

## 8. Suggestions for Sprint 4

1. Present the problem as ranking and direction ("which of these practices is likely to do best on this farm, and will SOC go up?") in addition to the regression results. The results on the hold out sites are more supportive of this framing than predicting exact changes in SOC.
2. Report both the tuned RF and the tuned XGBoost with the metrics above. Do not use the hold out set to make a choice between the two as this would be another set used for tuning.
3. Incorporate the repeated level data from `soildata.csv`. Right now the data is collapsed over repetitions and the within-treatment variability would show how much of the target is due to measurement noise (which serves as a ceiling for achievable R²).
4. Update the dataset card with the number of unique (site, treatment, control) pairs after deduplication and the U.S. / Mexico scope.
5. A random intercept model (mixed effects with a random intercept per site) would be a natural model for inclusion in the write up as site is the main source of variation.

## Files

| File | What it does |
|---|---|
| `gt_common.py` | loading, deduplication, holdout split, fixed folds, features, lnRR transform, metrics |
| `gt_models.py` | model builders (RF, XGBoost, LightGBM, Ridge, dummies), site weights, CV loop |
| `01_baselines.py` | reference models on the cleaned data, saves the site split |
| `02_feature_experiments.py` | one-change-at-a-time feature experiments, 3 repeats |
| `03_diagnostics.py` | random vs grouped CV, plot-noise check, direction AUC, within-site ranking |
| `04_tune.py` | Optuna tuning, `--trials N` |
| `05_final_eval.py` | held-out scoring, bootstrap CIs, errors by site, SHAP, figures |

All scripts take `--wandb` which will log to the `soil-organic-carbon-prediction` project (first run `wandb login`). Running on a laptop CPU all tuning takes about 7 minutes and all other experiments take less than 2 minutes. Requirements: `pip install -r requirements_modeling.txt`.
