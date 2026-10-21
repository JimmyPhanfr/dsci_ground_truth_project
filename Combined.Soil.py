# import pandas as pd

# df1 = pd.read_csv(
#     "data_sources\\NAPESHM Datasets\\CSV Files\\mgmtdata.csv",
#     low_memory=False
# )

# df2 = pd.read_csv(
#     "data_sources\\NAPESHM Datasets\\CSV Files\\sites.csv",
#     low_memory=False
# )

# df3 = pd.read_csv(
#     "data_sources\\NAPESHM Datasets\\CSV Files\\treatments.csv",
#     low_memory=False
# )

# df4 = pd.read_csv(
#     "data_sources\\NAPESHM Datasets\\CSV Files\\soildata.csv",
#     low_memory=False
# )

# result = (
#     df1.merge(df2, on='sitecode', how="inner")
#         .merge(df3, on='sitecode', how="inner")
#         .merge(df4, on='sitecode', how="inner")
# )

# print("Merged shape:", result.shape)
# print("Merged columns:")
# print(result.columns.tolist())

# output_path = "NAPESHM_merged.csv"
# result.to_csv(output_path, index=False)

# print(f"Saved to: {output_path}")
# print("Merged dataset size:", result.shape)
# print(result.head().to_string())