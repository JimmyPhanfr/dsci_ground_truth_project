import json
import os

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

DATA_PATH = "./ml_ready_datasets/ml_dataset3.csv"
COORDS_PATH = "./qgis/site_coordinates.csv"  
OUT = "qgis"
TARGET = "target_b_soc_diff"
SEED = 42

# Final model from Sprint 3 (results/best_params.json, "rf")
RF_PARAMS = {"max_depth": 11, "n_estimators": 300, "min_samples_leaf": 1,
             "max_features": 0.10543025915717785}

PRACTICES = ["eu_tillage", "eu_cover_crops", "eu_crop_rot", "eu_crop_cat",
             "eu_residue", "eu_irrigation", "eu_nutr_type"]
COUNTS = ["cash_crop_ct", "cover_crop_ct", "perennial_ct"]
SITE = ["site_precip", "site_mean_temp", "site_elevation"]
ID_COLS = ["sitecode", "treatmentid_control", "treatmentid_treatment"]
TILLAGE = {"none": 0, "minimum": 1, "moderate": 2, "intense": 3}
RESIDUE = {"none_removed": 0, "partial_removal": 1, "all_removed": 2}
ROTATION = {"1": 1, "2": 2, "3": 3, "greater_than_3": 4, "perennial_or_na": 0}


def load_clean(path=DATA_PATH):
    df = pd.read_csv(path)
    for c in df.columns:
        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
            df[c] = df[c].astype(str).str.strip()
    labels = (df.groupby(ID_COLS)["comparisontype"]
                .apply(lambda s: sorted(set(s))).rename("comparison_labels"))
    out = df.drop_duplicates(ID_COLS, keep="first").merge(labels, on=ID_COLS)
    for ct in sorted(df["comparisontype"].unique()):
        out[f"cmp_{ct.replace(' ', '_')}"] = out["comparison_labels"].apply(lambda l: int(ct in l))
    out["all_comparison_labels"] = out["comparison_labels"].apply("; ".join)
    return out.drop(columns=["comparison_labels"]).reset_index(drop=True)


def split_holdout(df, frac=0.2, seed=SEED):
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
    gkf = GroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    fold = np.full(len(df), -1)
    for k, (_, va) in enumerate(gkf.split(df, groups=df["sitecode"])):
        fold[va] = k
    return fold


def _side(df, side):
    p = f"{side}_"
    f = pd.DataFrame(index=df.index)
    f[p + "tillage_ord"] = df[p + "eu_tillage"].map(TILLAGE)
    f[p + "residue_removed_ord"] = df[p + "eu_residue"].map(RESIDUE)
    f[p + "rotation_len"] = df[p + "eu_crop_rot"].map(ROTATION)
    f[p + "has_cover_crop"] = (df[p + "eu_cover_crops"] != "none").astype(int)
    f[p + "legume_cover"] = df[p + "eu_cover_crops"].isin(["legume", "mix"]).astype(int)
    f[p + "organic_input"] = df[p + "eu_nutr_type"].isin(["organic", "synthetic_and_organic"]).astype(int)
    f[p + "synthetic_input"] = df[p + "eu_nutr_type"].isin(["synthetic", "synthetic_and_organic"]).astype(int)
    f[p + "no_fertilizer"] = (df[p + "eu_nutr_type"] == "none").astype(int)
    f[p + "perennial_system"] = df[p + "eu_crop_cat"].isin(
        ["perennial", "woody_perennial", "integrated_row_crop_and_perennial"]).astype(int)
    for c in COUNTS:
        f[p + c] = df[p + c]
    f[p + "total_crops"] = df[[p + c for c in COUNTS]].sum(axis=1)
    return f


