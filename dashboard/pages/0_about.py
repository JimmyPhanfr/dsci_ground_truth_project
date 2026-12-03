from pathlib import Path
import streamlit as st

# ---------------------------------------------------------------------------
# Page configuration & header artwork
# ---------------------------------------------------------------------------
st.set_page_config(page_title="SOC Forecaster — About", layout="wide")

HEADER_IMAGE_PATH = Path("dashboard") / "common" / "hudsonRiverSchool_thanatopsis.jpg"
# Fallback if placed directly in the project root or current working directory
if not HEADER_IMAGE_PATH.exists() and Path("hudsonRiverSchool_thanatopsis.jpg").exists():
    HEADER_IMAGE_PATH = Path("hudsonRiverSchool_thanatopsis.jpg")

if HEADER_IMAGE_PATH.exists():
    st.image(
        str(HEADER_IMAGE_PATH),
        caption="Header art: Hudson River School landscape (Thanatopsis)",
        use_container_width=True,
    )

st.title("Soil Organic Carbon (ΔSOC) Forecaster")
st.subheader("Developed by Team Ground Truth: Jimmy Phan, Andi Covel, and Ethan Mote")
st.caption("Translating agronomic research and machine learning into interactive scenario exploration.")

st.divider()

# ---------------------------------------------------------------------------
# 1. Project overview
# ---------------------------------------------------------------------------
st.subheader("Project Overview")
st.markdown(
    "Escalating agricultural demand puts growing pressure on soil health, yet evaluating management "
    "strategies often requires costly, multi-year field trials. This project pairs traditional soil "
    "measurements with machine learning to forecast how agricultural practices affect **Soil Organic "
    "Carbon (SOC)**—a core indicator of soil health and Soil Organic Matter."
)
st.markdown(
    "Following a four-phase data science workflow, the team processes data from the **North American Project "
    "to Evaluate Soil Health Measurements (NAPESHM)** using the treatment-minus-control SOC "
    "difference as the target, train and validate regression models across environments, and provide "
    "this interactive dashboard so stakeholders can simulate practice combinations and explore similar "
    "research sites."
)

st.divider()

# ---------------------------------------------------------------------------
# 2. Dataset & modeling summaries
# ---------------------------------------------------------------------------
col_data, col_model = st.columns(2)

with col_data:
    st.subheader("Dataset: NAPESHM-Derived Data")
    st.markdown(
        "- **Source & Scope:** Built from NAPESHM (Soil Health Institute / USDA Ag Data Commons) "
        "across **78 sites** in the U.S. and Mexico (932 raw comparison rows; **771 deduplicated** "
        "control–treatment pairs after merging duplicate comparison labels and stripping whitespace)."
    )
    st.markdown(
        "- **Target & Predictors:** Predicts SOC change (`target_b_soc_diff`, centered near zero) "
        "using pre-treatment/baseline soil properties, site climate/elevation, and management practice "
        "changes—excluding post-treatment soil measurements to prevent target leakage."
    )
    st.markdown(
        "- **Key Caveats:** Uneven site counts (1 to 67 rows per site) and regional coverage mean "
        "demonstrate the exploratory nature of this tool. Further research is needed to validate model predictions "
        "and quantify uncertainty for specific field conditions."
    )

with col_model:
    st.subheader("Modeling & Validation Summary")
    st.markdown(
        "- **Site-Grouped Evaluation:** Uses a **26-site held-out test set** and **5-fold site-grouped "
        "cross-validation** (`GroupKFold` on `sitecode`) so site-level patterns do not leak across splits."
    )
    st.markdown(
        "- **Models & Tuning:** Evaluated Random Forest, XGBoost, LightGBM, and Ridge across raw, "
        "compact, and engineered feature sets (including `lnRR` targets and Optuna tuning). Tuned "
        "**XGBoost** and **Random Forest** outperformed a zero-change baseline on held-out sites."
    )
    st.markdown(
        "- **Takeaway & Drivers:** Models are strongest at **ranking practices** and **predicting "
        "direction of SOC change** rather than exact magnitudes; baseline SOC/aridity/organic inputs "
        "drive predictions, and site-specific anomalies can skew individual features."
    )

st.divider()

# ---------------------------------------------------------------------------
# 3. Final model holdout metrics
# ---------------------------------------------------------------------------
st.subheader("Final Model Metrics")
st.markdown(
    "The final model is a **tuned Random Forest** trained on a **compact feature set** built "
    "by removing redundant features and engineering domain features. "
    "The model metrics and the limited training dataset indicate the SOC Forecasting model "
    "best suited for **exploratory research and relative comparison** rather than farm-level carbon accounting."
)
st.markdown(
    """
| Metric / Detail | Value | Interpretation & Context |
| :--- | :--- | :--- |
| **MAE** | `0.1817` | Average absolute prediction error on target SOC change (baseline target SD ≈ `0.35`). |
| **RMSE** | `0.2403` | Root-mean-squared error on target SOC change, penalizing larger errors more heavily than MAE. |
| **R² (95% CI)** | `0.1960` (`[+0.0681, +0.2794]`) | Proportion of variance in SOC change explained across held-out sites, with a positive 95% confidence interval. |
| **Directional AUC** | `0.71` | Beats a baseline classifier and supports ranking candidate scenarios by likely direction of SOC change. |
"""
)

st.divider()

# ---------------------------------------------------------------------------
# 4. Workflow guide & quick navigation
# ---------------------------------------------------------------------------
st.subheader("How to Use This Dashboard")
st.markdown(
    "**1. Field & Practices:** Enter the soil texture, bulk density, baseline SOC, site climate/"
    "elevation, and current practices for your field.\n"
)
st.markdown(
    "**2. Select Scenario Practices:** Combine practice adjustments into custom scenarios to test "
    "together.\n"
)
st.markdown(
    "**3. Forecast Results:** Compare predicted ΔSOC across your queued scenarios.\n"
)
st.markdown(
    "**4. Similar Sites Map:** Explore nearby/similar training sites on an interactive map."
)
st.markdown(
    "**5. Start Over:** Use buttons on sidebar to view current field information or "
    "reset the field payload and scenario queue to begin a new analysis."
)

col_nav1, col_nav2 = st.columns(2)
with col_nav1:
    if st.button("🌱 Start: Enter Field & Practices", type="primary", use_container_width=True):
        st.switch_page("pages/1_field_input.py")
with col_nav2:
    if st.button("🗺️ Explore Similar Sites Map", use_container_width=True):
        st.switch_page("pages/4_sites_map.py")