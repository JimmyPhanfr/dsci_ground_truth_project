from pathlib import Path
import streamlit as st

st.set_page_config(page_title="SOC Forecaster — About", layout="wide")

# Resolve paths relative to this file so it works regardless of working directory
HEADER_IMAGE_PATH = Path("dashboard/common/hudsonRiverSchool_thanatopsis.jpg")

if HEADER_IMAGE_PATH.exists():
    st.image(str(HEADER_IMAGE_PATH), use_container_width=True)
else:
    st.warning(f"Header image not found at `{HEADER_IMAGE_PATH}`.")

st.title("The SOC Forecaster Dashboard")
st.subheader("Developed by Team Ground Truth: Jimmy Phan, Andi Covel, Ethan Mote")
st.caption("Explore how agricultural management practices relate to Soil Organic Carbon (SOC) change.")

st.markdown(
    """
    This dashboard lets you enter baseline soil and site conditions, build custom management
    scenarios, inspect forecasted SOC differences, and explore similar reference sites on a map.
    """
)

st.subheader("Dataset")
st.markdown(
    """
    This project uses data derived from the **North American Project to Evaluate Soil Health
    Measurements (NAPESHM)**, published by the Soil Health Institute via USDA Ag Data Commons,
    and processed into the **NAPESHM-Derived Soil Health Modeling Dataset (v1.0)** by Jimmy Phan,
    Andi Covel, and Ethan Mote.
    """
)
st.markdown(
    """
    * **Structure & Scale:** 932 control-versus-treatment comparison rows across 38 fields and 78
      research sites in the United States and Mexico (with 0 missing values in the v1.0 table;
      later modeling workflows deduplicate 161 repeated comparison pairs to 771 rows).
    * **Target Variable:** `target_b_soc_diff` (treatment minus control SOC %), capturing observed
      differences in soil organic carbon across agricultural management comparisons.
    * **Key Caveats:** Site representation is uneven (ranging from 1 to 67 rows per site, with
      thinner coverage in regions such as the Northeast), evaluation requires site-grouped splits
      to prevent data leakage, and the dataset is intended for research exploration rather than
      field-level recommendations or carbon-credit accounting.
    """
)

st.subheader("Model")
# Add model details here when ready.