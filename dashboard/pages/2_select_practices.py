import streamlit as st
import pandas as pd

st.set_page_config(page_title="SOC Forecaster — Build Scenarios", layout="wide")

LABELS = st.session_state.get("display_labels", {})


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
        rotation_len_options = ["Perennial or None", "1", "2", "3", "+4"]
        cand_rotation = st.selectbox(
            f"{lbl('crop_rotation_length')} (years)",
            options=rotation_len_options,
            index=rotation_len_options.index(base["crop_rotation_length"])
            if base["crop_rotation_length"] in rotation_len_options
            else 0,
        )
        crop_rot_options = ["Non-Perennial/Other", "Perennial/Mixed"]
        cand_crop_rot_cat = st.selectbox(
            lbl("crop_rot_cat"),
            options=crop_rot_options,
            index=crop_rot_options.index(base["crop_rot_cat"])
            if base["crop_rot_cat"] in crop_rot_options
            else 0,
        )
        cover_options = ["None", "Legume", "Non-Legume", "Mixed"]
        cand_cover = st.selectbox(
            lbl("cover_crop_type"),
            options=cover_options,
            index=cover_options.index(base["cover_crop_type"])
            if base["cover_crop_type"] in cover_options
            else 0,
        )
        cand_total_crops = st.number_input(
            f"{lbl('total_crops')} in Rotation",
            min_value=1,
            max_value=10,
            value=int(base["total_crops"]),
            step=1,
        )

    with col2:
        tillage_options = ["None", "Minimum", "Moderate", "Intense"]
        tillage_labels = {
            "None": "None (No-Till)",
            "Minimum": "Minimum",
            "Moderate": "Moderate",
            "Intense": "Intense",
        }
        cand_tillage = st.selectbox(
            lbl("tillage_intensity"),
            options=tillage_options,
            index=tillage_options.index(base["tillage_intensity"])
            if base["tillage_intensity"] in tillage_options
            else 0,
            format_func=lambda x: tillage_labels[x],
        )
        residue_options = ["None", "Partial Removal", "Full Removal"]
        cand_residue = st.selectbox(
            lbl("residue_management"),
            options=residue_options,
            index=residue_options.index(base["residue_management"])
            if base["residue_management"] in residue_options
            else 0,
        )
        fertilizer_options = ["None", "Organic", "Synthetic", "Both (Mixed)"]
        cand_fertilizer_type = st.selectbox(
            lbl("fertilizer_type"),
            options=fertilizer_options,
            index=fertilizer_options.index(base["fertilizer_type"])
            if base["fertilizer_type"] in fertilizer_options
            else 0,
        )

    add_clicked = st.form_submit_button("+ Add Scenario to List")

if add_clicked:
    scen = dict(base)
    scen["tillage_intensity"] = cand_tillage
    scen["crop_rotation_length"] = cand_rotation
    scen["residue_management"] = cand_residue
    scen["cover_crop_type"] = cand_cover
    scen["total_crops"] = int(cand_total_crops)
    scen["fertilizer_type"] = cand_fertilizer_type
    scen["crop_rot_cat"] = cand_crop_rot_cat

    if scenario_label.strip():
        scen["scenario_name"] = scenario_label.strip()
    else:
        changes = []
        if cand_tillage != base["tillage_intensity"]:
            changes.append(f"{lbl('tillage_intensity')}: {tillage_labels[cand_tillage]}")
        if cand_cover != base["cover_crop_type"]:
            changes.append(f"{lbl('cover_crop_type')}: {cand_cover}")
        if cand_rotation != base["crop_rotation_length"]:
            changes.append(f"{lbl('crop_rotation_length')}: {cand_rotation} yr")
        if cand_residue != base["residue_management"]:
            changes.append(f"{lbl('residue_management')}: {cand_residue}")
        if int(cand_total_crops) != int(base["total_crops"]):
            changes.append(f"{lbl('total_crops')}: {int(cand_total_crops)}")
        if cand_crop_rot_cat != base["crop_rot_cat"]:
            changes.append(f"{lbl('crop_rot_cat')}: {cand_crop_rot_cat}")
        if cand_fertilizer_type != base["fertilizer_type"]:
            changes.append(f"{lbl('fertilizer_type')}: {cand_fertilizer_type}")

        scen["scenario_name"] = " + ".join(changes) if changes else "Baseline (Unchanged)"

    if any(
        all(scen[k] == existing[k] for k in scen if k != "scenario_name")
        for existing in st.session_state["custom_scenarios"]
    ):
        st.warning(
            "This combination of practices is already queued. Please modify the scenario or change the name."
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
        "total_crops",
        "fertilizer_type",
        "crop_rot_cat",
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