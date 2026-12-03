import streamlit as st
import pandas as pd

st.set_page_config(page_title="SOC Forecaster — Build Scenarios", layout="wide")

LABELS = st.session_state.get("display_labels", {})

# Field Options for select boxes stored in ui_options.py to avoid circular imports
import ui_options

from model_adapter import _norm


def lbl(key: str) -> str:
    return LABELS.get(key, key)


def format_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={col: lbl(col) for col in df.columns})

has_field = bool(st.session_state.get("field_submitted", False)) and bool(
    st.session_state.get("field_payload")
)

st.title("Step 2: Build Custom Management Scenarios")

if not has_field:
    st.warning("No field details found yet. Please fill out Step 1 first.")
    if st.button("Go to Field Details"):
        st.switch_page("pages/1_field_input.py")
    st.stop()

if st.session_state.pop("scenarios_cleared_notice", False):
    st.info(
        "Baseline field details were updated, so previously queued scenarios were cleared. "
        "Build your scenarios below."
    )

base = st.session_state["field_payload"]

if "texture_warning" in st.session_state:
    st.warning(f"{st.session_state['texture_warning']} Verify before running model inference.")

if "custom_scenarios" not in st.session_state:
    st.session_state["custom_scenarios"] = []

st.subheader("Create a Scenario")
st.caption(
    "Start from your baseline field values and adjust any combination of management practices "
    "to evaluate together as a single scenario."
)

with st.form("scenario_builder_form"):
    scenario_label = st.text_input(
        "Scenario Name (optional — auto-generated if left blank)",
        placeholder="Optional",
    )

    col1, col2 = st.columns(2)
    with col1:
        cand_rotation = st.selectbox(
            f"{lbl('crop_rotation_length')} (years)",
            options=ui_options.ROTATION_LEN_OPTIONS,
            index=ui_options.ROTATION_LEN_OPTIONS.index(base["crop_rotation_length"])
            if base["crop_rotation_length"] in ui_options.ROTATION_LEN_OPTIONS
            else 0,
        )
        cand_crop_rot_cat = st.selectbox(
            lbl("crop_rot_cat"),
            options=ui_options.CROP_ROT_CAT_OPTIONS,
            index=ui_options.CROP_ROT_CAT_OPTIONS.index(base["crop_rot_cat"])
            if base["crop_rot_cat"] in ui_options.CROP_ROT_CAT_OPTIONS
            else 0,
        )
        cand_cover = st.selectbox(
            lbl("cover_crop_type"),
            options=ui_options.COVER_OPTIONS,
            index=ui_options.COVER_OPTIONS.index(base["cover_crop_type"])
            if base["cover_crop_type"] in ui_options.COVER_OPTIONS
            else 0,
        )
        cand_cash_crop_ct = st.number_input(
            f"{lbl('cash_crop_ct')} in Rotation",
            min_value=1,
            max_value=10,
            value=int(base["cash_crop_ct"]),
            step=1,
        )
        cand_cover_crop_ct = st.number_input(
            f"{lbl('cover_crop_ct')} in Rotation",
            min_value=0,
            max_value=10,
            value=int(base["cover_crop_ct"]),
            step=1,
        )
        cand_perennial_crop_ct = st.number_input(
            f"{lbl('perennial_crop_ct')} in Rotation",
            min_value=0,
            max_value=10,
            value=int(base["perennial_crop_ct"]),
            step=1,
        )

    with col2:
        cand_tillage = st.selectbox(
            lbl("tillage_intensity"),
            options=ui_options.TILLAGE_OPTIONS,
            index=ui_options.TILLAGE_OPTIONS.index(base["tillage_intensity"])
            if base["tillage_intensity"] in ui_options.TILLAGE_OPTIONS
            else 0,
        )
        cand_residue = st.selectbox(
            lbl("residue_management"),
            options=ui_options.RESIDUE_OPTIONS,
            index=ui_options.RESIDUE_OPTIONS.index(base["residue_management"])
            if base["residue_management"] in ui_options.RESIDUE_OPTIONS
            else 0,
        )
        cand_fertilizer_type = st.selectbox(
            lbl("fertilizer_type"),
            options=ui_options.FERTILIZER_OPTIONS,
            index=ui_options.FERTILIZER_OPTIONS.index(base["fertilizer_type"])
            if base["fertilizer_type"] in ui_options.FERTILIZER_OPTIONS
            else 0,
        )
        cand_irrigation_type = st.selectbox(
            lbl("irrigation_type"),
            options=ui_options.IRRIGATION_OPTIONS,
            index=ui_options.IRRIGATION_OPTIONS.index(base["irrigation_type"])
            if base["irrigation_type"] in ui_options.IRRIGATION_OPTIONS
            else 0,
        )
        cand_comparisontype = st.selectbox(
            lbl("comparisontype"),  
            options=ui_options.COMPARISON_TYPE_OPTIONS,
            index=0
        )

    add_clicked = st.form_submit_button("+ Add Scenario to List")

