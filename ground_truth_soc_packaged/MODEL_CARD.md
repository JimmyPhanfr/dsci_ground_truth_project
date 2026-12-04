# Model card: Ground Truth SOC change model

## Model details

- Name: ground-truth-soc, version 0.1.0
- Developed by: the Ground Truth team, Data Science Capstone, Georgia State University, Fall 2026. Jimmy Phan, Andi Covel and Ethan Mote. Faculty advisor: Professor Berkay Aydin.
- Date: November 2026
- Type: random forest regressor (scikit-learn), wrapped in a pipeline that does its own feature engineering and one-hot encoding
- Hyperparameters: 300 trees, `max_depth=11`, `min_samples_leaf=1`, `max_features≈0.105`, `random_state=42`. Chosen by the best of 50 Optuna trials (TPE sampler), which minimized pooled out-of-fold RMSE averaged over two site-grouped 5-fold splits.
- Output: predicted change in soil organic carbon, treatment plot minus control plot, in SOC percentage points (`target_b_soc_diff`). Positive means the treatment practices are predicted to hold more SOC than the control.
- Code: `src/ground_truth_soc/`. The model was developed in `ground_truth_modeling.ipynb` (Sprint 3).
## Intended use

The model estimates how soil organic carbon might differ between two management systems at the same site, given the site's climate, the control plot's soil, and the practices in each system (tillage, cover crops, rotation, crop type, residue, irrigation, fertilizer type, crop counts).

Suitable uses:

- Ranking candidate practice changes at one site against each other. This is where the model is strongest (within-site Spearman 0.52 on held-out sites).
- Estimating whether a practice change is more likely to raise or lower SOC (direction AUC 0.71).
- Teaching and research: exploring which site and practice factors relate to SOC change in long-term trials, and showing how site-grouped validation changes the picture compared with random splits.

Out of scope:

- Field-level advice to farmers, or a single basis for management, policy or funding decisions.
- Carbon credit, offset or verification claims. Prediction error is about the same size as many of the effects being predicted.
- Sites unlike the training data: outside the United States and Mexico, under climates or soils missing from the 78 training sites, or on non-agricultural land.
- Predicting absolute SOC, SOC stocks (mass per area), or changes over a particular number of years. The target is a snapshot difference between paired plots sampled at one time.
- Depths other than the sampled surface layer. NAPESHM measured SOC and texture on a composite sample from 0 to 15 cm, and bulk density on cores 7.6 cm deep (Norris et al., 2020).
- Climates, elevations or soils outside the training ranges: annual precipitation 167 to 1543 mm, mean temperature 4 to 25 °C, elevation 12 to 2577 m, control SOC 0.32 to 3.75%, clay 2.6 to 56%, bulk density 0.77 to 1.62 g/cm³.

## Training data

Source: the North American Project to Evaluate Soil Health Measurements (NAPESHM), led by the Soil Health Institute. NAPESHM measured more than 30 soil health indicators at 124 long-term agricultural research sites in the US, Canada and Mexico, comparing conventional systems with soil health systems. Sampling took place in 2019, nearly all of it in spring before planting. The public release on the USDA Ag Data Commons (published July 19, 2024) covers 94 sites in the United States and Mexico, with 508 treatments and 1,453 sampled experimental units.

- Dataset citation: Soil Health Institute. North American Project to Evaluate Soil Health Measurements Dataset. USDA Ag Data Commons, 2024. https://agdatacommons.nal.usda.gov/articles/dataset/North_American_Project_to_Evaluate_Soil_Health_Measurements_Dataset/25632270/1
- Design paper: Norris, C. E., et al. (2020). Introducing the North American project to evaluate soil health measurements. Agronomy Journal.
- Data license: CC BY 4.0

The team turned the raw data into `ml_dataset3.csv` (932 rows, 38 columns). Each row pairs two treatments at the same site, labeled control and treatment, with a `comparisontype` saying which kind of practice difference the pair represents. A single control is compared against up to 9 treatments (median 2).

The direction of a pair depends on its comparison type, and anyone reading predictions needs to know this. In tillage disturbance rows the treatment is always tilled less than the control (129 of 130 rows; one has equal tillage). In residue removal rows the treatment always removes the same amount of residue or less. In cover cropping rows it's the reverse: in all 17 rows where only one plot has a cover crop, it's the control. So a negative prediction for a cover cropping pair means the model expects the plot without the cover crop to hold less SOC. Check the direction for each comparison type before interpreting the sign.

Coverage after cleaning: 78 sites, 62 in the United States (29 states) and 16 in Mexico (10 states). Mexican sites contribute 239 of the 771 rows, and the two largest sites in the data (MXSO03 with 51 rows, MXSO01 with 44) are both in Mexico. The median site has 4.5 rows. Across all rows the target averages +0.022 SOC points (standard deviation 0.326, range -1.40 to +1.70), and 51% of rows are positive.

