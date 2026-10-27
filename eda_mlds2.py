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

# %% Check how the type of cropping system implemented impacts carbon gain
if 'eu_crop_cat' in df.columns:
  plt.figure(figsize=(10, 5))
  sns.boxplot(
      data=df, x='eu_crop_cat', y='target_b_soc_diff', palette='Set2'
  )
  plt.title(
      'Net SOC Gain by Type of Cropping System',
      fontsize=12,
      weight='bold',
  )
  plt.xlabel('Type of Cropping System', fontsize=10)
  plt.ylabel('Net SOC Difference', fontsize=10)
  plt.xticks(rotation=45)
  plt.axhline(0, color='red', linestyle='--', linewidth=1)
  plt.tight_layout()
  plt.show()

# %% Count number of instances of crop_cat
if 'eu_crop_cat' in df.columns:
  # Get raw counts
  crop_counts = df['eu_crop_cat'].value_counts()

  # Get percentages
  crop_percentages = df['eu_crop_cat'].value_counts(normalize=True) * 100

  # Combine into a clean summary dataframe
  crop_summary = pd.DataFrame(
      {'Count': crop_counts, 'Percentage (%)': crop_percentages.round(2)}
  )

  print('--- Frequency Summary: eu_crop_cat ---')
  print(crop_summary.to_string())

  plt.figure(figsize=(10, 6))
  ax = sns.countplot(
      data=df,
      x='eu_crop_cat',
      order=df['eu_crop_cat'].value_counts().index,  # Sort bars descending
      palette='viridis',
  )

  plt.title(
      'Frequency Distribution of Crop Categories (eu_crop_cat)',
      fontsize=14,
      weight='bold',
  )
  plt.xlabel('Crop Category', fontsize=12)
  plt.ylabel('Frequency (Number of Plots)', fontsize=12)
  plt.xticks(rotation=45, ha='right')

  # Optional: Add data labels on top of each bar for extra clarity
  for p in ax.patches:
    ax.annotate(
        f'{int(p.get_height())}',
        (p.get_x() + p.get_width() / 2.0, p.get_height()),
        ha='center',
        va='center',
        xytext=(0, 5),
        textcoords='offset points',
        fontsize=10,
    )

  plt.tight_layout()
  plt.show()
else:
  print("The column 'eu_crop_cat' was not found in ml_df.")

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


# %% Bar chart of b_texture_class 
control_counts = (
    df['control_b_texture_class'].value_counts().reset_index()
)
control_counts.columns = ['Texture_Class', 'Count']
control_counts['Group'] = 'Control'

treatment_counts = (
    df['treatment_b_texture_class'].value_counts().reset_index()
)
treatment_counts.columns = ['Texture_Class', 'Count']
treatment_counts['Group'] = 'Treatment'

texture_comparison = pd.concat([control_counts, treatment_counts])

plt.figure(figsize=(12, 6))
sns.barplot(
    data=texture_comparison,
    x='Texture_Class',
    y='Count',
    hue='Group',
    palette=['#4c72b0', '#55a868'],  # Distinct colors for Control vs Treatment
)

