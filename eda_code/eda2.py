# %% Import Libraries
# Core Data Libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# %% Configure visualization defaults for cleaner charts
sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 6)

# %% Load the four main datasets
df_mgmt = pd.read_csv("../data_sources/NAPESHM Datasets/CSV Files/mgmtdata.csv", low_memory=False)
                    #   "data_sources/NAPESHM Datasets/CSV Files/mgmtdata.csv"
df_sites = pd.read_csv("../data_sources/NAPESHM Datasets/CSV Files/sites.csv", low_memory=False)
df_treatments = pd.read_csv("../data_sources/NAPESHM Datasets/CSV Files/treatments.csv", low_memory=False)
df_soildata = pd.read_csv("../data_sources/NAPESHM Datasets/CSV Files/soildata.csv", low_memory=False)

# %% See shapes of the four datasets
print(f"Management Data Shape: {df_mgmt.shape}")
print(f"Sites Data Shape: {df_sites.shape}")
print(f"Treatments Data Shape: {df_treatments.shape}")
print(f"Soil Data Shape: {df_soildata.shape}")

# %% see the first few rows of each dataset
print("Management Data Sample:")
print(df_mgmt.head())
print("\nSites Data Sample:")
print(df_sites.head())
print("\nTreatments Data Sample:")
print(df_treatments.head())
print("\nSoil Data Sample:")
print(df_soildata.head())


# %%
# TODO: 