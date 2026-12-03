import numpy as np
import pandas as pd
import pytest

PRACTICE_VALUES = {
    "eu_tillage": ["none", "minimum", "moderate", "intense"],
    "eu_cover_crops": ["none", "legume", "grass", "mix"],
    "eu_crop_rot": ["1", "2", "3", "greater_than_3", "perennial_or_na"],
    "eu_crop_cat": ["row_crop", "perennial", "woody_perennial"],
    "eu_residue": ["none_removed", "partial_removal", "all_removed"],
    "eu_irrigation": ["none", "irrigated"],
    "eu_nutr_type": ["none", "synthetic", "organic", "synthetic_and_organic"],
}
COMPARISON_TYPES = (["tillage disturbance"] * 6 + ["cover crop"] * 4
                    + ["nutrient management"] * 3 + ["residue", "rare type"])


def make_synthetic(n_sites=78, seed=0):
    """Rows shaped like ml_dataset3.csv, including a few duplicate pairs and
    trailing spaces in category values."""
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(n_sites):
        precip, temp, elev = rng.uniform(300, 1500), rng.uniform(2, 22), rng.uniform(0, 2000)
        sand, silt = rng.uniform(5, 70), rng.uniform(10, 60)
        clay = max(1.0, 100 - sand - silt)
        soc, bd = rng.uniform(0.5, 4), rng.uniform(1.0, 1.7)
        for j in range(int(rng.integers(2, 25))):
            r = {"sitecode": f"S{s:03d}", "treatmentid_control": f"C{s}",
                 "treatmentid_treatment": f"T{s}_{j}",
                 "comparisontype": rng.choice(COMPARISON_TYPES),
                 "site_precip": precip, "site_mean_temp": temp, "site_elevation": elev}
            for side in ("control", "treatment"):
                for p, vals in PRACTICE_VALUES.items():
                    r[f"{side}_{p}"] = rng.choice(vals)
                r[f"{side}_cash_crop_ct"] = int(rng.integers(1, 4))
                r[f"{side}_cover_crop_ct"] = int(rng.integers(0, 3))
                r[f"{side}_perennial_ct"] = int(rng.integers(0, 2))
                r[f"{side}_b_sand"] = sand + rng.normal(0, 1)
                r[f"{side}_b_silt"] = silt + rng.normal(0, 1)
                r[f"{side}_b_clay"] = clay + rng.normal(0, 1)
                r[f"{side}_bd_2mm"] = bd + rng.normal(0, 0.03)
            r["control_b_soc"] = soc
            effect = (0.15 * (r["treatment_eu_tillage"] == "none")
                      + 0.1 * (r["treatment_eu_cover_crops"] != "none")
                      + rng.normal(0, 0.25))
            r["treatment_b_soc"] = soc + effect
            r["target_b_soc_diff"] = effect
            rows.append(r)
    df = pd.DataFrame(rows)
    df.loc[df.index[::7], "control_eu_tillage"] += " "          # "none " style values
    dup = df.sample(40, random_state=seed).assign(comparisontype="duplicate label")
    return pd.concat([df, dup], ignore_index=True)


@pytest.fixture(scope="session")
def data_csv(tmp_path_factory):
    path = tmp_path_factory.mktemp("data") / "ml_dataset3.csv"
    make_synthetic().to_csv(path, index=False)
    return path
