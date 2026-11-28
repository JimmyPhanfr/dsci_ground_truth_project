import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="SOC Forecaster — Similar Sites Map", layout="wide")
st.title("Similar Training Sites Map (Mockup)")
st.caption(
    "Preview nearest-neighbor training sites matching your field's soil and climate profile. "
    "Defaults to no sites selected until you submit field details and choose a site count."
)

SIMILARITY_COLS = [
    "clay_pct",
    "sand_pct",
    "silt_pct",
    "soil_bd",
    "baseline_soc",
    "temp_c",
    "map_mm",
    "elevation_m",
]


def get_mock_training_sites() -> pd.DataFrame:
    """Placeholder reference training sites for UI mockup testing."""
    return pd.DataFrame([
        {
            "site_id": "SITE-01",
            "site_name": "Watkinsville, GA (Piedmont)",
            "lat": 33.863,
            "lon": -83.407,
            "clay_pct": 32.0,
            "sand_pct": 44.0,
            "silt_pct": 24.0,
            "soil_bd": 1.28,
            "baseline_soc": 1.35,
            "temp_c": 16.5,
            "map_mm": 1240.0,
            "elevation_m": 235.0,
            "observed_practice": "No-Till + Cover Crop",
            "observed_delta_soc": 0.24,
        },
        {
            "site_id": "SITE-02",
            "site_name": "Ames, IA (Des Moines Lobe)",
            "lat": 42.031,
            "lon": -93.620,
            "clay_pct": 26.0,
            "sand_pct": 34.0,
            "silt_pct": 40.0,
            "soil_bd": 1.18,
            "baseline_soc": 2.90,
            "temp_c": 9.8,
            "map_mm": 890.0,
            "elevation_m": 290.0,
            "observed_practice": "Strip-Till + Rye Cover",
            "observed_delta_soc": 0.19,
        },
        {
            "site_id": "SITE-03",
            "site_name": "Manhattan, KS (Flint Hills)",
            "lat": 39.184,
            "lon": -96.572,
            "clay_pct": 28.0,
            "sand_pct": 22.0,
            "silt_pct": 50.0,
            "soil_bd": 1.22,
            "baseline_soc": 2.10,
            "temp_c": 12.6,
            "map_mm": 840.0,
            "elevation_m": 325.0,
            "observed_practice": "No-Till + Diverse Rotation",
            "observed_delta_soc": 0.16,
        },
        {
            "site_id": "SITE-04",
            "site_name": "Lamberton, MN (SW Research)",
            "lat": 44.238,
            "lon": -95.312,
            "clay_pct": 30.0,
            "sand_pct": 28.0,
            "silt_pct": 42.0,
            "soil_bd": 1.20,
            "baseline_soc": 2.65,
            "temp_c": 8.1,
            "map_mm": 680.0,
            "elevation_m": 345.0,
            "observed_practice": "Cover Crop + Manure",
            "observed_delta_soc": 0.28,
        },
        {
            "site_id": "SITE-05",
            "site_name": "Griffin, GA (Southern Piedmont)",
            "lat": 33.247,
            "lon": -84.264,
            "clay_pct": 35.0,
            "sand_pct": 42.0,
            "silt_pct": 23.0,
            "soil_bd": 1.31,
            "baseline_soc": 1.25,
            "temp_c": 17.1,
            "map_mm": 1270.0,
            "elevation_m": 260.0,
            "observed_practice": "Minimum Till + Legume Cover",
            "observed_delta_soc": 0.21,
        },
        {
            "site_id": "SITE-06",
            "site_name": "Mandan, ND (Northern Plains)",
            "lat": 46.826,
            "lon": -100.889,
            "clay_pct": 24.0,
            "sand_pct": 36.0,
            "silt_pct": 40.0,
            "soil_bd": 1.15,
            "baseline_soc": 2.40,
            "temp_c": 6.2,
            "map_mm": 430.0,
            "elevation_m": 530.0,
            "observed_practice": "No-Till + Perennial Phase",
            "observed_delta_soc": 0.31,
        },
    ])


def find_similar_sites(base_payload: dict, sites_df: pd.DataFrame, k: int) -> pd.DataFrame:
    """Finds the k most similar training sites in standardized soil + site feature space."""
    if k <= 0 or sites_df.empty:
        return pd.DataFrame()

    k_actual = min(k, len(sites_df))
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(sites_df[SIMILARITY_COLS])
    user_vec = np.array([[base_payload[col] for col in SIMILARITY_COLS]], dtype=float)
    x_user_scaled = scaler.transform(user_vec)

    nn = NearestNeighbors(n_neighbors=k_actual, metric="euclidean")
    nn.fit(X_train_scaled)
    distances, indices = nn.kneighbors(x_user_scaled)

    matched = sites_df.iloc[indices[0]].copy()
    matched["distance"] = np.round(distances[0], 3)
    matched["similarity_pct"] = np.round(100.0 / (1.0 + distances[0]), 1)
    return matched


has_field = "field_payload" in st.session_state
sites_df = get_mock_training_sites()

ctrl_col1, ctrl_col2 = st.columns([2, 2])
with ctrl_col1:
    # Default is 0 ("None — No sites selected")
    num_sites = st.selectbox(
        "Nearest training sites to display",
        options=[0, 1, 3, 5],
        index=0,
        format_func=lambda n: "None (No sites selected)" if n == 0 else f"Top {n} similar sites",
    )

with ctrl_col2:
    if has_field:
        st.success("Baseline field profile loaded from Step 1.")
    else:
        st.info("No field form submitted yet — you can still browse the empty map mockup or fill out Step 1.")

similar_sites = pd.DataFrame()
if num_sites > 0:
    if not has_field:
        st.warning("Submit your field details on Step 1 first so nearest-neighbor similarity can be computed.")
    else:
        similar_sites = find_similar_sites(st.session_state["field_payload"], sites_df, k=num_sites)

# Render Folium map (no markers placed when no sites are selected)
if not similar_sites.empty:
    center_lat = float(similar_sites["lat"].mean())
    center_lon = float(similar_sites["lon"].mean())
    zoom_level = 4
else:
    center_lat, center_lon = 39.8283, -98.5795
    zoom_level = 4

fmap = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_level)

for rank, (_, site) in enumerate(similar_sites.iterrows(), start=1):
    popup_html = (
        f"<b>#{rank}: {site['site_name']}</b><br>"
        f"Similarity: {site['similarity_pct']}% (dist: {site['distance']})<br>"
        f"Practice: {site['observed_practice']}<br>"
        f"Observed ΔSOC: {site['observed_delta_soc']:+.2f}"
    )
    folium.Marker(
        location=[site["lat"], site["lon"]],
        popup=folium.Popup(popup_html, max_width=260),
        tooltip=f"#{rank} {site['site_name']} ({site['similarity_pct']}%)",
        icon=folium.Icon(color="green" if rank == 1 else "blue", icon="leaf", prefix="fa"),
    ).add_to(fmap)

map_col, table_col = st.columns([3, 2])

with map_col:
    st_folium(fmap, width=None, height=420, use_container_width=True)

with table_col:
    st.subheader("Selected Reference Sites")
    if similar_sites.empty:
        st.caption("No sites selected. Choose a site count above after submitting Step 1 to populate matches.")
    else:
        st.dataframe(
            similar_sites[["site_name", "similarity_pct", "observed_practice", "observed_delta_soc"]],
            use_container_width=True,
            hide_index=True,
        )

st.divider()
if st.button("← Go to Step 1: Field Details"):
    st.switch_page("1_field_input.py")