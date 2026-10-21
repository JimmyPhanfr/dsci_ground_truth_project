# import pandas as pd
# import seaborn as sns
# import matplotlib
# matplotlib.use("Agg")
# import matplotlib.pyplot as plt

# df = pd.read_csv(
#     "data_sources\\NAPESHM Datasets\\CSV Files\\mgmtdata.csv",
#     low_memory=False
# )

# print("Data types:")
# print(df.dtypes)
# print("Shape before removing duplicates:", df.shape)

# duplicate_rows = df.duplicated()
# print("Duplicate rows:", duplicate_rows.sum())

# # Remove exact duplicate records while date is still included
# df = df.drop_duplicates()
# print("Shape after removing duplicates:", df.shape)

# print("Missing values:")
# print(df.isnull().sum())

# # Keep records that have the fields needed for this heatmap
# heat_df = df.dropna(subset=["category", "method"])
# print("Rows available for heatmap:", len(heat_df))

# heat_data = pd.crosstab(heat_df["category"], heat_df["method"])

# if heat_data.empty:
#     print("No data available for category and method.")
# else:
#     top_categories = heat_data.sum(axis=1).nlargest(12).index
#     top_methods = heat_data.sum(axis=0).nlargest(12).index
#     heat_data = heat_data.loc[top_categories, top_methods]

#     plt.figure(figsize=(12, 8))
#     sns.heatmap(heat_data, cmap="YlGnBu", annot=True, fmt="d")
#     plt.title("Management Records by Category and Method")
#     plt.xlabel("Method")
#     plt.ylabel("Category")
#     plt.tight_layout()
#     plt.savefig("eda_outputs/mgmtdata_heatmap.png", dpi=200)
#     plt.close()
#     print("Saved eda_outputs/mgmtdata_heatmap.png")
