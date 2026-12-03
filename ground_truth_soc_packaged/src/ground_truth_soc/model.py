"""Build, train, save, load and run the tuned random forest."""

import datetime as _dt
import platform

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from . import __version__
from .features import (CATEGORICAL, COMPACT_FEATURES, REQUIRED_COLUMNS, SEED,
                       TARGET, CompactFeatures, load_clean, split_holdout)

# Best Optuna trial for "rf" in results/best_params.json (Sprint 3, 50 trials,
# compact features, target = SOC difference).
RF_PARAMS = {
    "n_estimators": 300,
    "max_depth": 11,
    "min_samples_leaf": 1,
    "max_features": 0.10543025915717785,
}


def build_pipeline(params=None):
    params = {**RF_PARAMS, **(params or {})}
    encode = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False),
          CATEGORICAL)],
        remainder="passthrough",
    )
    return Pipeline([
        ("features", CompactFeatures()),
        ("pre", encode),
        ("reg", RandomForestRegressor(random_state=SEED, n_jobs=-1, **params)),
    ])


def _scores(y, p):
    return {
        "mae": float(mean_absolute_error(y, p)),
        "rmse": float(np.sqrt(mean_squared_error(y, p))),
        "r2": float(r2_score(y, p)),
    }


def evaluate_holdout(df):
    """Fit on development sites, score once on the held-out sites."""
    dev, hold = split_holdout(df)
    pipe = build_pipeline().fit(dev, dev[TARGET])
    y, p = hold[TARGET].to_numpy(), pipe.predict(hold)
    return {
        "dev_rows": len(dev), "dev_sites": int(dev.sitecode.nunique()),
        "holdout_rows": len(hold), "holdout_sites": int(hold.sitecode.nunique()),
        "model": _scores(y, p),
        "zero_baseline": _scores(y, np.zeros_like(y)),
        "direction_auc": float(roc_auc_score(y > 0, p)),
    }


def train(data_path, fit_on="all"):
    """Returns a bundle dict ready for save().

    fit_on="all": refit on every cleaned row after the holdout check (use this
                  for the showcase / predictions on new data).
    fit_on="dev": keep the model fit on development sites only, which is the
                  exact model the holdout numbers describe.
    """
    if fit_on not in ("all", "dev"):
        raise ValueError("fit_on must be 'all' or 'dev'")
    df = load_clean(data_path)
    holdout = evaluate_holdout(df)
    fit_df = df if fit_on == "all" else split_holdout(df)[0]
    pipe = build_pipeline().fit(fit_df, fit_df[TARGET])

    reg = pipe.named_steps["reg"]
    names = [n.split("__", 1)[1] for n in pipe.named_steps["pre"].get_feature_names_out()]
    importance = (pd.Series(reg.feature_importances_, index=names)
                    .sort_values(ascending=False).round(5).to_dict())
    meta = {
        "package_version": __version__,
        "trained_at": _dt.datetime.now().isoformat(timespec="seconds"),
        "data_file": str(data_path),
        "fit_on": fit_on,
        "train_rows": len(fit_df),
        "train_sites": int(fit_df.sitecode.nunique()),
        "target": TARGET,
        "target_units": "SOC %, treatment minus control",
        "params": RF_PARAMS,
        "features": COMPACT_FEATURES,
        "required_input_columns": REQUIRED_COLUMNS,
        "common_comparison_types": pipe.named_steps["features"].common_types_,
        "holdout_check": holdout,
        "feature_importance": importance,
        "sklearn_version": sklearn.__version__,
        "python_version": platform.python_version(),
    }
    return {"pipeline": pipe, "metadata": meta}


def save(bundle, path):
    joblib.dump(bundle, path, compress=3)


def load(path):
    bundle = joblib.load(path)
    saved = bundle["metadata"]["sklearn_version"]
    if saved != sklearn.__version__:
        import warnings
        warnings.warn(f"model was saved with scikit-learn {saved}, "
                      f"running {sklearn.__version__}; predictions may differ")
    return bundle


def predict(bundle, rows):
    """rows: DataFrame, dict, or list of dicts with REQUIRED_COLUMNS.
    Returns predicted SOC change (treatment - control, SOC %)."""
    if isinstance(rows, dict):
        rows = [rows]
    df = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    return bundle["pipeline"].predict(df)
