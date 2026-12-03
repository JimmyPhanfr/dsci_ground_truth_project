# ground-truth-soc

The Sprint 3 tuned random forest from the Ground Truth capstone, packaged so it can be trained once, saved to a file, and used to score new control/treatment comparisons without the notebook.

See [MODEL_CARD.md](MODEL_CARD.md) for intended use, training data, evaluation and limitations.

The model predicts `target_b_soc_diff`, the change in soil organic carbon (treatment SOC minus control SOC, in SOC %) when a plot moves from the control practices to the treatment practices. It only uses information known before the practice is applied: control-plot soil, site climate, and the two sets of practices. Treatment-plot SOC, texture and bulk density are never inputs.

## Install

```bash
pip install -e .            # from this folder
pip install -e ".[dev]"     # adds pytest
```

Needs Python 3.10+, numpy, pandas, scikit-learn 1.4+ and joblib. The training data is not included; point the trainer at your copy of `ml_ready_datasets/ml_dataset3.csv`.

## Train and save

```bash
gt-train --data ml_ready_datasets/ml_dataset3.csv --out ground_truth_rf.joblib
```

This does two things. First it repeats the notebook's final check: fit on the 52 development sites, score once on the 26 held-out sites, and print R², MAE, RMSE and direction AUC next to the predict-zero baseline. Then it refits on all 771 cleaned rows and saves that model, since that is the one you want for scoring new data.

Use `--fit-on dev` to save the development-only model instead. That is the exact model the holdout numbers describe, which is handy if you want the showcase figures to line up with a specific file.

The holdout numbers are stored inside the model file, so you can always look them up later:

```bash
gt-predict --model ground_truth_rf.joblib --info
```

## Predict

From the command line, with a CSV in the same column format as `ml_dataset3.csv` (extra columns are ignored and copied through):

```bash
gt-predict --model ground_truth_rf.joblib --input examples/new_comparisons.csv --output preds.csv
```

From Python:

```python
import ground_truth_soc as gt

bundle = gt.load("ground_truth_rf.joblib")
preds = gt.predict(bundle, df)          # DataFrame, dict, or list of dicts
bundle["metadata"]["holdout_check"]     # scores from training time
```

## Input columns

Each row needs these 28 columns:

- `comparisontype`
- `control_b_soc`, `control_b_silt`, `control_b_clay`, `control_bd_2mm`
- `site_precip`, `site_mean_temp`, `site_elevation`
- for both `control_` and `treatment_`: `eu_tillage`, `eu_cover_crops`, `eu_crop_rot`, `eu_crop_cat`, `eu_residue`, `eu_irrigation`, `eu_nutr_type`, `cash_crop_ct`, `cover_crop_ct`, `perennial_ct`

A missing column raises an error that names it. Trailing spaces in category values are stripped, the same way the notebook does it. A comparison type the model never saw in training is treated as `other`. An unrecognized tillage, residue or rotation value becomes a missing value, which scikit-learn's random forest can handle, but the prediction for that row is less trustworthy.

## What's inside

```
src/ground_truth_soc/
  features.py   loading, de-duplication, holdout split, compact features
  model.py      pipeline, tuned RF params, train / save / load / predict
  cli.py        gt-train and gt-predict
tests/          synthetic-data tests, including a check against the notebook code
notebooks/      the original Sprint 3 notebook
examples/       a 5-row input file (synthetic values, for format only)
```

The saved file is a joblib dict with two keys. `pipeline` is a single scikit-learn Pipeline (feature builder, one-hot encoder for `comparisontype`, random forest) that takes raw rows. `metadata` records the parameters, feature list, required columns, training rows and sites, holdout scores, random-forest feature importances, and the scikit-learn and Python versions. Loading under a different scikit-learn version prints a warning, since pickled forests aren't guaranteed to behave the same across versions.

## Model details

Random forest, 300 trees, `max_depth=11`, `min_samples_leaf=1`, `max_features≈0.105`, `random_state=42`, from the best of 50 Optuna trials on the compact feature set (results/best_params.json in the notebook run). Target is the raw SOC difference; the lnRR target lost in tuning.

The 23 compact features are control SOC, silt, clay and bulk density; site precipitation, temperature and elevation; four derived soil/climate terms (fine fraction, an aridity proxy, SOC per fine fraction, SOC times precipitation); treatment-minus-control changes in tillage, residue removal, rotation length, cover crop, organic input, no fertilizer, perennial system and total crop count; the number of practices changed; treatment organic input and tillage level; and the comparison type.

Holdout results from the notebook (fit on development sites, 26 held-out sites, 175 rows):

| model | R² | 95% site-bootstrap CI | MAE | RMSE |
|---|---|---|---|---|
| predict zero | -0.005 | | 0.195 | 0.269 |
| tuned RF | 0.196 | 0.068 to 0.279 | 0.182 | 0.240 |

The tuned RF beat predicting zero in all 2000 site resamples and at 17 of 26 held-out sites, with direction AUC 0.71 and within-site Spearman 0.52. Retrained with this package on the same data, it scores R² 0.195 (CI 0.050 to 0.285), MAE 0.181, RMSE 0.240 and beats zero at 18 of 26 sites. MODEL_CARD.md has the full comparison and a breakdown by comparison type.

## Limitations

These numbers come from 78 sites. Under site-grouped cross-validation on the development data, the untuned models did no better than predicting zero, and the 0.196 holdout R² rests on one split of 26 sites, so expect real performance on new sites to land somewhere in that wide interval. The model is better at ranking practices within a site and at getting the sign right than at predicting the size of the change. Some SHAP effects reflect individual sites rather than practices; the notebook notes that the positive residue-removal effect comes mostly from USMO02.

## Differences from the notebook

Two small ones, both deliberate:

1. The notebook decided which comparison types count as rare by counting rows in whatever frame it was handed, so the held-out sites were collapsed using their own counts. The package learns the list once from training data and reuses it at prediction time. Because of this, rerunning the holdout check here may give slightly different numbers than the table above.
2. The `cmp_*` indicator columns from de-duplication aren't built, since the compact feature set never used them. De-duplication still keeps the first row of each (site, control, treatment) pair, so the cleaned data is the same 771 rows.

`tests/test_package.py` checks that on the same data the package produces exactly the notebook's compact features and the same held-out sites.

## Tests

```bash
cd tests && pytest -q
```
