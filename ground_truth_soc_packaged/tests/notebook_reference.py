"""Code copied unchanged from ground_truth_modeling.ipynb (cells 4 to 7).
Used only by the tests to check the package builds identical features."""
import numpy as np
import pandas as pd

DATA_PATH = "./ml_ready_datasets/ml_dataset3.csv"
TARGET = "target_b_soc_diff"
SEED = 42

PRACTICES = ["eu_tillage", "eu_cover_crops", "eu_crop_rot", "eu_crop_cat",
             "eu_residue", "eu_irrigation", "eu_nutr_type"]
COUNTS = ["cash_crop_ct", "cover_crop_ct", "perennial_ct"]
SOIL = ["b_sand", "b_silt", "b_clay", "bd_2mm"]
SITE = ["site_precip", "site_mean_temp", "site_elevation"]

# Measured on the treatment plot at sampling time, i.e. after the practice
# was applied. Not known when you want to predict the effect of a practice.
POST_TREATMENT = ["treatment_b_soc"] + [f"treatment_{s}" for s in SOIL]
ID_COLS = ["sitecode", "treatmentid_control", "treatmentid_treatment"]

# ---------------------------------------------------------------- loading
def load_raw(path=DATA_PATH):
    df = pd.read_csv(path)
    for c in df.columns:
        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
            df[c] = df[c].astype(str).str.strip()  # "none " -> "none"
    return df


def dedupe_pairs(df):
    """161 rows repeat a (site, control, treatment) pair that is already in the
    data under a second comparisontype label. Same numbers, same target. Keep
    one row per pair and record every label it had as indicator columns."""
    key = ID_COLS
    labels = (df.groupby(key)["comparisontype"]
                .apply(lambda s: sorted(set(s))).rename("comparison_labels"))
    out = df.drop_duplicates(key, keep="first").merge(labels, on=key)
    for ct in sorted(df["comparisontype"].unique()):
        out[f"cmp_{ct.replace(' ', '_')}"] = out["comparison_labels"].apply(
            lambda l: int(ct in l))
    return out.drop(columns=["comparison_labels"]).reset_index(drop=True)


def load_clean(path=DATA_PATH, dedupe=True):
    df = load_raw(path)
    return dedupe_pairs(df) if dedupe else df

# ---------------------------------------------------------------- holdout
def split_holdout(df, frac=0.2, seed=SEED):
    """Set aside ~frac of rows, chosen as whole sites, for a single final check.
    Sites are shuffled and added until the row budget is reached. The three
    largest sites are kept in development so one site can't be most of the
    test set."""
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


def make_folds(df, n_splits=5, seed=SEED):
    """Fixed site-grouped folds. Returns an array of fold ids, one per row,
    so every experiment scores on exactly the same splits."""
    gkf = GroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    fold = np.full(len(df), -1)
    for k, (_, va) in enumerate(gkf.split(df, groups=df["sitecode"])):
        fold[va] = k
    return fold

# ---------------------------------------------------------------- features
TILLAGE = {"none": 0, "minimum": 1, "moderate": 2, "intense": 3}
RESIDUE = {"none_removed": 0, "partial_removal": 1, "all_removed": 2}
ROTATION = {"1": 1, "2": 2, "3": 3, "greater_than_3": 4, "perennial_or_na": 0}

# Creates engineered features for one side of the comparison (control or treatment).
# Tillage, residue, and rotation are converted to ordinal values
# Cover crop converted to binary features: has_cover_crop, legume_cover

def _side_features(df, side):
    p = f"{side}_"
    f = pd.DataFrame(index=df.index)
    f[p + "tillage_ord"] = df[p + "eu_tillage"].map(TILLAGE)
    f[p + "residue_removed_ord"] = df[p + "eu_residue"].map(RESIDUE)
    f[p + "rotation_len"] = df[p + "eu_crop_rot"].map(ROTATION)
    f[p + "has_cover_crop"] = (df[p + "eu_cover_crops"] != "none").astype(int)
    f[p + "legume_cover"] = df[p + "eu_cover_crops"].isin(["legume", "mix"]).astype(int)
    f[p + "organic_input"] = df[p + "eu_nutr_type"].isin(
        ["organic", "synthetic_and_organic"]).astype(int)
    f[p + "synthetic_input"] = df[p + "eu_nutr_type"].isin(
        ["synthetic", "synthetic_and_organic"]).astype(int)
    f[p + "no_fertilizer"] = (df[p + "eu_nutr_type"] == "none").astype(int)
    f[p + "perennial_system"] = df[p + "eu_crop_cat"].isin(
        ["perennial", "woody_perennial", "integrated_row_crop_and_perennial"]).astype(int)
    for c in COUNTS:
        f[p + c] = df[p + c]
    f[p + "total_crops"] = df[[p + c for c in COUNTS]].sum(axis=1)
    return f


