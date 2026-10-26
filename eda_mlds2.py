# %% Import Libraries
# Core Data Libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
# Configure visualization defaults for cleaner charts
sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 6)

# %% Load the main dataset  
df = pd.read_csv('./ml_ready_datasets/ml_dataset2.csv', low_memory=False)


# %% Basic Overview and integrity checks of the dataset
print('--- DATASET SHAPE ---')
print(f'Total rows and columns: {df.shape}\n')

print('--- DATA TYPES & MISSING VALUES ---')
print(df.info())

print('\n--- SUMMARY STATISTICS (NUMERICAL COLS) ---')
print(df.describe())

# Print the columns with missing values
missing_columns = df.columns[df.isnull().any()].tolist()
print('Columns with Missing Values:')
print(missing_columns)

# %% See which sites have the most treatments and samples
treatment_counts = df.groupby('sitecode').size().reset_index(name='treatment_count')
# Sort the treatment counts in descending order
treatment_counts = treatment_counts.sort_values(by='treatment_count', ascending=False)
print(treatment_counts.head())

# %% Bar chart showing the number of treatments per site
plt.figure(figsize=(12, 6))
sns.barplot(x=treatment_counts['sitecode'], y=treatment_counts['treatment_count'], palette="viridis")
plt.title('Number of Treatments per Site')
plt.xlabel('Site Code')
plt.ylabel('Number of Treatments')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# %% Target Variable Distribution (net carbon gain)
# Visualize the distribution of the target variable (e.g., net difference in soil organic carbon)
plt.figure(figsize=(8, 5))
sns.histplot(
    df['target_b_soc_diff'], kde=True, color='forestgreen', bins=30
)
plt.title(
    'Distribution of Net Soil Organic Carbon Gain (Treatment - Control)',
    fontsize=12,
    weight='bold',
)
plt.xlabel('Net SOC Difference', fontsize=10)
plt.ylabel('Count', fontsize=10)
plt.axvline(
    0,
    color='red',
    linestyle='--',
    linewidth=1.5,
    label='No Change (Zero Line)',
)
plt.legend()
plt.tight_layout()
plt.show()

# %% Control vs Treatment Carbon Scatter Plot

plt.figure(figsize=(7, 7))
sns.scatterplot(
    data=df,
    x='control_b_soc',
    y='treatment_b_soc',
    hue='comparisontype',
    alpha=0.7,
    palette='deep',
)
# Add a 1:1 reference line (where treatment equals control)
lims = [
    min(df['control_b_soc'].min(), df['treatment_b_soc'].min()),
    max(df['control_b_soc'].max(), df['treatment_b_soc'].max()),
]
plt.plot(lims, lims, color='black', linestyle='--', label='1:1 Line (No Effect)')
plt.title('Baseline (Control) vs. Treated Soil Organic Carbon', fontsize=12)
plt.xlabel('Control SOC', fontsize=10)
plt.ylabel('Treatment SOC', fontsize=10)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()

# %% Impact of Management Practices on SOC gain
# Check how a key management practice (e.g., cover crops) impacts net carbon gain
if 'eu_cover_crops' in df.columns:
  plt.figure(figsize=(10, 5))
  sns.boxplot(
      data=df, x='eu_cover_crops', y='target_b_soc_diff', palette='Set2'
  )
  plt.title(
      'Net SOC Gain by Cover Crop Management Category',
      fontsize=12,
      weight='bold',
  )
  plt.xlabel('Cover Crop Category', fontsize=10)
  plt.ylabel('Net SOC Difference', fontsize=10)
  plt.xticks(rotation=45)
  plt.axhline(0, color='red', linestyle='--', linewidth=1)
  plt.tight_layout()
  plt.show()

# %% Check how tillage impacts carbon gain
if 'eu_tillage' in df.columns:
  plt.figure(figsize=(10, 5))
  sns.boxplot(
      data=df, x='eu_tillage', y='target_b_soc_diff', palette='Set2'
  )
  plt.title(
      'Net SOC Gain by Tillage Management Category',
      fontsize=12,
      weight='bold',
  )
  plt.xlabel('Tillage Category', fontsize=10)
  plt.ylabel('Net SOC Difference', fontsize=10)
  plt.xticks(rotation=45)
  plt.axhline(0, color='red', linestyle='--', linewidth=1)
  plt.tight_layout()
  plt.show()

# %% Check how the number of crop rotations impacts carbon gain
if 'eu_crop_rot' in df.columns:
  plt.figure(figsize=(10, 5))
  sns.boxplot(
      data=df, x='eu_crop_rot', y='target_b_soc_diff', palette='Set2'
  )
  plt.title(
      'Net SOC Gain by Number of Crop Rotations',
      fontsize=12,
      weight='bold',
  )
  plt.xlabel('Number of Crop Rotations', fontsize=10)
  plt.ylabel('Net SOC Difference', fontsize=10)
  plt.xticks(rotation=45)
  plt.axhline(0, color='red', linestyle='--', linewidth=1)
  plt.tight_layout()
  plt.show()

# %% Correlation heatmap of numberical features
plt.figure(figsize=(10, 8))
# Select numerical columns for correlation
num_cols = df.select_dtypes(include=[np.number]).columns
corr_matrix = df[num_cols].corr()

sns.heatmap(
    corr_matrix,
    annot=False,
    cmap='coolwarm',
    vmin=-1,
    vmax=1,
    linewidths=0.5,
    cbar_kws={'label': 'Pearson Correlation'},
)
plt.title('Correlation Matrix of Numerical Features', fontsize=12, weight='bold')
plt.tight_layout()
plt.show()

# %% See number of rows where the control_b_texture_class and treatment_b_texture_class differ
# Find rows where control and treatment texture classes do not match
mismatched_textures = df[
    df ['control_b_texture_class'] != df ['treatment_b_texture_class']
]

print(
    f'Number of rows with mismatched texture classes:'
    f' {len(mismatched_textures)}'
)
print(f'Total rows in dataset: {len(df )}')
print(
    f'Percentage mismatched:'
    f' {len(mismatched_textures) / len(df ) * 100:.2f}%'
)

# Optional: View a few examples to see how they differ
if len(mismatched_textures) > 0:
  print('\nSample mismatches:')
  print(
      mismatched_textures[
          ['sitecode', 'control_b_texture_class', 'treatment_b_texture_class']
      ].head()
  )


# %%
