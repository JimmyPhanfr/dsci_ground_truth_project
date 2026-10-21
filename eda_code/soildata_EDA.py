import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Load soil data
df = pd.read_csv(
    "data_sources\\NAPESHM Datasets\\CSV Files\\soildata.csv",
    low_memory=False
)

print("Data types:")
print(df.dtypes)
print("Shape before removing duplicates:", df.shape)

# Count and remove exact duplicate rows
duplicate_rows = df.duplicated()
print("Duplicate rows:", duplicate_rows.sum())

df = df.drop_duplicates().copy()
print("Shape after removing duplicates:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nColumn names:")
print(df.columns.tolist())

# Summarize SOC and other major soil variables
soil_terms = ("soc", "organic_carbon", "organic carbon", "sand", "silt", "clay", "texture", "bulk_density",
    "bulk density", "nitrogen", "phosphorus", "potassium", "conductivity", "soil_ph", "soil_ph", "_ph"
)

soil_columns = [
    col for col in df.columns
    if any(term in col.lower() for term in soil_terms)
]

if soil_columns:
    summary = df[soil_columns].copy()

    for col in soil_columns:
        summary[col] = pd.to_numeric(summary[col], errors="coerce")

    summary = summary.dropna(axis=1, how="all")

    if summary.shape[1] > 0:
        print("\nSoil variable ranges and summary statistics:")
        print(
            summary.describe()
            .loc[["count", "mean", "50%", "min", "max"]]
            .T
            .rename(columns={"50%": "median"})
        )
    else:
        print("No numeric soil-variable columns matched. Check soil_columns.")
else:
    print("No matching soil-variable columns found. Check the column names.")

# Counts and proportions for each soil texture class
texture_col = "b_texture_class"

if texture_col in df.columns:
    texture = df[texture_col].dropna().astype(str).str.strip()
    texture_counts = texture.value_counts()

    texture_summary = pd.DataFrame({
        "count": texture_counts,
        "percent": texture_counts.div(texture_counts.sum()).mul(100)
    })

    print("\nSoil texture-class counts and proportions:")
    print(texture_summary.round(2))
    print("Records missing texture class:", df[texture_col].isna().sum())
else:
    print(f"Column '{texture_col}' not found. Check the texture column name.")

# Number of soil records for each site
site_col = "sitecode"

if site_col in df.columns:
    print("\nNumber of records for each site:")
    print(df[site_col].value_counts(dropna=False).rename("record_count"))
else:
    print(f"Column '{site_col}' not found. Check the site column name.")

# Heatmap of the 12 sites and texture classes with the most records
if site_col in df.columns and texture_col in df.columns:
    heat_df = df.dropna(subset=[site_col, texture_col])
    print("\nRows available for heatmap:", len(heat_df))

    heat_data = pd.crosstab(
        heat_df[site_col],
        heat_df[texture_col]
    )

    if heat_data.empty:
        print("No data available for sitecode and b_texture_class.")
    else:
        top_sites = heat_data.sum(axis=1).nlargest(12).index
        top_textures = heat_data.sum(axis=0).nlargest(12).index
        heat_data = heat_data.loc[top_sites, top_textures]

        plt.figure(figsize=(12, 8))
        sns.heatmap(heat_data, cmap="YlGnBu", annot=True, fmt="d")
        plt.title("Soil Records by Site and Texture Class")
        plt.xlabel("Soil texture class")
        plt.ylabel("Site code")
        plt.tight_layout()
        plt.savefig("eda_outputs/soildata_heatmap.png", dpi=200)
        plt.close()
        print("Saved eda_outputs/soildata_heatmap.png")