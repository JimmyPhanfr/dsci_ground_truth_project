from pathlib import Path
import folium
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(page_title="SOC Forecaster — Similar Sites Map", layout="wide")

LABELS = st.session_state.get("display_labels", {})


def lbl(key: str) -> str:
    """Returns the human-readable display label for a session/model key."""
    return LABELS.get(key, key)


# ---------------------------------------------------------------------------
# Feature mappings & constants
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Data loading & site similarity helpers
# ---------------------------------------------------------------------------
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
            # Support legacy/alternate payload keys (such as soil_bd or mat_c)
            payload_key = next(
                (k for k, v in PAYLOAD_TO_FEATURE.items() if v == feat), None
            )
            if payload_key is None or payload_key not in field_payload:
                raise KeyError(
                    f"Missing required similarity feature '{feat}' in field_payload."
                )
            vals.append(float(field_payload[payload_key]))
    return np.array([vals], dtype=float)


def find_similar_sites(
    sites_df: pd.DataFrame,
    field_payload: dict | None = None,
    k: int = 5,
    features: list[str] | None = None,
) -> pd.DataFrame:
    """Finds the `k` most similar training sites using standardized Euclidean distance
    over `features`. If `field_payload` is None or empty, returns all sites.
    """
    if sites_df.empty or not field_payload:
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
    return df.rename(columns={col: lbl(col) for col in df.columns})


# ---------------------------------------------------------------------------
# Folium map rendering helpers
# ---------------------------------------------------------------------------
def exp_count_to_hex_color(count: float) -> str:
    """Assigns discrete colors based on experiment count for clear visual grouping."""
    if count <= 1:
        return "#F97316"
    if count <= 3:
        return "#FDBA74"
    if count <= 10:
        return "#FDE68A"
    if count <= 20:
        return "#60A5FA"
    return "#1D4ED8"


def build_sites_map(
    df: pd.DataFrame,
    show_similarity_rank: bool = False,
) -> folium.Map:
    """Renders a Folium map with human-readable field names in popups and tooltips."""
    if df.empty:
        return folium.Map(location=[39.8283, -98.5795], zoom_start=4)

    center_lat = float(df["site_latitude"].mean())
    center_lon = float(df["site_longitude"].mean())
    fmap = folium.Map(location=[center_lat, center_lon], zoom_start=3)

    for rank, (_, row) in enumerate(df.iterrows(), start=1):
        color_hex = exp_count_to_hex_color(row["num_of_experiments"])

        detail_lines = []
        for col_name, val in row.items():
            if col_name == "similarity_rank" and not show_similarity_rank:
                continue
            detail_lines.append(f"<b>{lbl(col_name)}:</b> {val}")

        popup_html = (
            "<div style='font-size:12px; line-height:1.45;'>"
            + "<br>".join(detail_lines)
            + "</div>"
        )

        count = int(row["num_of_experiments"])
        base_tooltip = f"{row['sitecode']} ({row['state_prov']}) | {lbl('num_of_experiments')}: {count}"
        tooltip_text = f"#{rank} {base_tooltip}" if show_similarity_rank else base_tooltip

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


# ---------------------------------------------------------------------------
# Main page layout
# ---------------------------------------------------------------------------
st.title("Similar Training Sites Map")
st.caption(
    "Explore training sites from the dataset used by the model. "
    "Marker colors represent experiment-count categories, "
    "ranging from orange (1 experiment) to dark blue (21+ experiments)."
)

if not SITES_INFO_PATH.exists():
    st.error(
        f"Could not find `{SITES_INFO_PATH}`. Run your dataset builder script first."
    )
    st.stop()

sites_df = load_dashboard_sites(SITES_INFO_PATH)
has_field = bool(st.session_state.get("field_submitted", False)) and bool(
    st.session_state.get("field_payload")
)

if has_field:
    st.success(
        f"Comparing against your field profile across: "
        f"`{', '.join(lbl(feat) for feat in SIMILARITY_FEATURES)}`."
    )
else:
    st.info(
        "Displaying all training sites so you can explore the map. "
        "Submit your field details in Step 1 to see the most similar sites."
    )

col1, col2 = st.columns([2, 2])
with col1:
    legend_html = f"""
        <div style="display:flex; align-items:center; flex-wrap:wrap; gap:14px; margin:6px 0 12px 0; font-size:0.9rem;">
            <b>{lbl('num_of_experiments')}:</b>
            <span style="display:flex; align-items:center; gap:5px;">
                <span style="width:14px; height:14px; border-radius:50%; background:#F97316; border:1px solid #1e293b;"></span>
                1
            </span>
            <span style="display:flex; align-items:center; gap:5px;">
                <span style="width:14px; height:14px; border-radius:50%; background:#FDBA74; border:1px solid #1e293b;"></span>
                2-3
            </span>
            <span style="display:flex; align-items:center; gap:5px;">
                <span style="width:14px; height:14px; border-radius:50%; background:#FDE68A; border:1px solid #1e293b;"></span>
                4-10
            </span>
            <span style="display:flex; align-items:center; gap:5px;">
                <span style="width:14px; height:14px; border-radius:50%; background:#60A5FA; border:1px solid #1e293b;"></span>
                11-20
            </span>
            <span style="display:flex; align-items:center; gap:5px;">
                <span style="width:14px; height:14px; border-radius:50%; background:#1D4ED8; border:1px solid #1e293b;"></span>
                21+
            </span>
        </div>
        """
    st.markdown(legend_html, unsafe_allow_html=True)

with col2:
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

displayed_sites = find_similar_sites(
    sites_df=sites_df,
    field_payload=st.session_state["field_payload"] if has_field else None,
    k=top_k,
    features=SIMILARITY_FEATURES,
)

display_df = format_for_display(displayed_sites)

map_col, table_col = st.columns([2, 2])

with map_col:
    st.subheader(
        f"Top {len(displayed_sites)} Most Similar Sites"
        if has_field
        else f"All Training Sites ({len(displayed_sites)})"
    )
    fmap = build_sites_map(
        df=displayed_sites,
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