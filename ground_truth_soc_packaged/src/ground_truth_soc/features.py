"""Data loading and the "compact" feature set from the Sprint 3 notebook.

The feature logic is the same as build_features(..., "compact") in
ground_truth_modeling.ipynb, wrapped in a scikit-learn transformer so the
saved model takes raw dataset rows and does its own feature engineering.

One change from the notebook: the list of common comparison types is learned
once at fit time and frozen. The notebook recomputed it on whatever frame it
was given, so the held-out set was collapsed using its own counts.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

TARGET = "target_b_soc_diff"
SEED = 42

PRACTICES = ["eu_tillage", "eu_cover_crops", "eu_crop_rot", "eu_crop_cat",
             "eu_residue", "eu_irrigation", "eu_nutr_type"]
COUNTS = ["cash_crop_ct", "cover_crop_ct", "perennial_ct"]
SITE = ["site_precip", "site_mean_temp", "site_elevation"]
ID_COLS = ["sitecode", "treatmentid_control", "treatmentid_treatment"]

TILLAGE = {"none": 0, "minimum": 1, "moderate": 2, "intense": 3}
RESIDUE = {"none_removed": 0, "partial_removal": 1, "all_removed": 2}
ROTATION = {"1": 1, "2": 2, "3": 3, "greater_than_3": 4, "perennial_or_na": 0}
PERENNIAL_CATS = ["perennial", "woody_perennial", "integrated_row_crop_and_perennial"]

# Raw columns a row needs for prediction. Post-treatment measurements
# (treatment_b_soc, treatment texture and bulk density) are not used.
REQUIRED_COLUMNS = (
    ["comparisontype", "control_b_soc", "control_b_silt", "control_b_clay",
     "control_bd_2mm"]
    + SITE
    + [f"{s}_{p}" for s in ("control", "treatment") for p in PRACTICES]
    + [f"{s}_{c}" for s in ("control", "treatment") for c in COUNTS]
)

COMPACT_FEATURES = [
    "control_b_soc", "control_b_silt", "control_b_clay", "control_bd_2mm",
    *SITE,
    "fine_fraction", "aridity_proxy", "soc_per_fine", "soc_x_precip",
    "d_tillage_ord", "d_residue_removed_ord", "d_rotation_len",
    "d_has_cover_crop", "d_organic_input", "d_no_fertilizer",
    "d_perennial_system", "d_total_crops", "n_practices_changed",
    "treatment_organic_input", "treatment_tillage_ord", "comparisontype",
]
CATEGORICAL = ["comparisontype"]


# ------------------------------------------------------------------ loading
def _strip_strings(df):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
            df[c] = df[c].astype(str).str.strip()  # "none " -> "none"
    return df


def load_raw(path):
    return _strip_strings(pd.read_csv(path))


def dedupe_pairs(df):
    """Keep one row per (site, control, treatment) pair. 161 rows in
    ml_dataset3.csv repeat a pair under a second comparisontype label."""
    return df.drop_duplicates(ID_COLS, keep="first").reset_index(drop=True)


def load_clean(path):
    return dedupe_pairs(load_raw(path))


def split_holdout(df, frac=0.2, seed=SEED):
    """Same whole-site holdout as the notebook (26 sites / 175 rows on the
    cleaned data). The three largest sites always stay in development."""
    rng = np.random.default_rng(seed)
    sizes = df.groupby("sitecode").size()
    big = set(sizes.sort_values(ascending=False).index[:3])
    candidates = [s for s in sizes.index if s not in big]
    rng.shuffle(candidates)
    target_rows, held, n = frac * len(df), [], 0
    for s in candidates:
        if n >= target_rows:
            break
        held.append(s)
        n += sizes[s]
    mask = df["sitecode"].isin(held)
    return df[~mask].reset_index(drop=True), df[mask].reset_index(drop=True)


# ------------------------------------------------------------------ features
def check_columns(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"input is missing required columns: {missing}")


def _side(df, side):
    p = f"{side}_"
    f = pd.DataFrame(index=df.index)
    f["tillage_ord"] = df[p + "eu_tillage"].map(TILLAGE)
    f["residue_removed_ord"] = df[p + "eu_residue"].map(RESIDUE)
    f["rotation_len"] = df[p + "eu_crop_rot"].map(ROTATION)
    f["has_cover_crop"] = (df[p + "eu_cover_crops"] != "none").astype(int)
    f["organic_input"] = df[p + "eu_nutr_type"].isin(
        ["organic", "synthetic_and_organic"]).astype(int)
    f["no_fertilizer"] = (df[p + "eu_nutr_type"] == "none").astype(int)
    f["perennial_system"] = df[p + "eu_crop_cat"].isin(PERENNIAL_CATS).astype(int)
    f["total_crops"] = df[[p + c for c in COUNTS]].sum(axis=1)
    return f


def compact_features(df, common_types):
    """Raw rows -> the 23 compact features, in the notebook's column order."""
    check_columns(df)
    df = _strip_strings(df)
    for s in ("control", "treatment"):
        df[f"{s}_eu_crop_rot"] = df[f"{s}_eu_crop_rot"].astype(str).str.strip()

    c, t = _side(df, "control"), _side(df, "treatment")
    d = t - c
    X = pd.DataFrame(index=df.index)
    for col in ["control_b_soc", "control_b_silt", "control_b_clay",
                "control_bd_2mm", *SITE]:
        X[col] = pd.to_numeric(df[col], errors="coerce")
    X["fine_fraction"] = X["control_b_silt"] + X["control_b_clay"]
    X["aridity_proxy"] = X["site_precip"] / (X["site_mean_temp"] + 10)
    X["soc_per_fine"] = X["control_b_soc"] / (X["fine_fraction"] + 1)
    X["soc_x_precip"] = X["control_b_soc"] * X["site_precip"] / 1000
    for name in ["tillage_ord", "residue_removed_ord", "rotation_len",
                 "has_cover_crop", "organic_input", "no_fertilizer",
                 "perennial_system", "total_crops"]:
        X["d_" + name] = d[name]
    X["n_practices_changed"] = sum(
        (df[f"control_{p}"] != df[f"treatment_{p}"]).astype(int) for p in PRACTICES)
    X["treatment_organic_input"] = t["organic_input"]
    X["treatment_tillage_ord"] = t["tillage_ord"]
    X["comparisontype"] = df["comparisontype"].where(
        df["comparisontype"].isin(common_types), "other")
    return X[COMPACT_FEATURES]


class CompactFeatures(BaseEstimator, TransformerMixin):
    """Learns which comparison types are common (>= rare_min rows) and
    builds the compact feature set from raw rows."""

    def __init__(self, rare_min=30):
        self.rare_min = rare_min

    def fit(self, X, y=None):
        check_columns(X)
        vc = _strip_strings(X[["comparisontype"]])["comparisontype"].value_counts()
        self.common_types_ = sorted(vc[vc >= self.rare_min].index)
        return self

    def transform(self, X):
        return compact_features(X, self.common_types_)