Cleaning in this package:

- Category values are stripped of trailing spaces (`"none "` → `"none"`).
- 161 rows that repeat the same (site, control, treatment) pair under a second comparison-type label are dropped, so 932 rows become 771 rows from 78 sites.
- Measurements taken on the treatment plot after the practice was applied (treatment SOC, texture, bulk density) are never used as inputs. Using them would leak the answer: a version of the model with those columns scored higher, but it can't be used to predict the effect of a practice before it's applied.

Features: 23 in total, built from 28 raw columns. These are control-plot SOC, silt, clay and bulk density; site precipitation, mean temperature and elevation; four derived soil and climate terms; treatment-minus-control changes in tillage, residue removal, rotation length, cover crop, organic input, no fertilizer, perennial system and total crop count; the number of practices changed; treatment organic input and tillage level; and comparison type. Comparison types with fewer than 30 training rows are grouped as `other`.

The distributed model file is refit on all 771 rows. The model behind the evaluation numbers below was fit on the 596 development rows only.

## Evaluation

### Method

- Holdout: 26 whole sites (175 rows) were set aside before any modeling and scored once, at the end. Holding out whole sites, not random rows, tests what matters: how the model does at a site it has never seen. The three largest sites always stay in development, so no single site dominates the test set.
- Development: the remaining 52 sites (596 rows), with site-grouped 5-fold cross-validation for feature selection and tuning. Feature experiments were averaged over three different fold splits, because one split over about 50 sites moves R² by several points on its own.
- Baseline: predicting zero change. On this target that's a hard baseline to beat, so the main question is whether the model beats it, not whether it clears a fixed threshold.
- Uncertainty: 95% intervals come from resampling held-out sites with replacement, 2000 times.

### Metrics

Held-out sites (26 sites: 21 US, 5 Mexico; 175 rows), model fit on development sites. The first five rows come from the notebook. The last row is this package retrained on the same data (`gt-train --fit-on dev`), which is the model this card describes.

| Model | R² (95% CI) | MAE | RMSE | Direction AUC | Within-site Spearman |
|---|---|---|---|---|---|
| Random Forest (tuned), notebook | 0.1960 (0.068 to 0.279) | 0.1817 | 0.2403 | 0.7060 | 0.5199 |
| XGBoost (tuned), notebook | 0.0535 (-0.379 to 0.237) | 0.2067 | 0.2607 | 0.6203 | 0.3425 |
| LightGBM (tuned), notebook | -0.0476 (-0.479 to 0.226) | 0.2258 | 0.2743 | 0.6330 | 0.4371 |
| Predict zero change | -0.0049 | 0.1951 | 0.2686 | 0.5000 | n/a |
| Baseline Random Forest (100 trees, raw pre-treatment features) | -0.1941 (-0.857 to 0.167) | 0.2342 | 0.2928 | 0.6535 | 0.4169 |
| Random Forest (tuned), this package | 0.195 (0.050 to 0.285) | 0.181 | 0.240 | 0.70 | 0.47 |

The notebook rows are the numbers reported on the CS Showcase poster (Table 1). In short, the tuned RF explained about 20% of the variation in SOC change on unseen sites (R² 0.20, 95% CI 0.07 to 0.28) and cut MAE by 0.013 SOC percentage points compared with predicting zero (0.195 to 0.182).

The packaged model beat predicting zero in 1999 of 2000 bootstrap resamples and had lower error than zero at 18 of the 26 held-out sites. The small differences from the notebook row come from how rare comparison types are grouped (see Caveats). Scoring the holdout the notebook's way with the package model gives R² 0.1964, matching the notebook. The tuned XGBoost and LightGBM models scored higher than the RF during tuning but worse on an unseen split and on the holdout (R² 0.054 and -0.048), so the RF was kept.

Within-site Spearman is the average rank correlation between predicted and actual change at the 9 held-out sites with 5 or more comparisons.

### What the development experiments showed

- With random row-level K-fold the compact RF reached R² 0.62. With site-grouped folds it was -0.015. Most of the apparent signal is the model recognizing sites, not learning practice effects that transfer.
- No untuned model or feature set beat predicting zero under site-grouped cross-validation. The tuned RF reached 0.046 on the tuning folds and 0.076 on a third split not used in tuning.
- The 0.196 holdout R² is above all of those. With only 26 held-out sites, part of that gap is likely luck of the split, and the wide interval reflects this.

### Compute

- Tuning: about 7 minutes on a laptop CPU for all 150 Optuna trials (50 each for the random forest, XGBoost and LightGBM).
- Loading and splitting the data: 0.034 s for all 771 rows.
- Training: 0.232 s to fit the full pipeline on the 596 development rows (about 0.39 ms per row).
- Prediction: 0.052 s to score the 175 held-out rows (about 0.30 ms per row).
- Size: the saved model file (`ground_truth_rf.joblib`) is 2.1 MB. No GPU is needed.

