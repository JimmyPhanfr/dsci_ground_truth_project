import streamlit as st

# ---------------------------------------------------------------------------
# Page configuration & shared constants
# ---------------------------------------------------------------------------
st.set_page_config(page_title="SOC Management Explorer", layout="wide")

DEFAULT_FIELD_PAYLOAD = {
    "silt_pct": 0.0,
    "clay_pct": 0.0,
    "sand_pct": 0.0,
    "soil_bd": 0.0,
    "baseline_soc": 0.0,
    "temp_c": 0.0,
    "map_mm": 0.0,
    "elevation_m": 0.0,
    "tillage_intensity": "None",
    "crop_rotation_length": "None",
    "residue_management": "None",
    "cover_crop_type": "None",
    "cash_crop_ct": 1,
    "cover_crop_ct": 0,
    "perennial_crop_ct": 0,
    "fertilizer_type": "None",
    "crop_rot_cat": "Row Crop",
    "irrigation_type": "None",
}

DISPLAY_LABELS = {
    "similarity_rank": "Similarity Rank",
    "similarity_pct": "Similarity Score (%)",
    "similarity_distance": "Feature Distance",
    "sitecode": "Site Code",
    "state_prov": "State / Province",
    "num_of_experiments": "Experiments Count",
    "site_latitude": "Latitude",
    "site_longitude": "Longitude",
    "site_mean_temp": "Mean Annual Temp (°C)",
    "site_precip": "Annual Precipitation (mm)",
    "site_elevation": "Elevation (m)",
    "median_sand_%": "Median Sand (%)",
    "median_silt_%": "Median Silt (%)",
    "median_clay_%": "Median Clay (%)",
    "median_bd_2mm": "Median Bulk Density (g/cm³)",
    "silt_pct": "Silt (%)",
    "clay_pct": "Clay (%)",
    "sand_pct": "Sand (%)",
    "soil_bd": "Soil Bulk Density",
    "baseline_soc": "Current SOC (%)",
    "temp_c": "Avg. Annual Temp (°C)",
    "map_mm": "Annual Precipitation (mm)",
    "elevation_m": "Elevation (m)",
    "tillage_intensity": "Tillage Intensity",
    "crop_rotation_length": "Crop Rotation Length",
    "residue_management": "Residue Management",
    "cover_crop_type": "Cover Crop Type",
    "cash_crop_ct": "Cash Crop Count",
    "cover_crop_ct": "Cover Crop Count",
    "perennial_crop_ct": "Perennial Crop Count",
    "fertilizer_type": "Fertilizer Type",
    "crop_rot_cat": "Crop Rotation Category",
    "comparisontype": "Comparison Focus",
    "irrigation_type": "Irrigation Type",
}

# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
# Expose display labels in session_state so multi-page views share consistent names
st.session_state["display_labels"] = DISPLAY_LABELS

if "field_payload" not in st.session_state:
  st.session_state["field_payload"] = dict(DEFAULT_FIELD_PAYLOAD)

if "field_submitted" not in st.session_state:
  st.session_state["field_submitted"] = False


# ---------------------------------------------------------------------------
# Shared UI components & state helpers
# ---------------------------------------------------------------------------
def render_app_header() -> None:
  """Renders the shared app title and team subtitle."""
  st.markdown("### SOC Forecaster")
  st.caption("Developed by Team Ground Truth")


