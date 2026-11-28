import streamlit as st
import pandas as pd

st.set_page_config(page_title="SOC Forecaster — Results", layout="wide")
st.title("Step 3: Forecasted Change in SOC (ΔSOC)")

if "field_payload" not in st.session_state or "scenarios" not in st.session_state:
    st.warning("Missing field details or candidate practices. Start from Step 1.")
    if st.button("Start Over"):
        st.switch_page("pages/1_field_input.py")
    st.stop()
scenarios = st.session_state["scenarios"]
df_scenarios = pd.DataFrame(scenarios)


def predict_delta_soc(df: pd.DataFrame) -> pd.Series:
    """
    Placeholder inference function.
    Replace this body with your trained model pipeline:
        features = df[MODEL_FEATURE_COLS]
        return pd.Series(model.predict(features), index=df.index)
    """
    preds = []
    for _, row in df.iterrows():
        delta = 0.05
        if row["tillage_intensity"] == "None":
            delta += 0.14
        elif row["tillage_intensity"] == "Minimum":
            delta += 0.08
        if row["cover_crop_type"] != "None":
            delta += 0.12
        if row["fertilizer_type"] == "Organic":
            delta += 0.10
        preds.append(round(delta, 4))
    return pd.Series(preds, index=df.index)


df_results = df_scenarios.copy()
df_results["predicted_delta_soc"] = predict_delta_soc(df_results)

# Top-level summary metrics
cols = st.columns(min(len(df_results), 4))
for idx, (_, row) in enumerate(df_results.iterrows()):
    with cols[idx % len(cols)]:
        st.metric(
            label=row["scenario_name"],
            value=f"{row['predicted_delta_soc']:+.4f}",
            delta=f"Baseline SOC: {row['baseline_soc']:.2f}%",
        )

st.subheader("Forecast Comparison Table")
display_cols = [
    "scenario_name",
    "predicted_delta_soc",
    "tillage_intensity",
    "cover_crop_type",
    "crop_rotation_length",
    "residue_management",
    "total_crops",
    "fertilizer_type",
    "crop_rot_cat",
]
st.dataframe(df_results[display_cols], use_container_width=True)

st.subheader("Predicted ΔSOC by Candidate Scenario")
chart_df = df_results.set_index("scenario_name")[["predicted_delta_soc"]]
st.bar_chart(chart_df)

col1, col2 = st.columns(2)
with col1:
    if st.button("← Change Candidate Practices"):
        st.switch_page("pages/2_select_practices.py")
with col2:
    if st.button("Start New Field Input"):
        st.switch_page("pages/1_field_input.py")