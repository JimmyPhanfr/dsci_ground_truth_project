from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="SOC Forecaster — Similar Sites Map", layout="wide")
st.title("Similar Training Sites Map")
st.caption(
    "Explore training sites from the dataset used by the model."
    "Markers shift from orange (fewer experiments) to blue (more experiments)."
)

SITES_INFO_PATH = Path("dashboard") / "common" / "dashboard_sites_info.csv"

SIMILARITY_FEATURES = [
    "clay_pct",
    "sand_pct",
    "silt_pct",
    "bd_2mm",
    "temp_c",
    "map_mm",
    "elevation_m",
]

FEATURE_TO_CSV_COL = {
    "clay_pct": "median_clay_%",
    "sand_pct": "median_sand_%",
    "silt_pct": "median_silt_%",
    "bd_2mm": "median_bd_2mm",
    "temp_c": "site_mean_temp",
    "map_mm": "site_precip",
    "elevation_m": "site_elevation",
}

PAYLOAD_TO_FEATURE = {
    "clay_pct": "clay_pct",
    "sand_pct": "sand_pct",
    "silt_pct": "silt_pct",
    "soil_bd": "bd_2mm",
    "mat_c": "temp_c",
    "map_mm": "map_mm",
    "elevation_m": "elevation_m",
}

# Human-readable labels for map popups and the Site Details table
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
    "map_mm": "Annual Precipitation (mm)",
    "elevation_m": "Elevation (m)",
    "tillage_intensity": "Tillage Intensity",
    "crop_rotation_length": "Crop Rotation Length",
    "residue_management": "Residue Management",
    "cover_crop_type": "Cover Crop Type",
    "total_crops": "Total Crops",
    "fertilizer_type": "Fertilizer Type",
    "crop_rot_cat": "Crop Rotation Category",
}


@st.cache_data
def load_dashboard_sites(csv_path: Path) -> pd.DataFrame:
    """Loads the pre-joined site metadata and median soil summary table."""
    return pd.read_csv(csv_path)


def _extract_user_feature_vector(field_payload: dict) -> np.ndarray:
    """Extracts the 7 similarity features in exact SIMILARITY_FEATURES order."""
    vals = []
    for feat in SIMILARITY_FEATURES:
        if feat in field_payload:
            vals.append(float(field_payload[feat]))
        else:
            payload_key = next(
                (k for k, v in PAYLOAD_TO_FEATURE.items() if v == feat), None
            )
            if payload_key is None or payload_key not in field_payload:
                raise KeyError(f"Missing required similarity feature '{feat}' in field_payload.")
            vals.append(float(field_payload[payload_key]))
    return np.array([vals], dtype=float)


def find_similar_sites(
    sites_df: pd.DataFrame,
    field_payload: dict | None = None,
    k: int = 5,
    features: list[str] | None = None,
) -> pd.DataFrame:
    """
    Finds the `k` most similar training sites using standardized Euclidean distance
    over `features`. If `field_payload` is None or empty, returns all sites.
    """
    if sites_df.empty:
        return sites_df.copy()

    if not field_payload:
        return sites_df.copy()

    active_features = features if features is not None else SIMILARITY_FEATURES
    csv_cols = [FEATURE_TO_CSV_COL[f] for f in active_features]

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(sites_df[csv_cols])

    user_vec = _extract_user_feature_vector(field_payload)
    x_user_scaled = scaler.transform(user_vec)

    k_actual = max(1, min(int(k), len(sites_df)))
    nn = NearestNeighbors(n_neighbors=k_actual, metric="euclidean")
    nn.fit(X_train_scaled)

    distances, indices = nn.kneighbors(x_user_scaled)
    matched = sites_df.iloc[indices[0]].copy()
    matched.insert(0, "similarity_rank", range(1, len(matched) + 1))
    matched["similarity_pct"] = np.round(100.0 / (1.0 + distances[0]), 1)
    matched["similarity_distance"] = np.round(distances[0], 3)
    return matched


def format_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """Renames columns to human-readable labels for table and popup rendering."""
    rename_map = {col: DISPLAY_LABELS.get(col, col) for col in df.columns}
    return df.rename(columns=rename_map)