## Factors

Holdout errors for the packaged model, grouped three ways. "Sign accuracy" is the share of rows where the predicted and actual change have the same sign. Groups with only a few sites are noisy, so treat small groups as anecdotes.

By comparison type:

| Comparison type | Rows | Sites | Model MAE | Zero MAE | Sign accuracy |
|---|---|---|---|---|---|
| crop count | 40 | 9 | 0.164 | 0.121 | 0.35 |
| cropping system | 37 | 8 | 0.211 | 0.222 | 0.51 |
| tillage disturbance | 35 | 11 | 0.230 | 0.209 | 0.66 |
| residue removal | 24 | 6 | 0.185 | 0.343 | 0.88 |
| cover cropping | 14 | 6 | 0.124 | 0.151 | 0.71 |
| cropping diversity | 10 | 4 | 0.176 | 0.148 | 0.50 |
| nutrient rate, fertilizer check, grazing, nutrient type | 15 | 7 | 0.093 | 0.128 | 0.67 |

Residue removal is the clearest success: the model gets the sign right 88% of the time and roughly halves the error of predicting zero. Crop count is the clearest failure. Actual changes average -0.06 but the model predicts +0.07 on average, gets the sign right only 35% of the time, and does worse than predicting zero. For tillage disturbance the model usually gets the direction right but misjudges the size, so its MAE ends up a little worse than zero's. Only four comparison types (crop count, cropping system, cropping diversity, tillage disturbance) have 30 or more training rows. The rest are grouped as `other`, so the model can't tell residue, cover crop, nutrient and grazing comparisons apart by label, only by the practice changes themselves.

By country: US held-out sites (21 sites, 96 rows) model MAE 0.193 vs zero 0.213; Mexican held-out sites (5 sites, 79 rows) 0.167 vs 0.174. The model helps a little in both. With five Mexican sites in the holdout, the difference between countries isn't meaningful.

By site precipitation: below 500 mm (6 sites) MAE 0.220 vs 0.234; 500 to 900 mm (8 sites) 0.141 vs 0.145; above 900 mm (12 sites) 0.228 vs 0.257. Gains over zero are small everywhere and slightly larger at wetter sites.

By control-plot clay: below 20% (16 sites) MAE 0.222 vs 0.242; 20 to 35% (8 sites) 0.140 vs 0.163; above 35% (4 sites) 0.165 vs 0.169.

Across sites, the model beats zero at 18 of 26 and loses at 8. A few sites contribute many rows (three sites have 44 to 51 rows each), so site-level results matter more than row counts suggest. Feature importance (mean absolute SHAP on development sites) is led by SOC per fine fraction, the tillage-disturbance comparison type, SOC × precipitation, control SOC and precipitation. Starting soil and climate matter about as much as the practice changes do.

## Ethical considerations and risks

- Misuse as advice: a confident-looking number could be read as a guarantee that a practice will build soil carbon. The errors (MAE about 0.18 SOC percentage points) are similar in size to the effects, so individual predictions should be treated as rough.
- Carbon markets: SOC changes are tied to money through carbon credits. This model has not been validated for that purpose and should not be used for it.
- Geographic coverage: the 78 training sites are long-term research stations in 29 US states and 10 Mexican states. There are no Canadian sites in this dataset, even though NAPESHM included Canada. Research stations are managed more consistently than working farms, and regions with few or no sites will get less reliable predictions.
- Spurious effects: some learned patterns come from individual sites, not practices. For example, more residue removal shows a positive SHAP effect on SOC, which is driven mostly by one site (USMO02) and is not a real agronomic finding. Effects of single features should not be read as causal.
- Personal data: none. The data describe research plots, not people.

## Caveats and recommendations

- Before reading the sign of a prediction, check which plot holds the practice of interest. Pair direction differs by comparison type (see Training data).
- Be most skeptical of crop count comparisons, where the holdout shows the model doing worse than predicting no change.
- Report predictions with their uncertainty. Use the model to compare options and judge direction, not as exact amounts.
- Before using the model in a new region, check that its climate and soils fall within the range of the training sites.
- Retrain and re-evaluate if more NAPESHM sites or later sampling years become available. More sites is the change most likely to improve results.
- If the model is retuned, the current holdout has already been looked at once, so a fresh holdout or nested cross-validation is needed for honest numbers.
- The package learns the list of common comparison types once from training data. The notebook recomputed it on each data frame, so rerunning the holdout check with the package can give slightly different numbers from the table above.
- A model pickled with one scikit-learn version may not load or behave identically under another. The version used is stored in the model file.
