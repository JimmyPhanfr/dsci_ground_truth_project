import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data_sources\\NAPESHM Datasets\\CSV Files\\treatments.csv",
    low_memory=False
)

print("Data types:")
print(df.dtypes)
print("Shape before removing duplicates:", df.shape)

duplicate_rows = df.duplicated()
print("Duplicate rows:", duplicate_rows.sum())

# Remove exact duplicate records before dropping a column
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)

print("Missing values:")
print(df.isnull().sum())

heat_df = df.dropna(subset=["eu_crop_cat", "eu_tillage"])
print("Rows available for heatmap:", len(heat_df))

heat_data = pd.crosstab(heat_df["eu_crop_cat"], heat_df["eu_tillage"])

if heat_data.empty:
    print("No data available for eu_crop_cat and eu_tillage.")
else:
    plt.figure(figsize=(12, 8))
    sns.heatmap(heat_data, cmap="YlGnBu", annot=True, fmt="d")
    plt.title("Treatment Records by Crop Category and Tillage")
    plt.xlabel("Tillage")
    plt.ylabel("Crop category")
    plt.tight_layout()
    plt.savefig("eda_outputs/treatments_heatmap.png", dpi=200)
    plt.close()
    print("Saved eda_outputs/treatments_heatmap.png")