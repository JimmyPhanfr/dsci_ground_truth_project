from pathlib import Path
import pandas as pd


# Script to build a dashboard-friendly CSV of site metadata and 
# median soil values for each sitecode in ml_dataset3.csv.
# The output CSV is used by the dashboard to display site information and 
# to find nearest-neighbor training sites for a given field's soil and climate profile.

def _select_median_sand_row(group: pd.DataFrame) -> pd.Series:
    """
    Selects the single row for a sitecode corresponding to the median
    `control_b_sand` value (or the sole row if there is only one entry).
    For even-length groups sorted by `control_b_sand`, picks the lower-middle
    row (`(n - 1) // 2`) so all soil columns come from an actual record.
    """
    sorted_group = group.sort_values(
        by="control_b_sand", ascending=True, na_position="last"
    ).reset_index(drop=True)
    mid_idx = (len(sorted_group) - 1) // 2
    row = sorted_group.iloc[mid_idx]

    return pd.Series(
        {
            "num_of_experiments": int(len(group)),
            "control_b_sand": row["control_b_sand"],
            "control_b_silt": row["control_b_silt"],
            "control_b_clay": row["control_b_clay"],
            "control_bd_2mm": row["control_bd_2mm"],
        }
    )


def build_dashboard_sites_info(
    sites_path: str | Path = Path("data_sources") / "NAPESHM Datasets" / "CSV Files" / "sites.csv",
    ml_dataset_path: str | Path = Path("ml_ready_datasets") / "ml_dataset3.csv",
    output_csv_path: str | Path | None = Path("dashboard") / "common" / "dashboard_sites_info.csv",
) -> pd.DataFrame:
    # 1. Load & duplicate source datasets
    sites_raw = pd.read_csv(Path(sites_path))
    ml_raw = pd.read_csv(Path(ml_dataset_path))

    # The are 161 rows in ml_raw that repeat a (site, control, treatment) pair. Remove duplicates 
    subset_cols = ["sitecode", "treatmentid_control", "treatmentid_treatment"]
    before_count = len(ml_raw)
    ml_raw = ml_raw.drop_duplicates(subset=subset_cols, keep="first").reset_index(drop=True)
    after_count = len(ml_raw)
    print(f"Dropped {before_count - after_count} duplicate rows ({before_count} -> {after_count}).")

    sites_cols = [
        "sitecode",
        "state_prov",
        "site_latitude",
        "site_longitude",
        "site_mean_temp",
        "site_precip",
        "site_elevation",
    ]
    sites_subset = sites_raw[sites_cols].copy()
    ml_copy = ml_raw.copy()

    # 2. Group ml_dataset3 by sitecode: keep soil values from the median control_b_sand row
    #    and count total appearances as `num_of_experiments`
    agg_records = []
    for sitecode, group in ml_copy.groupby("sitecode", sort=False):
        summary = _select_median_sand_row(group)
        summary["sitecode"] = sitecode
        agg_records.append(summary)

    ml_site_summary = pd.DataFrame(agg_records)
    ml_site_summary["num_of_experiments"] = ml_site_summary["num_of_experiments"].astype(int)


    # 3. Join site metadata with aggregated ml_dataset3 summary on sitecode
    combined = pd.merge(sites_subset, ml_site_summary, on="sitecode", how="inner")

    # 4. Rename soil columns to match dashboard schema
    combined = combined.rename(
        columns={
            "control_b_sand": "median_sand_%",
            "control_b_silt": "median_silt_%",
            "control_b_clay": "median_clay_%",
            "control_bd_2mm": "median_bd_2mm",
        }
    )

    # 5. Enforce exact column order
    final_cols = [
        "sitecode",
        "state_prov",
        "num_of_experiments",
        "site_latitude",
        "site_longitude",
        "site_mean_temp",
        "site_precip",
        "site_elevation",
        "median_sand_%",
        "median_silt_%",
        "median_clay_%",
        "median_bd_2mm",
    ]
    dashboard_sites_info = combined[final_cols].copy()

    # 6. Round coordinates to 3 decimals and soil metrics to 2 decimals
    dashboard_sites_info["site_longitude"] = dashboard_sites_info["site_longitude"].round(3)
    dashboard_sites_info["site_latitude"] = dashboard_sites_info["site_latitude"].round(3)

    for col in ["median_sand_%", "median_silt_%", "median_clay_%", "median_bd_2mm"]:
        dashboard_sites_info[col] = dashboard_sites_info[col].round(2)

    # 7. Save to CSV if an output path is provided
    if output_csv_path is not None:
        out_path = Path(output_csv_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        dashboard_sites_info.to_csv(out_path, index=False)

    return dashboard_sites_info


if __name__ == "__main__":
    df = build_dashboard_sites_info()
    print(f"Built dashboard_sites_info with {len(df)} rows and {len(df.columns)} columns.")
    print(df.head())