def render_field_payload_card(
    payload: dict, show_edit_button: bool = False
) -> None:
  """Renders the saved baseline field payload inside a three-column summary card."""
  labels = st.session_state.get("display_labels", DISPLAY_LABELS)
  lbl = lambda k: labels.get(k, k)

  with st.container(border=True):
    if show_edit_button:
      header_col, btn_col = st.columns([4, 1])
      with header_col:
        st.subheader("Saved Baseline Field & Soil Profile")
        st.caption("Current field payload stored in session state.")
      with btn_col:
        if st.button(
            "✏️ Edit Details", use_container_width=True, key="dialog_edit_btn"
        ):
          st.switch_page("pages/1_field_input.py")
    else:
      st.subheader("Saved Baseline Field & Soil Profile")
      st.caption("Current field payload stored in session state.")

    soil_col, site_col, prac_col = st.columns(3)

    with soil_col:
      st.markdown("**Soil Properties**")
      st.markdown(
          f"- **{lbl('baseline_soc')}:**"
          f" {float(payload.get('baseline_soc', 0.0)):.2f}%"
      )
      st.markdown(
          f"- **{lbl('soil_bd')}:** {float(payload.get('soil_bd', 0.0)):.2f}"
      )
      st.markdown(
          f"- **{lbl('clay_pct')} / {lbl('silt_pct')} / {lbl('sand_pct')}:** "
          f"{float(payload.get('clay_pct', 0.0)):.1f}% / "
          f"{float(payload.get('silt_pct', 0.0)):.1f}% / "
          f"{float(payload.get('sand_pct', 0.0)):.1f}%"
      )

    with site_col:
      st.markdown("**Site & Climate**")
      st.markdown(
          f"- **{lbl('temp_c')}:** {float(payload.get('temp_c', 0.0)):.1f}"
      )
      st.markdown(
          f"- **{lbl('map_mm')}:** {float(payload.get('map_mm', 0.0)):.0f}"
      )
      st.markdown(
          f"- **{lbl('elevation_m')}:**"
          f" {float(payload.get('elevation_m', 0.0)):.0f}"
      )

    with prac_col:
      st.markdown("**Current Practices**")
      st.markdown(
          f"- **{lbl('crop_rotation_length')}:**"
          f" {payload.get('crop_rotation_length', 'None')} year(s) "
      )
      st.markdown(
          f"- **{lbl('crop_rot_cat')}:** {payload.get('crop_rot_cat', 'None')}"
      )
      st.markdown(
          f"- **{lbl('cover_crop_type')}:**"
          f" {payload.get('cover_crop_type', 'None')}"
      )
      st.markdown(
          f"- **{lbl('cash_crop_ct')}:**"
          f" {payload.get('cash_crop_ct', 'None')}"
      )
      st.markdown(
          f"- **{lbl('cover_crop_ct')}:**"
          f" {payload.get('cover_crop_ct', 'None')}"
      )
      st.markdown(
          f"- **{lbl('perennial_crop_ct')}:**"
          f" {payload.get('perennial_crop_ct', 'None')}"
      )
      st.markdown(
          f"- **{lbl('tillage_intensity')}:**"
          f" {payload.get('tillage_intensity', 'None')}"
      )
      st.markdown(
          f"- **{lbl('residue_management')}:**"
          f" {payload.get('residue_management', 'None')}"
      )
      st.markdown(
          f"- **{lbl('fertilizer_type')}:**"
          f" {payload.get('fertilizer_type', 'None')}"
      )


@st.dialog("Field Payload", width="large")
def _field_payload_dialog(payload: dict) -> None:
  """Displays current baseline field values in a modal dialog."""
  if not st.session_state.get("field_submitted", False):
    st.info(
        "Field form has not been submitted yet — showing current session values."
    )
  render_field_payload_card(payload, show_edit_button=True)


def reset_field_payload() -> None:
  """Resets field_payload to defaults and clears submitted & scenario state."""
  st.session_state["field_payload"] = dict(DEFAULT_FIELD_PAYLOAD)
  st.session_state["field_submitted"] = False
  st.session_state.pop("custom_scenarios", None)
  st.session_state.pop("scenarios", None)


# ---------------------------------------------------------------------------
# Navigation pane (sidebar) & page routing
# ---------------------------------------------------------------------------
pg = st.navigation([
    st.Page("./pages/0_about.py", title="About This Project", icon="ℹ️"),
    st.Page("./pages/1_field_input.py", title="1. Field & Practices", icon="🌱"),
    st.Page(
        "./pages/2_select_practices.py",
        title="2. Select Scenario Practices",
        icon="⚙️",
    ),
    st.Page(
        "./pages/3_forecast_results.py", title="3. Forecast Results", icon="📊"
    ),
    st.Page(
        "./pages/4_sites_map.py", title="4. Similar Sites Map", icon="🗺️"
    ),
])

with st.sidebar:
  st.caption("Session Field Controls")
  if st.button(
      "📋 Show Field Payload", use_container_width=True, key="nav_show_payload"
  ):
    _field_payload_dialog(st.session_state["field_payload"])
  if st.button(
      "🔄 Reset Field Payload", use_container_width=True, key="nav_reset_payload"
  ):
    reset_field_payload()
    st.rerun()

pg.run()