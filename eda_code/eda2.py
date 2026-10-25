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


# %% Soil Data Exploration
# See how many unique sites are in the soil data
unique_sites_soil = df_soildata['sitecode'].nunique()
print(f"Number of unique sites in soil data: {unique_sites_soil}")

# %% See how many times a site code appears in the soil data
site_counts_soil = df_soildata['sitecode'].value_counts()
print("Site counts in soil data:")
print(site_counts_soil)

# Bar chart showing the number of samples per site in the soil data
plt.figure(figsize=(12, 6))
sns.barplot(x=site_counts_soil.index, y=site_counts_soil.values, palette="viridis")
plt.title('Number of Soil Samples per Site')
plt.xlabel('Site Code')
plt.ylabel('Number of Samples')
plt.xticks(rotation=45)
plt.show()

# %% Group the number of treatments by sitecode and see the distribution of treatments across sites
treatment_counts = df_treatments.groupby('sitecode').size().reset_index(name='treatment_count')
# Sort the treatment counts in descending order
treatment_counts = treatment_counts.sort_values(by='treatment_count', ascending=False)
print("Treatment counts by site:")
print(treatment_counts)

# %% See outliers in the number of treatments across sites using a boxplot
plt.figure(figsize=(10, 6))
sns.boxplot(x=treatment_counts['treatment_count'], color='lightcoral')
plt.title('Boxplot of Number of Treatments Across Sites')
plt.xlabel('Number of Treatments')
plt.show()

# %% See which sites are the outliers


# %% Print out which sites are the outliers in the number of treatments
Q1_treatments = treatment_counts['treatment_count'].quantile(0.25)
Q3_treatments = treatment_counts['treatment_count'].quantile(0.75)
IQR_treatments = Q3_treatments - Q1_treatments
outlier_treatments = treatment_counts[(treatment_counts['treatment_count'] < (Q1_treatments - 1.5 * IQR_treatments)) | (treatment_counts['treatment_count'] > (Q3_treatments + 1.5 * IQR_treatments))]
print("Outlier sites based on number of treatments:")
print(outlier_treatments[['sitecode', 'treatment_count']])

# %% Group the the duration of stay at site by sitecode and calculate the mean duration of stay for each site
# Convert the 'date' column to datetime format
df_mgmt['date'] = pd.to_datetime(df_mgmt['date'])
# Group by 'sitecode' and compute the earliest date, latest date, and duration
site_durations = df_mgmt.groupby('sitecode')['date'].agg(
    earliest_date='min',
    latest_date='max',
    duration=lambda x: x.max() - x.min()
).reset_index()

# Optional: If you want the duration formatted neatly in days as an integer
site_durations['duration_days'] = site_durations['duration'].dt.days

print(site_durations)

# %% See the distribution of duration of stay at sites
plt.figure(figsize=(10, 6))
sns.histplot(site_durations['duration_days'], bins=20, kde=True, color='skyblue')
plt.title('Distribution of Duration of Stay at Sites')
plt.xlabel('Duration (Days)')
plt.ylabel('Frequency')
plt.show()

# %% See the longest and shortest duration of stay at sites
longest_duration_site = site_durations.loc[site_durations['duration_days'].idxmax()]
shortest_duration_site = site_durations.loc[site_durations['duration_days'].idxmin()]
print(f"Longest duration of stay: {longest_duration_site['duration_days']} days at site {longest_duration_site['sitecode']}")
print(f"Shortest duration of stay: {shortest_duration_site['duration_days']} days at site {shortest_duration_site['sitecode']}")

# %% See outliers in the duration of stay at sites using a boxplot
plt.figure(figsize=(10, 6))
sns.boxplot(x=site_durations['duration_days'], color='lightgreen')
plt.title('Boxplot of Duration of Stay at Sites')
plt.xlabel('Duration (Days)')
plt.show()

# %% Print out which sites are the outliers in the duration of stay
Q1 = site_durations['duration_days'].quantile(0.25)
Q3 = site_durations['duration_days'].quantile(0.75)
IQR = Q3 - Q1
outliers = site_durations[(site_durations['duration_days'] < (Q1 -
    1.5 * IQR)) | (site_durations['duration_days'] > (Q3 + 1.5 * IQR))]
print("Outlier sites based on duration of stay:")
print(outliers[['sitecode', 'duration_days']])

# %% See the distribution of soil types in the soil data
b_texture_class = df_soildata['b_texture_class'].value_counts()
print("Soil type distribution:")
print(b_texture_class)
# make a bar chart for the distribution of soil types
plt.figure(figsize=(10, 6))
sns.barplot(x=b_texture_class.index, y=b_texture_class.values, palette="pastel")
plt.title('Distribution of Texture types in Soil Data')
plt.xlabel('Texture Type')
plt.ylabel('Count')
plt.show()


# %% Pie chart for soil type distribution
plt.figure(figsize=(8, 6))
plt.pie(b_texture_class.values, labels=b_texture_class.index, autopct='%1.1f%%')
plt.title('Distribution of Texture types in Soil Data')
plt.show()

# %% SOC Box and whisker plot by soil type
# Show the plot, order by the median SOC values for each soil type descending
order = df_soildata.groupby('b_texture_class')['b_soc'].median().sort_values(ascending=False).index
plt.figure(figsize=(12, 6))
sns.boxplot(x='b_texture_class', y='b_soc', data=df_soildata, order=order, palette="Set2")
plt.title('SOC Distribution by Soil Texture Type (Ordered by Median SOC)')
plt.xlabel('Soil Texture Type')
plt.ylabel('SOC')
plt.xticks(rotation=45)
plt.show()

# %% Show types of treatments in the treatments dataset,
treat_no = df_treatments['treat_no'].value_counts()

# Show counts of treatment types in a bar chart
plt.figure(figsize=(10, 6))
sns.barplot(x=treat_no.index, y=treat_no.values, palette="muted")
plt.title('Distribution of Treatment Types')
plt.xlabel('Treatment Type')
plt.ylabel('Count')
plt.xticks(rotation=45)
plt.show()

# # %% See how treatment types are distributed across textures in a heatmap
# treatment_texture_distribution = df_treatments.groupby(['b_texture_class', 'treat_no']).size().unstack(fill_value=0)

# # Create a heatmap of the treatment texture distribution
# plt.figure(figsize=(12, 8))
# sns.heatmap(treatment_texture_distribution, annot=True, cmap="YlGnBu")
# plt.title('Distribution of Treatment Types Across Soil Textures')
# plt.xlabel('Treatment Type')
# plt.ylabel('Soil Texture Type')
# plt.show()

