from pathlib import Path
import ground_truth_soc as gt
import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = [
    "comparisontype",
    "control_b_soc",
    "control_b_silt",
    "control_b_clay",
    "control_bd_2mm",
    "site_precip",
    "site_mean_temp",
    "site_elevation",
    "control_eu_tillage",
    "control_eu_cover_crops",
    "control_eu_crop_rot",
    "control_eu_crop_cat",
    "control_eu_residue",
    "control_eu_irrigation",
    "control_eu_nutr_type",
    "treatment_eu_tillage",
    "treatment_eu_cover_crops",
    "treatment_eu_crop_rot",
    "treatment_eu_crop_cat",
    "treatment_eu_residue",
    "treatment_eu_irrigation",
    "treatment_eu_nutr_type",
    "control_cash_crop_ct",
    "control_cover_crop_ct",
    "control_perennial_ct",
    "treatment_cash_crop_ct",
    "treatment_cover_crop_ct",
    "treatment_perennial_ct",
]

TILLAGE_MAP = {
    "none": "none",
    "minimum": "minimum",
    "moderate": "moderate",
    "intense": "intense",
}

ROTATION_MAP = {
    "perennial or none": "perennial_or_na",
    "1": "1",
    "2": "2",
    "3": "3",
    "+4": "greater_than_3",
    "4+": "greater_than_3",
    "greater_than_3": "greater_than_3",
    "perennial_or_na": "perennial_or_na",
}

RESIDUE_MAP = {
    "none": "none_removed",
    "partial removal": "partial_removal",
    "full removal": "all_removed",
    "none_removed": "none_removed",
    "partial_removal": "partial_removal",
    "all_removed": "all_removed",
}

COVER_MAP = {
    "none": "none",
    "legume": "legume",
    "grasses": "grasses",
    "mixed/other": "mix",
    "mix": "mix",
}

FERTILIZER_MAP = {
    "none": "none",
    "organic": "organic",
    "synthetic": "synthetic",
    "both (mixed)": "synthetic_and_organic",
    "synthetic_and_organic": "synthetic_and_organic",
}

CROP_CAT_MAP = {
    "row crop": "row_crop",
    "perennial": "perennial",
    "woody perennial": "woody_perennial",
    "integrated row crop and perennial": "integrated_row_crop_and_perennial",
    "row_crop": "row_crop",
    "woody_perennial": "woody_perennial",
    "integrated_row_crop_and_perennial": "integrated_row_crop_and_perennial",
}

IRRIGATION_MAP = {
    "none": "none",
    "surface": "surface",
    "sprinkler": "sprinkler",
    "drip": "drip",
}


def _norm(val) -> str:
  return "" if val is None else str(val).strip().lower()


def default_model_path() -> Path:
  base_dir = Path(__file__).resolve().parent
  local_copy = base_dir / "model_packaged" / "ground_truth_rf.joblib"
  if local_copy.exists():
    return local_copy
  return base_dir.parent / "ground_truth_soc_packaged" / "ground_truth_rf.joblib"


@st.cache_resource
def get_model_bundle(model_path: str | Path | None = None) -> dict:
  path = Path(model_path) if model_path is not None else default_model_path()
  if not path.exists():
    raise FileNotFoundError(f"Model bundle not found at: {path}")
  return gt.load(path)


def build_model_input_df(
    baseline_payload: dict, scenarios: list[dict]
) -> pd.DataFrame:
  """Converts baseline field state + queued scenario dicts into the 28 raw columns
    expected by ground_truth_soc's CompactFeatures pipeline.
    """
  rows = []
  for scen in scenarios:
    row = {
        "comparisontype": _norm(scen.get("comparisontype", "other")) or "other",
        "control_b_soc": float(baseline_payload.get("baseline_soc", 0.0)),
        "control_b_silt": float(baseline_payload.get("silt_pct", 0.0)),
        "control_b_clay": float(baseline_payload.get("clay_pct", 0.0)),
        "control_bd_2mm": float(baseline_payload.get("soil_bd", 0.0)),
        "site_precip": float(baseline_payload.get("map_mm", 0.0)),
        "site_mean_temp": float(baseline_payload.get("temp_c", 0.0)),
        "site_elevation": float(baseline_payload.get("elevation_m", 0.0)),
        "control_eu_tillage": TILLAGE_MAP.get(
            _norm(baseline_payload.get("tillage_intensity"))
        ),
        "control_eu_cover_crops": COVER_MAP.get(
            _norm(baseline_payload.get("cover_crop_type"))
        ),
        "control_eu_crop_rot": ROTATION_MAP.get(
            _norm(baseline_payload.get("crop_rotation_length"))
        ),
        "control_eu_crop_cat": CROP_CAT_MAP.get(
            _norm(baseline_payload.get("crop_rot_cat"))
        ),
        "control_eu_residue": RESIDUE_MAP.get(
            _norm(baseline_payload.get("residue_management"))
        ),
        "control_eu_irrigation": IRRIGATION_MAP.get(
            _norm(baseline_payload.get("irrigation_type"))
        ),
        "control_eu_nutr_type": FERTILIZER_MAP.get(
            _norm(baseline_payload.get("fertilizer_type"))
        ),
        "treatment_eu_tillage": TILLAGE_MAP.get(
            _norm(scen.get("tillage_intensity"))
        ),
        "treatment_eu_cover_crops": COVER_MAP.get(
            _norm(scen.get("cover_crop_type"))
        ),
        "treatment_eu_crop_rot": ROTATION_MAP.get(
            _norm(scen.get("crop_rotation_length"))
        ),
        "treatment_eu_crop_cat": CROP_CAT_MAP.get(
            _norm(scen.get("crop_rot_cat"))
        ),
        "treatment_eu_residue": RESIDUE_MAP.get(
            _norm(scen.get("residue_management"))
        ),
        "treatment_eu_irrigation": IRRIGATION_MAP.get(
            _norm(scen.get("irrigation_type"))
        ),
        "treatment_eu_nutr_type": FERTILIZER_MAP.get(
            _norm(scen.get("fertilizer_type"))
        ),
        "control_cash_crop_ct": int(baseline_payload.get("cash_crop_ct", 0)),
        "control_cover_crop_ct": int(baseline_payload.get("cover_crop_ct", 0)),
        "control_perennial_ct": int(baseline_payload.get("perennial_crop_ct", 0)),
        "treatment_cash_crop_ct": int(scen.get("cash_crop_ct", 0)),
        "treatment_cover_crop_ct": int(scen.get("cover_crop_ct", 0)),
        "treatment_perennial_ct": int(scen.get("perennial_crop_ct", 0)),
    }
    rows.append(row)

  return pd.DataFrame(rows, columns=REQUIRED_COLUMNS)


def predict_scenario_soc_diff(
    baseline_payload: dict, scenarios: list[dict], bundle: dict
) -> pd.Series:
  """Runs gt.predict on all queued scenarios and returns predicted SOC % change
    (treatment minus control).
    """
  X_raw = build_model_input_df(baseline_payload, scenarios)
  preds = gt.predict(bundle, X_raw)
  return pd.Series(preds, index=range(len(scenarios)), dtype=float)