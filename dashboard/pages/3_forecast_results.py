import altair as alt
from model_adapter import get_model_bundle, predict_scenario_soc_diff
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SOC Forecaster — Results", layout="wide")

LABELS = st.session_state.get("display_labels", {})
SMALL_CHANGE_THRESHOLD = 0.02  # SOC % band treated as a small/near-zero change


# ---------------------------------------------------------------------------
# Display & classification helpers
# ---------------------------------------------------------------------------
def lbl(key: str) -> str:
    """Returns the human-readable display label for a session/model key."""
    return LABELS.get(key, key)


def format_df(df: pd.DataFrame) -> pd.DataFrame:
    """Renames DataFrame columns using display labels."""
    return df.rename(columns={col: lbl(col) for col in df.columns})


def classify_change(delta: float, threshold: float = SMALL_CHANGE_THRESHOLD) -> str:
    """Classifies predicted ΔSOC into Positive, Small Change, or Negative."""
    if abs(delta) <= threshold:
        return "Small Change"
    return "Positive" if delta > 0 else "Negative"


def badge_style(category: str) -> tuple[str, str, str]:
    """Returns (background_rgba, text_color, arrow_symbol) for a change category."""
    if category == "Positive":
        return ("rgba(22, 163, 74, 0.20)", "#4ade80", "↑")
    if category == "Negative":
        return ("rgba(220, 38, 38, 0.20)", "#f87171", "↓")
    return ("rgba(234, 179, 8, 0.20)", "#facc15", "≈")


# ---------------------------------------------------------------------------
# Session guards & model prediction
# ---------------------------------------------------------------------------
has_field = bool(st.session_state.get("field_submitted", False)) and bool(
    st.session_state.get("field_payload")
)

st.title("Step 3: Forecasted Change in SOC (ΔSOC)")
st.caption("Predicted change in Soil Organic Carbon (treatment minus control, in SOC %).")

if not has_field or "scenarios" not in st.session_state:
    st.warning("Missing field details or candidate practices. Start from Step 1 or check Step 2.")
    if st.button("Start Over"):
        st.switch_page("pages/1_field_input.py")
    st.stop()

baseline_payload = st.session_state["field_payload"]
scenarios = st.session_state["scenarios"]
df_scenarios = pd.DataFrame(scenarios)

try:
    bundle = get_model_bundle()
except Exception as exc:
    st.error(f"Could not load trained model bundle: {exc}")
    st.stop()

# Model predicts treatment - control ΔSOC in SOC %; estimated treatment SOC is additive
df_results = df_scenarios.copy()
df_results["predicted_delta_soc"] = predict_scenario_soc_diff(
    baseline_payload, scenarios, bundle
)
df_results["estimated_treatment_soc"] = (
    df_results["baseline_soc"].astype(float)
    + df_results["predicted_delta_soc"].astype(float)
)
df_results["change_category"] = df_results["predicted_delta_soc"].apply(classify_change)

# ---------------------------------------------------------------------------
# Scenario metric cards & status badges
# ---------------------------------------------------------------------------
cols = st.columns(min(len(df_results), 4))
for idx, (_, row) in enumerate(df_results.iterrows()):
    delta_val = float(row["predicted_delta_soc"])
    est_soc = float(row["estimated_treatment_soc"])
    base_soc = float(row["baseline_soc"])
    cat = row["change_category"]
    bg_color, fg_color, arrow = badge_style(cat)

    with cols[idx % len(cols)]:
        st.metric(
            label=row["scenario_name"],
            value=f"{delta_val:+.4f} SOC %",
        )
        st.markdown(
            f"""
            <div style="
                display: inline-block;
                padding: 3px 10px;
                border-radius: 999px;
                background-color: {bg_color};
                color: {fg_color};
                font-size: 0.85rem;
                font-weight: 600;
                margin-top: -6px;
                margin-bottom: 10px;
            ">
                {arrow} Est. {est_soc:.2f}% (from {base_soc:.2f}%) · {cat}
            </div>
            """,
            unsafe_allow_html=True,
        )

holdout = bundle.get("metadata", {}).get("holdout_check", {})
holdout_model = holdout.get("model", {})
if holdout_model:
    st.caption(
        "Holdout benchmark (26 held-out sites): "
        f"R² = {holdout_model.get('r2', float('nan')):+.3f}, "
        f"MAE = {holdout_model.get('mae', float('nan')):.3f} SOC %, "
        f"Direction AUC = {holdout_model.get('direction_auc', float('nan')):.3f}. "
        f"Small-change band: |ΔSOC| ≤ {SMALL_CHANGE_THRESHOLD:.2f} SOC %."
    )

# ---------------------------------------------------------------------------
# Comparison table & color-coded bar chart with 0.00 reference line
# ---------------------------------------------------------------------------
st.subheader("Forecast Comparison Table")
display_cols = [
    "scenario_name",
    "predicted_delta_soc",
    "estimated_treatment_soc",
    "change_category",
    "tillage_intensity",
    "cover_crop_type",
    "crop_rotation_length",
    "residue_management",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
    "fertilizer_type",
    "crop_rot_cat",
    "irrigation_type",
    "comparisontype",
]
formatted_results = format_df(df_results[display_cols]).rename(
    columns={
        "scenario_name": "Scenario Name",
        "predicted_delta_soc": "Predicted ΔSOC (SOC %)",
        "estimated_treatment_soc": "Est. Treatment SOC (%)",
        "change_category": "Change Category",
    }
)
st.dataframe(formatted_results, use_container_width=True, hide_index=True)

st.subheader("Predicted ΔSOC by Candidate Scenario")
chart_df = df_results[["scenario_name", "predicted_delta_soc", "change_category"]].copy()

color_scale = alt.Scale(
    domain=["Positive", "Small Change", "Negative"],
    range=["#22c55e", "#eab308", "#ef4444"],
)

bar_chart = (
    alt.Chart(chart_df)
    .mark_bar()
    .encode(
        x=alt.X(
            "scenario_name:N",
            title="Scenario Name",
            axis=alt.Axis(labelAngle=0, labelLimit=220),
            sort=None,
        ),
        y=alt.Y(
            "predicted_delta_soc:Q",
            title="Predicted ΔSOC (SOC %)",
        ),
        color=alt.Color(
            "change_category:N",
            title="SOC Change",
            scale=color_scale,
        ),
        tooltip=[
            alt.Tooltip("scenario_name:N", title="Scenario"),
            alt.Tooltip("predicted_delta_soc:Q", title="Predicted ΔSOC (SOC %)", format="+.4f"),
            alt.Tooltip("change_category:N", title="Category"),
        ],
    )
)

zero_line = (
    alt.Chart(pd.DataFrame({"y0": [0.0]}))
    .mark_rule(
        color="#e5e7eb",
        strokeWidth=2.5,
        opacity=0.9,
    )
    .encode(y="y0:Q")
)

combined_chart = (bar_chart + zero_line).properties(height=360)
st.altair_chart(combined_chart, use_container_width=True)

# ---------------------------------------------------------------------------
# Navigation controls
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2)
with col1:
    if st.button("← Change Candidate Practices"):
        st.switch_page("pages/2_select_practices.py")
with col2:
    if st.button("Start New Field Input"):
        st.switch_page("pages/1_field_input.py")