def compact_features(df, rare_min=30):
    comp = df["comparisontype"].copy()
    vc = df["comparisontype"].value_counts()
    comp = comp.where(~comp.isin(vc[vc < rare_min].index), "other")
    c, t = _side(df, "control"), _side(df, "treatment")
    X = pd.DataFrame(index=df.index)
    for col in ["control_b_soc", "control_b_silt", "control_b_clay", "control_bd_2mm"] + SITE:
        X[col] = df[col]
    fine = df["control_b_silt"] + df["control_b_clay"]
    X["fine_fraction"] = fine
    X["aridity_proxy"] = df["site_precip"] / (df["site_mean_temp"] + 10)
    X["soc_per_fine"] = df["control_b_soc"] / (fine + 1)
    X["soc_x_precip"] = df["control_b_soc"] * df["site_precip"] / 1000
    for name in ["tillage_ord", "residue_removed_ord", "rotation_len", "has_cover_crop",
                 "organic_input", "no_fertilizer", "perennial_system", "total_crops"]:
        X["d_" + name] = t["treatment_" + name] - c["control_" + name]
    X["n_practices_changed"] = sum(
        (df[f"control_{p}"] != df[f"treatment_{p}"]).astype(int) for p in PRACTICES)
    X["treatment_organic_input"] = t["treatment_organic_input"]
    X["treatment_tillage_ord"] = t["treatment_tillage_ord"]
    X["comparisontype"] = comp
    return X


def make_rf():
    pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                              ["comparisontype"])], remainder="passthrough")
    return Pipeline([("pre", pre), ("reg", RandomForestRegressor(random_state=SEED, n_jobs=-1, **RF_PARAMS))])


# Rough geographic centre of each state (lat, lon), WGS84. Placeholder only.
STATE_CENTROIDS = {
    "US": {"AL": (32.8, -86.8), "CA": (37.2, -119.5), "CO": (39.0, -105.5), "DE": (39.0, -75.5),
           "FL": (28.6, -82.4), "GA": (32.7, -83.4), "IA": (42.0, -93.5), "ID": (44.4, -114.6),
           "IN": (39.9, -86.3), "KS": (38.5, -98.4), "KY": (37.5, -85.3), "MI": (44.3, -85.4),
           "MN": (46.3, -94.3), "MO": (38.4, -92.5), "MT": (47.0, -109.6), "NC": (35.5, -79.4),
           "ND": (47.5, -100.5), "NE": (41.5, -99.8), "NY": (42.9, -75.5), "OH": (40.3, -82.8),
           "OK": (35.6, -97.5), "OR": (43.9, -120.6), "PA": (40.9, -77.8), "SC": (33.9, -80.9),
           "SD": (44.4, -100.2), "TX": (31.5, -99.3), "WA": (47.4, -120.5), "WI": (44.6, -89.9),
           "WV": (38.6, -80.6)},
    "MX": {"AG": (21.9, -102.3), "EM": (19.4, -99.6), "GT": (21.0, -101.3), "HG": (20.5, -98.9),
           "MO": (18.7, -99.1), "OA": (17.1, -96.7), "PU": (19.0, -97.9), "QT": (20.6, -100.0),
           "SL": (22.6, -100.4), "SO": (29.3, -110.3)},
}
STATE_NAMES = {"MX": {"AG": "Aguascalientes", "EM": "Estado de Mexico", "GT": "Guanajuato",
                      "HG": "Hidalgo", "MO": "Morelos", "OA": "Oaxaca", "PU": "Puebla",
                      "QT": "Queretaro", "SL": "San Luis Potosi", "SO": "Sonora"}}


def placeholder_coords(sites):
    rows = []
    s = pd.Series(sorted(sites))
    for (country, state), group in s.groupby([s.str[:2], s.str[2:4]]):
        lat0, lon0 = STATE_CENTROIDS[country][state]
        n = len(group)
        for i, site in enumerate(group):
            ang = 2 * np.pi * i / n
            r = 0.0 if n == 1 else 0.5
            rows.append({"sitecode": site, "country": country, "state": state,
                         "latitude": round(lat0 + r * np.sin(ang), 4),
                         "longitude": round(lon0 + r * np.cos(ang), 4),
                         "coord_source": "state_centroid"})
    return pd.DataFrame(rows)


