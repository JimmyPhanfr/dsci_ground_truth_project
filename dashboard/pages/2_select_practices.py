from scenario_helpers import (
    build_scenario_name,
    has_any_practice_change,
    is_duplicate_scenario,
    validate_comparison_focus,
)
import pandas as pd
import streamlit as st
import ui_options

st.set_page_config(page_title="SOC Forecaster — Build Scenarios", layout="wide")

LABELS = st.session_state.get("display_labels", {})


def lbl(key: str) -> str:
  """Returns the human-readable display label for a session/model key."""
  return LABELS.get(key, key)


def format_df(df: pd.DataFrame) -> pd.DataFrame:
  """Renames DataFrame columns using display labels."""
  return df.rename(columns={col: lbl(col) for col in df.columns})


def practice_selectbox(label: str, options: list, default_value) -> str:
  """Renders a selectbox preselected to `default_value` when present in `options`."""
  idx = options.index(default_value) if default_value in options else 0
  return st.selectbox(label, options=options, index=idx)


# ---------------------------------------------------------------------------
# Session state guards & banners
# ---------------------------------------------------------------------------
has_field = bool(st.session_state.get("field_submitted", False)) and bool(
    st.session_state.get("field_payload")
)

st.title("Step 2: Build Custom Management Scenarios")
st.caption(
    "Create candidate management scenarios to test against your baseline field."
)

if not has_field:
  st.warning("No field details found yet. Please fill out Step 1 first.")
  if st.button("Go to Field Details"):
    st.switch_page("pages/1_field_input.py")
  st.stop()

if st.session_state.pop("scenarios_cleared_notice", False):
  st.info(
      "Baseline field details were updated, so previously queued scenarios were"
      " cleared. Build your scenarios below."
  )

if "texture_warning" in st.session_state:
  st.warning(
      f"{st.session_state['texture_warning']} Verify before running model"
      " inference."
  )

if "custom_scenarios" not in st.session_state:
  st.session_state["custom_scenarios"] = []

base = st.session_state["field_payload"]

# ---------------------------------------------------------------------------
# Scenario builder form
# ---------------------------------------------------------------------------
st.subheader("Create a Scenario")
st.caption(
    "Start from your baseline field values and adjust management practices to"
    " evaluate together as a candidate scenario."
)

with st.form("scenario_builder_form"):
  scenario_label = st.text_input(
      "Scenario Name (optional — auto-generated if left blank)",
      placeholder="Optional",
  )

  col1, col2 = st.columns(2)
  with col1:
    cand_rotation = practice_selectbox(
        f"{lbl('crop_rotation_length')} (years)",
        ui_options.ROTATION_LEN_OPTIONS,
        base["crop_rotation_length"],
    )
    cand_crop_rot_cat = practice_selectbox(
        lbl("crop_rot_cat"),
        ui_options.CROP_ROT_CAT_OPTIONS,
        base["crop_rot_cat"],
    )
    cand_cover = practice_selectbox(
        lbl("cover_crop_type"),
        ui_options.COVER_OPTIONS,
        base["cover_crop_type"],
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
    cand_tillage = practice_selectbox(
        lbl("tillage_intensity"),
        ui_options.TILLAGE_OPTIONS,
        base["tillage_intensity"],
    )
    cand_residue = practice_selectbox(
        lbl("residue_management"),
        ui_options.RESIDUE_OPTIONS,
        base["residue_management"],
    )
    cand_fertilizer_type = practice_selectbox(
        lbl("fertilizer_type"),
        ui_options.FERTILIZER_OPTIONS,
        base["fertilizer_type"],
    )
    cand_irrigation_type = practice_selectbox(
        lbl("irrigation_type"),
        ui_options.IRRIGATION_OPTIONS,
        base["irrigation_type"],
    )
    # Index 0 ("None") forces an explicit comparison focus choice before submission
    cand_comparisontype = st.selectbox(
        lbl("comparisontype"),
        options=ui_options.COMPARISON_TYPE_OPTIONS,
        index=0,
    )

  add_clicked = st.form_submit_button("+ Add Scenario to List")

# ---------------------------------------------------------------------------
# Validation & queueing
# ---------------------------------------------------------------------------
if add_clicked:
  scen = {
      **base,
      "tillage_intensity": cand_tillage,
      "crop_rotation_length": cand_rotation,
      "residue_management": cand_residue,
      "cover_crop_type": cand_cover,
      "cash_crop_ct": int(cand_cash_crop_ct),
      "fertilizer_type": cand_fertilizer_type,
      "crop_rot_cat": cand_crop_rot_cat,
      "cover_crop_ct": int(cand_cover_crop_ct),
      "perennial_crop_ct": int(cand_perennial_crop_ct),
      "comparisontype": cand_comparisontype,
      "irrigation_type": cand_irrigation_type,
  }

  focus_error = validate_comparison_focus(base, scen, cand_comparisontype)

  if not cand_comparisontype or cand_comparisontype == "None":
    st.error(
        f"Please select a valid **{lbl('comparisontype')}** (cannot be 'None')"
        " before adding a scenario."
    )
  elif not has_any_practice_change(base, scen):
    st.error(
        "No management practices were changed from your baseline field. "
        "Modify at least one practice before adding a scenario."
    )
  elif focus_error:
    st.error(focus_error)
  elif is_duplicate_scenario(scen, st.session_state["custom_scenarios"]):
    st.warning(
        "This combination of practices is already queued. Please modify the"
        " scenario or change the name."
    )
  else:
    scen["scenario_name"] = build_scenario_name(
        scenario_label, base, scen, lbl
    )
    st.session_state["custom_scenarios"].append(scen)
    st.success(f"Added scenario: **{scen['scenario_name']}**")

# ---------------------------------------------------------------------------
# Queued scenarios table & navigation
# ---------------------------------------------------------------------------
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
  st.info(
      "No scenarios queued yet. Use the form above to add a custom combination."
  )

st.divider()

col_back, col_run = st.columns([1, 2])
with col_back:
  if st.button("← Back to Field Details"):
    st.switch_page("pages/1_field_input.py")

with col_run:
  has_scenarios = len(st.session_state["custom_scenarios"]) > 0
  if st.button(
      "Run Forecast for All Scenarios",
      type="primary",
      disabled=not has_scenarios,
  ):
    st.session_state["scenarios"] = st.session_state["custom_scenarios"]
    st.switch_page("pages/3_forecast_results.py")