PRACTICE_KEYS = [
    "tillage_intensity",
    "crop_rotation_length",
    "residue_management",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
    "fertilizer_type",
    "crop_rot_cat",
    "irrigation_type",
]

TOTAL_CROPS_KEYS = ["cash_crop_ct", "cover_crop_ct", "perennial_crop_ct"]
DIVERSITY_KEYS = [
    "crop_rotation_length",
    "crop_rot_cat",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
]
CROPPING_SYSTEM_KEYS = [
    "crop_rotation_length",
    "crop_rot_cat",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
]


def _total_crops(d: dict) -> int:
  return sum(int(d.get(k, 0)) for k in TOTAL_CROPS_KEYS)


def validate_comparison_focus(
    base: dict, scen: dict, focus: str
) -> str | None:
  """Returns an error message if the selected comparison focus conflicts with
    the candidate scenario changes, or None if consistent.
    """
  if focus == "Tillage Disturbance":
    if scen["tillage_intensity"] == base["tillage_intensity"]:
      return (
          "Comparison Focus is **Tillage Disturbance**, but **Tillage"
          " Intensity** has not changed from your baseline."
      )

  elif focus == "Residue Removal":
    if scen["residue_management"] == base["residue_management"]:
      return (
          "Comparison Focus is **Residue Removal**, but **Residue"
          " Management** has not changed from your baseline."
      )

  elif focus == "Cover Cropping":
    cover_changed = (
        scen["cover_crop_type"] != base["cover_crop_type"]
        or int(scen["cover_crop_ct"]) != int(base["cover_crop_ct"])
    )
    if not cover_changed:
      return (
          "Comparison Focus is **Cover Cropping**, but neither **Cover Crop"
          " Type** nor **Cover Crop Count** changed from your baseline."
      )

  elif focus == "Crop Count":
    if _total_crops(scen) == _total_crops(base) and all(
        int(scen[k]) == int(base[k]) for k in TOTAL_CROPS_KEYS
    ):
      return (
          "Comparison Focus is **Crop Count**, but cash, cover, and perennial"
          " crop counts are all unchanged from your baseline."
      )

  elif focus == "Cropping Diversity":
    if not any(scen[k] != base[k] for k in DIVERSITY_KEYS):
      return (
          "Comparison Focus is **Cropping Diversity**, but rotation length,"
          " rotation category, cover crop type, and crop counts are all"
          " unchanged."
      )

  elif focus == "Cropping System":
    if not any(scen[k] != base[k] for k in CROPPING_SYSTEM_KEYS):
      return (
          "Comparison Focus is **Cropping System**, but no rotation, cover"
          " crop, or crop-count fields changed from your baseline."
      )

  elif focus == "Nutrient Type":
    if scen["fertilizer_type"] == base["fertilizer_type"]:
      return (
          "Comparison Focus is **Nutrient Type**, but **Fertilizer Type** has"
          " not changed from your baseline."
      )

  elif focus == "Fertilizer Check":
    base_has_fert = _norm(base.get("fertilizer_type")) != "none"
    scen_has_fert = _norm(scen.get("fertilizer_type")) != "none"
    if (
        scen["fertilizer_type"] == base["fertilizer_type"]
        and base_has_fert == scen_has_fert
    ):
      return (
          "Comparison Focus is **Fertilizer Check**, but **Fertilizer Type**"
          " has not changed from your baseline."
      )

  # "Nutrient Rate" and "Grazing" are not explicitly tracked in field_payload,
  # so allow them as long as at least one practice changed.
  return None