def get_coords(sites):
    coords = placeholder_coords(sites)
    if os.path.exists(COORDS_PATH):
        real = pd.read_csv(COORDS_PATH).dropna(subset=["latitude", "longitude"])
        real = real[["sitecode", "latitude", "longitude"]].assign(coord_source="site_coordinates.csv")
        coords = coords.set_index("sitecode")
        coords.update(real.set_index("sitecode"))
        coords = coords.reset_index()
        print(f"using real coordinates for {len(real)} of {len(coords)} sites")
    return coords


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load_clean()
    dev, hold = split_holdout(df)

    Xd, Xh = compact_features(dev), compact_features(hold)
    model = clone(make_rf()).fit(Xd, dev[TARGET])
    hold["predicted_soc_diff"] = model.predict(Xh)
    hold["split"] = "holdout"

    fold = make_folds(dev)
    oof = np.zeros(len(dev))
    for k in np.unique(fold):
        m = clone(make_rf()).fit(Xd[fold != k], dev[TARGET][fold != k])
        oof[fold == k] = m.predict(Xd[fold == k])
    dev["predicted_soc_diff"] = oof
    dev["split"] = "dev_cv"

    allp = pd.concat([dev, hold], ignore_index=True)
    allp["abs_error"] = (allp[TARGET] - allp["predicted_soc_diff"]).abs()
    allp["abs_error_zero"] = allp[TARGET].abs()

    y, p = hold[TARGET], hold["predicted_soc_diff"]
    r2 = 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    print(f"holdout R2 {r2:.3f}  MAE {(y - p).abs().mean():.4f}  (notebook: 0.196 / 0.1817)")

    coords = get_coords(df["sitecode"].unique())

    g = allp.groupby("sitecode")
    site = pd.DataFrame({
        "n_comparisons": g.size(),
        "split": g["split"].first(),
        "mean_actual_soc_diff": g[TARGET].mean(),
        "mean_predicted_soc_diff": g["predicted_soc_diff"].mean(),
        "model_mae": g["abs_error"].mean(),
        "zero_mae": g["abs_error_zero"].mean(),
        "share_soc_gain": g[TARGET].apply(lambda s: (s > 0).mean()),
        "mean_control_soc": g["control_b_soc"].mean(),
        "site_precip": g["site_precip"].first(),
        "site_mean_temp": g["site_mean_temp"].first(),
        "site_elevation": g["site_elevation"].first(),
        "top_comparison": g["comparisontype"].agg(lambda s: s.value_counts().index[0]),
        "comparison_types": g["comparisontype"].agg(lambda s: "; ".join(sorted(s.unique()))),
    }).reset_index()
    site["model_beats_zero"] = (site["model_mae"] < site["zero_mae"]).astype(int)
    site = coords.merge(site, on="sitecode")
    num = site.select_dtypes("number").columns.drop(["latitude", "longitude"])
    site[num] = site[num].round(4)
    site.to_csv(f"{OUT}/site_results.csv", index=False)

    features = [{"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [r.longitude, r.latitude]},
                 "properties": {k: (v.item() if hasattr(v, "item") else v)
                                for k, v in r.items() if k not in ("latitude", "longitude")}}
                for _, r in site.iterrows()]
    with open(f"{OUT}/site_results.geojson", "w") as f:
        json.dump({"type": "FeatureCollection",
                   "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
                   "features": features}, f)

    keep = (ID_COLS + ["comparisontype", "all_comparison_labels", "split", "control_b_soc",
                       "treatment_b_soc", TARGET, "predicted_soc_diff", "abs_error",
                       "control_eu_tillage", "treatment_eu_tillage", "control_eu_cover_crops",
                       "treatment_eu_cover_crops", "control_eu_nutr_type", "treatment_eu_nutr_type",
                       "control_eu_residue", "treatment_eu_residue"])
    comp = coords[["sitecode", "latitude", "longitude", "coord_source"]].merge(allp[keep], on="sitecode")
    comp = comp.round({TARGET: 4, "predicted_soc_diff": 4, "abs_error": 4})
    comp.to_csv(f"{OUT}/comparisons.csv", index=False)

    if not os.path.exists(COORDS_PATH):
        t = coords[["sitecode", "country", "state"]].copy()
        t["state_name"] = [STATE_NAMES.get(c, {}).get(s, s) for c, s in zip(t.country, t.state)]
        t["latitude"], t["longitude"] = np.nan, np.nan
        t.to_csv(f"{OUT}/site_coordinates_template.csv", index=False)

    print(f"wrote {len(site)} sites and {len(comp)} comparisons to {OUT}/")
    print(f"model beats predicting zero at {site.model_beats_zero.sum()} of {len(site)} sites "
          f"({site[site.split=='holdout'].model_beats_zero.sum()} of "
          f"{(site.split=='holdout').sum()} held-out sites)")


if __name__ == "__main__":
    main()