def build_features(df, feature_set="engineered", rare_min=30):
    """Return (X, categorical_columns).

    feature_set:
      "baseline_original"  every column train_baseline.py used (includes
                           treatment-plot texture and bulk density)
      "pre_treatment_raw"  same, minus the post-treatment measurements
      "engineered"         pre-treatment raw + ordinal/delta/interaction features
      "compact"            a ~20-feature subset of engineered
    """
    cmp_cols = [c for c in df.columns if c.startswith("cmp_")]
    raw_cat = [f"{s}_{p}" for s in ("control", "treatment") for p in PRACTICES]
    raw_num = ([f"control_b_soc"] + [f"control_{s}" for s in SOIL]
               + [f"{s}_{c}" for s in ("control", "treatment") for c in COUNTS] + SITE)

    if feature_set == "baseline_original":
        X = df[["comparisontype"] + raw_cat + raw_num
               + [f"treatment_{s}" for s in SOIL] + cmp_cols].copy()
        return X, ["comparisontype"] + raw_cat

    base = df[["comparisontype"] + raw_cat + raw_num + cmp_cols].copy()
    if feature_set == "pre_treatment_raw":
        return base, ["comparisontype"] + raw_cat

    # rare comparison types -> "other"
    vc = df["comparisontype"].value_counts()
    rare = vc[vc < rare_min].index
    base["comparisontype"] = base["comparisontype"].where(
        ~base["comparisontype"].isin(rare), "other")

    c, t = _side_features(df, "control"), _side_features(df, "treatment")
    delta = pd.DataFrame(index=df.index)
    for col in c.columns:
        name = col.replace("control_", "")
        delta["d_" + name] = t["treatment_" + name] - c[col]
    delta["n_practices_changed"] = sum(
        (df[f"control_{p}"] != df[f"treatment_{p}"]).astype(int) for p in PRACTICES)

    inter = pd.DataFrame(index=df.index)
    inter["fine_fraction"] = df["control_b_silt"] + df["control_b_clay"]
    inter["aridity_proxy"] = df["site_precip"] / (df["site_mean_temp"] + 10)
    inter["soc_x_precip"] = df["control_b_soc"] * df["site_precip"] / 1000
    inter["soc_x_temp"] = df["control_b_soc"] * df["site_mean_temp"]
    inter["soc_per_fine"] = df["control_b_soc"] / (inter["fine_fraction"] + 1)
    inter["soc_stock_proxy"] = df["control_b_soc"] * df["control_bd_2mm"]
    inter["d_tillage_x_precip"] = delta["d_tillage_ord"] * df["site_precip"] / 1000
    inter["d_crops_x_temp"] = delta["d_total_crops"] * df["site_mean_temp"]

    X = pd.concat([base, t.drop(columns=[c for c in t if c in base]), delta, inter], axis=1)
    cats = ["comparisontype"] + raw_cat

    if feature_set == "engineered":
        return X, cats

    if feature_set == "compact":
        keep = (["control_b_soc", "control_b_silt", "control_b_clay", "control_bd_2mm"]
                + SITE + ["fine_fraction", "aridity_proxy", "soc_per_fine",
                          "soc_x_precip", "d_tillage_ord", "d_residue_removed_ord",
                          "d_rotation_len", "d_has_cover_crop", "d_organic_input",
                          "d_no_fertilizer", "d_perennial_system", "d_total_crops",
                          "n_practices_changed", "treatment_organic_input",
                          "treatment_tillage_ord", "comparisontype"])
        return X[keep].copy(), ["comparisontype"]

    raise ValueError(feature_set)