plt.title(
    'Soil Texture Class Distribution: Control vs. Treatment',
    fontsize=14,
    weight='bold',
)
plt.xlabel('Soil Texture Class', fontsize=12)
plt.ylabel('Frequency (Number of Plots)', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.legend(title='Plot Type', fontsize=11, title_fontsize=12)
plt.tight_layout()

plt.show()

# %% 5 number summaries of sand, silt, clay percentages for control and treatment
texture_pairs = [
    ('Sand', 'control_b_sand', 'treatment_b_sand'),
    ('Silt', 'control_b_silt', 'treatment_b_silt'),
    ('Clay', 'control_b_clay', 'treatment_b_clay'),
]

# Reshape the data into a long format suitable for Seaborn boxplots
plot_data = []
for label, ctrl_col, treat_col in texture_pairs:
  if ctrl_col in df.columns and treat_col in df.columns:
    # Control data
    temp_ctrl = df[[ctrl_col]].copy()
    temp_ctrl['Value'] = temp_ctrl[ctrl_col]
    temp_ctrl['Texture Component'] = label
    temp_ctrl['Group'] = 'Control'

    # Treatment data
    temp_treat = df[[treat_col]].copy()
    temp_treat['Value'] = temp_treat[treat_col]
    temp_treat['Texture Component'] = label
    temp_treat['Group'] = 'Treatment'

    plot_data.append(temp_ctrl[['Value', 'Texture Component', 'Group']])
    plot_data.append(temp_treat[['Value', 'Texture Component', 'Group']])

# Combine into a single plotting dataframe
if plot_data:
  long_df = pd.concat(plot_data, ignore_index=True)

  # Create the box and whisker plots
  plt.figure(figsize=(10, 6))
  sns.boxplot(
      data=long_df,
      x='Texture Component',
      y='Value',
      hue='Group',
      palette=['#4c72b0', '#55a868'],  # Blue for Control, Green for Treatment
      showmeans=True, 
      meanprops={
          'marker': 'o',
          'markerfacecolor': 'white',
          'markeredgecolor': 'black',
      },
  )

  plt.title(
      'Soil Texture Distributions: Control vs. Treatment',
      fontsize=14,
      weight='bold',
  )
  plt.xlabel('Soil Texture Component', fontsize=12)
  plt.ylabel('Percentage (%)', fontsize=12)
  plt.legend(title='Plot Type', fontsize=11, title_fontsize=12)
  plt.tight_layout()
  plt.show()

# %% See how b_soc changes as the percentage of sand/silt/clay changes?
fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)

# Define the components to plot (using Control columns as an example)
# Change 'control_' to 'treatment_' to inspect the treatment side
components = [
    ('Sand (%)', 'control_b_sand', 'control_b_soc', '#4c72b0'),
    ('Silt (%)', 'control_b_silt', 'control_b_soc', '#55a868'),
    ('Clay (%)', 'control_b_clay', 'control_b_soc', '#c44e52'),
]

for i, (label, x_col, y_col, color) in enumerate(components):
  if x_col in df.columns and y_col in df.columns:
    # regplot automatically calculates and plots a linear regression line of best fit
    sns.regplot(
        data=df,
        x=x_col,
        y=y_col,
        ax=axes[i],
        scatter_kws={'alpha': 0.5, 'color': color},
        line_kws={
            'color': 'black',
            'linewidth': 2,
        },  # Black line of best fit
    )

    axes[i].set_title(f'SOC vs. {label}', fontsize=12, weight='bold')
    axes[i].set_xlabel(label, fontsize=11)
    # Only label the y-axis on the leftmost plot to keep things clean
    axes[i].set_ylabel(
        'Soil Organic Carbon (SOC)' if i == 0 else '', fontsize=11
    )

plt.suptitle(
    'Relationship Between Soil Texture Components and Soil Organic Carbon',
    fontsize=14,
    weight='bold',
    y=1.03,
)
plt.tight_layout()
plt.show()

# %% Frequency of comparisontypes
col_name = "comparisontype"
counts = df[col_name].value_counts()
percentages = df[col_name].value_counts(normalize=True) * 100

summary_df = pd.DataFrame(
      {'Count': counts, 'Percentage (%)': percentages.round(2)}
  )

print(f'--- Frequency Summary: {col_name} ---')
print(summary_df.to_string())

plt.figure(figsize=(12, 6))
ax = sns.countplot(
      data=df,
      x=col_name,
      order=df[col_name].value_counts().index,  # Sort bars descending
      palette='muted',
  )

plt.title(
      f'Frequency Distribution of Comparison Types ({col_name})',
      fontsize=14,
      weight='bold',
  )
plt.xlabel('Comparison Type', fontsize=12)
plt.ylabel('Frequency (Number of Plots)', fontsize=12)
plt.xticks(rotation=45, ha='right')

  # Add exact count labels on top of each bar
for p in ax.patches:
    ax.annotate(
        f'{int(p.get_height())}',
        (p.get_x() + p.get_width() / 2.0, p.get_height()),
        ha='center',
        va='center',
        xytext=(0, 5),
        textcoords='offset points',
        fontsize=10,
    )

plt.tight_layout()
plt.show()

# %%