if add_clicked:
  scen = dict(base)
  scen["tillage_intensity"] = cand_tillage
  scen["crop_rotation_length"] = cand_rotation
  scen["residue_management"] = cand_residue
  scen["cover_crop_type"] = cand_cover
  scen["cash_crop_ct"] = int(cand_cash_crop_ct)
  scen["fertilizer_type"] = cand_fertilizer_type
  scen["crop_rot_cat"] = cand_crop_rot_cat
  scen["cover_crop_ct"] = int(cand_cover_crop_ct)
  scen["perennial_crop_ct"] = int(cand_perennial_crop_ct)
  scen["comparisontype"] = cand_comparisontype
  scen["irrigation_type"] = cand_irrigation_type

  has_practice_change = any(scen[k] != base[k] for k in PRACTICE_KEYS)
  focus_error = validate_comparison_focus(base, scen, cand_comparisontype)

  if not cand_comparisontype or cand_comparisontype == "None":
    st.error(
        f"Please select a valid **{lbl('comparisontype')}** (cannot be 'None')"
        " before adding a scenario."
    )
  elif not has_practice_change:
    st.error(
        "No management practices were changed from your baseline field. "
        "Modify at least one practice before adding a scenario."
    )
  elif focus_error:
    st.error(focus_error)
  else:
    if scenario_label.strip():
      scen["scenario_name"] = scenario_label.strip()
    else:
      changes = []
      if cand_tillage != base["tillage_intensity"]:
        changes.append(f"{lbl('tillage_intensity')}: {cand_tillage}")
      if cand_cover != base["cover_crop_type"]:
        changes.append(f"{lbl('cover_crop_type')}: {cand_cover}")
      if cand_rotation != base["crop_rotation_length"]:
        changes.append(f"{lbl('crop_rotation_length')}: {cand_rotation} yr")
      if cand_residue != base["residue_management"]:
        changes.append(f"{lbl('residue_management')}: {cand_residue}")
      if int(cand_cash_crop_ct) != int(base["cash_crop_ct"]):
        changes.append(f"{lbl('cash_crop_ct')}: {int(cand_cash_crop_ct)}")
      if cand_crop_rot_cat != base["crop_rot_cat"]:
        changes.append(f"{lbl('crop_rot_cat')}: {cand_crop_rot_cat}")
      if cand_fertilizer_type != base["fertilizer_type"]:
        changes.append(f"{lbl('fertilizer_type')}: {cand_fertilizer_type}")
      if cand_comparisontype != base.get("comparisontype"):
        changes.append(f"{lbl('comparisontype')}: {cand_comparisontype}")
      if int(cand_cover_crop_ct) != int(base["cover_crop_ct"]):
        changes.append(f"{lbl('cover_crop_ct')}: {int(cand_cover_crop_ct)}")
      if int(cand_perennial_crop_ct) != int(base["perennial_crop_ct"]):
        changes.append(
            f"{lbl('perennial_crop_ct')}: {int(cand_perennial_crop_ct)}"
        )
      if cand_irrigation_type != base["irrigation_type"]:
        changes.append(f"{lbl('irrigation_type')}: {cand_irrigation_type}")
      scen["scenario_name"] = (
          " + ".join(changes) if changes else "Baseline (Unchanged)"
      )

    if any(
        all(scen[k] == existing[k] for k in scen if k != "scenario_name")
        for existing in st.session_state["custom_scenarios"]
    ):
      st.warning(
          "This combination of practices is already queued. Please modify the"
          " scenario or change the name."
      )
    else:
      st.session_state["custom_scenarios"].append(scen)
      st.success(f"Added scenario: **{scen['scenario_name']}**")
    

st.subheader("Queued Scenarios to Forecast")

if st.session_state["custom_scenarios"]:
    queue_df = pd.DataFrame(st.session_state["custom_scenarios"])
    preview_cols = [
        "scenario_name",
        "tillage_intensity",
        "cover_crop_type",
        "crop_rotation_length",
        "residue_management",
        "cash_crop_ct",
        "cover_crop_ct",
        "perennial_crop_ct",
        "fertilizer_type",
        "crop_rot_cat",
        "comparisontype",
    ]
    display_queue = format_df(queue_df[preview_cols]).rename(
        columns={"scenario_name": "Scenario Name"}
    )
    st.dataframe(display_queue, use_container_width=True, hide_index=True)

    col_clear, _ = st.columns([1, 3])
    with col_clear:
        if st.button("Clear All Scenarios"):
            st.session_state["custom_scenarios"] = []
            st.rerun()
else:
    st.info("No scenarios queued yet. Use the form above to add a custom combination.")

st.divider()

col_back, col_run = st.columns([1, 2])
with col_back:
    if st.button("← Back to Field Details"):
        st.switch_page("pages/1_field_input.py")

with col_run:
    has_scenarios = len(st.session_state["custom_scenarios"]) > 0
    if st.button("Run Forecast for All Scenarios", type="primary", disabled=not has_scenarios):
        st.session_state["scenarios"] = st.session_state["custom_scenarios"]
        st.switch_page("pages/3_forecast_results.py")