def exp_count_to_hex_color(
    count: float,
    min_count: float,
    max_count: float,
) -> str:
    """
    Interpolates linearly from Orange (#f97316) at `min_count` to
    Blue (#1d4ed8) at `max_count` based on `num_of_experiments`.
    """
    if max_count <= min_count:
        t = 0.5
    else:
        t = float(np.clip((count - min_count) / (max_count - min_count), 0.0, 1.0))

    r = round(249 + (29 - 249) * t)
    g = round(115 + (78 - 115) * t)
    b = round(22 + (216 - 22) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def build_sites_map(
    df: pd.DataFrame,
    min_exp: float,
    max_exp: float,
    show_similarity_rank: bool = False,
) -> folium.Map:
    """Renders a Folium map with human-readable field names in popups and tooltips."""
    if df.empty:
        return folium.Map(location=[39.8283, -98.5795], zoom_start=4)

    center_lat = float(df["site_latitude"].mean())
    center_lon = float(df["site_longitude"].mean())
    fmap = folium.Map(location=[center_lat, center_lon], zoom_start=4)

    for rank, (_, row) in enumerate(df.iterrows(), start=1):
        color_hex = exp_count_to_hex_color(
            row["num_of_experiments"], min_exp, max_exp
        )

        detail_lines = []
        for col_name, val in row.items():
            if col_name == "similarity_rank" and not show_similarity_rank:
                continue
            label = DISPLAY_LABELS.get(col_name, col_name)
            detail_lines.append(f"<b>{label}:</b> {val}")

        popup_html = (
            "<div style='font-size:12px; line-height:1.45;'>"
            + "<br>".join(detail_lines)
            + "</div>"
        )

        tooltip_text = (
            f"#{rank} {row['sitecode']} ({row['state_prov']}) | "
            f"{DISPLAY_LABELS['num_of_experiments']}: {int(row['num_of_experiments'])}"
            if show_similarity_rank
            else f"{row['sitecode']} ({row['state_prov']}) | "
            f"{DISPLAY_LABELS['num_of_experiments']}: {int(row['num_of_experiments'])}"
        )

        folium.CircleMarker(
            location=[float(row["site_latitude"]), float(row["site_longitude"])],
            radius=8,
            color="#1e293b",
            weight=1.2,
            fill=True,
            fill_color=color_hex,
            fill_opacity=0.88,
            popup=folium.Popup(popup_html, max_width=340),
            tooltip=tooltip_text,
        ).add_to(fmap)

    return fmap


# --- Main Page Execution ---
if not SITES_INFO_PATH.exists():
    st.error(
        f"Could not find `{SITES_INFO_PATH}`. Run your dataset builder script first."
    )
    st.stop()

sites_df = load_dashboard_sites(SITES_INFO_PATH)
has_field = "field_payload" in st.session_state and bool(st.session_state["field_payload"])

min_exp = float(sites_df["num_of_experiments"].min())
max_exp = float(sites_df["num_of_experiments"].max())

ctrl_col1, ctrl_col2 = st.columns([2, 3])
with ctrl_col1:
    if has_field:
        top_k = st.slider(
            "Number of most similar sites to display",
            min_value=1,
            max_value=10,
            value=min(5, len(sites_df)),
            step=1,
        )
    else:
        top_k = len(sites_df)
        st.caption("Showing all sites until baseline field stats are submitted in Step 1.")

with ctrl_col2:
    if has_field:
        st.success(
            f"Comparing against your Step 1 field profile across: `{', '.join(DISPLAY_LABELS.get(feat, feat) for feat in SIMILARITY_FEATURES)}`."
        )
    else:
        st.info(
            "No baseline field stats submitted yet — displaying all training sites so you can explore the map."
        )

st.markdown(
    f"""
    <div style="display:flex; align-items:center; gap:10px; margin:6px 0 12px 0; font-size:0.9rem;">
        <span><b>{DISPLAY_LABELS['num_of_experiments']}:</b></span>
        <span style="display:inline-block; width:14px; height:14px; border-radius:50%; background:#f97316; border:1px solid #1e293b;"></span>
        <span>Fewer ({int(min_exp)})</span>
        <div style="width:140px; height:10px; border-radius:5px; background:linear-gradient(to right, #f97316, #1d4ed8);"></div>
        <span>More ({int(max_exp)})</span>
        <span style="display:inline-block; width:14px; height:14px; border-radius:50%; background:#1d4ed8; border:1px solid #1e293b;"></span>
    </div>
    """,
    unsafe_allow_html=True,
)

displayed_sites = find_similar_sites(
    sites_df=sites_df,
    field_payload=st.session_state["field_payload"] if has_field else None,
    k=top_k,
    features=SIMILARITY_FEATURES,
)

display_df = format_for_display(displayed_sites)

map_col, table_col = st.columns([3, 2])

with map_col:
    st.subheader(
        f"Top {len(displayed_sites)} Most Similar Sites"
        if has_field
        else f"All Training Sites ({len(displayed_sites)})"
    )
    fmap = build_sites_map(
        df=displayed_sites,
        min_exp=min_exp,
        max_exp=max_exp,
        show_similarity_rank=has_field,
    )
    st_folium(fmap, width=None, height=460, use_container_width=True)

with table_col:
    st.subheader("Site Details")
    st.caption("Click any marker on the map to inspect all fields, or browse the table below.")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

st.divider()
if st.button("← Go to Step 1: Field Details"):
    st.switch_page("pages/1_field_input.py")