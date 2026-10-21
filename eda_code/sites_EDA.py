import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data_sources\\NAPESHM Datasets\\CSV Files\\sites.csv",
    low_memory=False
)

print(df.dtypes)

# Remove Mexico, while keeping rows with a missing country value
country_clean = df["country"].astype("string").str.strip().str.casefold()
df = df[country_clean.ne("mexico").fillna(True)].copy()

# Remove columns not needed for this analysis
df = df.drop(columns=["studyname", "start_year"], errors="ignore")

print(df["country"].value_counts(dropna=False))
print("Shape before removing duplicates:", df.shape)

duplicate_rows_df = df[df.duplicated()]
print("Number of duplicated rows:", len(duplicate_rows_df))

df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)

print("Missing values in heatmap columns:")
print(df[["state_prov", "eu_type"]].isnull().sum())

# Only remove rows missing the fields used in the heatmap
heat_df = df.dropna(subset=["state_prov", "eu_type"])

heat_data = pd.crosstab(heat_df["state_prov"], heat_df["eu_type"])

if heat_data.empty:
    print("No data available for state_prov and eu_type.")
else:
    top_states = heat_data.sum(axis=1).nlargest(12).index
    top_types = heat_data.sum(axis=0).nlargest(12).index
    heat_data = heat_data.loc[top_states, top_types]

    plt.figure(figsize=(12, 8))
    sns.heatmap(heat_data, cmap="YlGnBu", annot=True, fmt="d")
    plt.title("Number of Sites by State and Site Type")
    plt.xlabel("Site type")
    plt.ylabel("State")
    plt.tight_layout()
    plt.savefig("eda_outputs/sites_heatmap.png", dpi=200)
    plt.close()