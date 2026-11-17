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
df = pd.read_csv('./ml_ready_datasets/ml_dataset3.csv', low_memory=False)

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

# Check how many rows have identical control and treatment IDs
identical_pairs = df[
    df['treatmentid_control'] == df['treatmentid_treatment']
]

print(f'Number of rows with identical control and treatment IDs: {len(identical_pairs)}')

if len(identical_pairs) > 0:
  print('Found the following matching rows:')
  print(identical_pairs[['sitecode', 'comparisontype', 'treatmentid_control', 'treatmentid_treatment']])
else:
  print('Success! No row has the same control and treatment ID.')

# %% See which sites have the most treatments and samples
treatment_counts = df.groupby('sitecode').size().reset_index(name='treatment_count')
# Sort the treatment counts in descending order
treatment_counts = treatment_counts.sort_values(by='treatment_count', ascending=False)
print(treatment_counts.head())
# Bar chart showing the number of treatments per site
plt.figure(figsize=(12, 6))
sns.barplot(x=treatment_counts['sitecode'], y=treatment_counts['treatment_count'], palette="viridis")
plt.title('Number of Treatments per Site')
plt.xlabel('Site Code')
plt.ylabel('Number of Treatments')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

output_filename = 'eda_outputs/number_of_treatments_per_site.png'
plt.savefig(output_filename, dpi=300, bbox_inches='tight')
plt.close()
print(f'Plot successfully saved as {output_filename} in the project folder!')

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
# Define the list of categorical treatment columns
categorical_treatment_cols = [
    'treatment_eu_tillage',
    'treatment_eu_cover_crops',
    'treatment_eu_crop_rot',
    'treatment_eu_crop_cat',
    'treatment_eu_residue',
    'treatment_eu_irrigation',
    'treatment_eu_nutr_type',
]

# Filter to only include columns that exist in the dataframe
valid_cols = [col for col in categorical_treatment_cols if col in df.columns]

if not valid_cols:
  print('Error: None of the specified categorical columns were found in ml_dataset2.csv.')
else:
  sns.set_theme(style='whitegrid')

  # 3. Set up a multi-panel subplot grid (2 columns, dynamic rows)
  n_cols = 2
  n_rows = (len(valid_cols) + 1) // 2
  fig, axes = plt.subplots(nrows=n_rows, ncols=n_cols, figsize=(16, 5 * n_rows))
  axes = axes.flatten()

  for i, col in enumerate(valid_cols):
    # Generate boxplot on the specific subplot axis
    sns.boxplot(
        data=df,
        x=col,
        y='target_b_soc_diff',
        palette='Set2',
        hue=col,
        legend=False,
        ax=axes[i],
    )

    # Format title and labels
    clean_name = col.replace('treatment_', '').replace('_', ' ').title()
    axes[i].set_title(f'Net SOC Gain by {clean_name}', fontsize=11, weight='bold')
    axes[i].set_xlabel(clean_name, fontsize=9)
    axes[i].set_ylabel('Net SOC Difference', fontsize=9)
    
    # Rotate x-axis labels for readability
    axes[i].tick_params(axis='x', rotation=45)
    for label in axes[i].get_xticklabels():
      label.set_horizontalalignment('right')

    # Add reference line at zero
    axes[i].axhline(0, color='red', linestyle='--', linewidth=1)

  # Hide any unused trailing subplots in the grid
  for j in range(i + 1, len(axes)):
    axes[j].set_visible(False)

  plt.tight_layout()

  # 4. Save the entire multi-panel layout as a single image file
  output_filename = 'eda_outputs/all_categorical_soc_impacts.png'
  plt.savefig(output_filename, dpi=300, bbox_inches='tight')
  plt.close()

  print(f'Combined figure successfully saved as {output_filename}!')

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

# %% Generate Frequency Bar Charts for categorical treatment practices
# List of treatment columns to visualize
columns_to_plot = [
    'treatment_eu_tillage',
    'treatment_eu_cover_crops',
    'treatment_eu_crop_rot',
    'treatment_eu_crop_cat',
    'treatment_eu_residue',
    'treatment_eu_irrigation',
    'treatment_eu_nutr_type',
]

# Filter list to only include columns that actually exist in the dataframe
valid_cols = [col for col in columns_to_plot if col in df.columns]

if not valid_cols:
  print(
      'Error: None of the specified columns were found in ml_dataset3.csv. Check'
      ' your column names above.'
  )
else:
  # Set up a clean grid style
  sns.set_theme(style='whitegrid')

  # Dynamically size figure based on how many valid columns we have
  n_cols = 2
  n_rows = (len(valid_cols) + 1) // 2
  fig, axes = plt.subplots(nrows=n_rows, ncols=n_cols, figsize=(14, 4 * n_rows))
  
  # Handle case where axes might be a single object or 1D array
  if n_rows == 1 and n_cols == 1:
    axes = np.array([axes])
  axes = axes.flatten()

  for i, col in enumerate(valid_cols):
    # Calculate value counts
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, 'count']

    # Generate horizontal bar chart
    sns.barplot(
        data=counts,
        x='count',
        y=col,
        ax=axes[i],
        palette='crest',
        hue=col,
        legend=False,
    )

    # Clean up titles and labels
    clean_title = col.replace('treatment_', '').replace('_', ' ').title()
    axes[i].set_title(f'Distribution of {clean_title}', fontsize=12, fontweight='bold')
    axes[i].set_xlabel('Frequency (Count)', fontsize=10)
    axes[i].set_ylabel('')

  # Hide any unused subplots
  for j in range(i + 1, len(axes)):
    axes[j].set_visible(False)

  plt.tight_layout()

  # Save figure to disk (avoids VS Code rendering bugs)
  output_filename = 'eda_outputs/treatment_features_distribution.png'
  plt.savefig(output_filename, dpi=300, bbox_inches='tight')
  plt.close()  # Properly close the figure buffer

  print(f'Plot successfully saved as {output_filename} in the project folder!')

# %% Generate Frequency Bar Charts for numerical treatment practices
# Focus specifically on the three numerical count columns
count_columns = [
    'treatment_cash_crop_ct',
    'treatment_cover_crop_ct',
    'treatment_perennial_ct',
]

# Filter to only include columns that exist in the dataframe
valid_cols = [col for col in count_columns if col in df.columns]

if not valid_cols:
  print('Error: None of the specified count columns were found in ml_dataset2.csv.')
else:
  # Set up a clean grid style (1 row, 3 columns side-by-side)
  sns.set_theme(style='whitegrid')
  fig, axes = plt.subplots(nrows=1, ncols=3, figsize=(16, 5))
  
  # Ensure axes is iterable even if only 1 column is found
  if len(valid_cols) == 1:
    axes = [axes]

  for i, col in enumerate(valid_cols):
    # Calculate value counts and sort by index so numerical order (0, 1, 2...) is preserved
    counts = df[col].value_counts().sort_index().reset_index()
    counts.columns = [col, 'frequency']

    # Generate vertical bar chart for numerical counts
    sns.barplot(
        data=counts,
        x=col,
        y='frequency',
        ax=axes[i],
        palette='Blues_d',
        hue=col,
        legend=False,
    )

    # Clean up titles and labels
    clean_title = col.replace('treatment_', '').replace('_', ' ').title()
    axes[i].set_title(f'Distribution of {clean_title}', fontsize=12, fontweight='bold')
    axes[i].set_xlabel('Count Value', fontsize=10)
    axes[i].set_ylabel('Number of Sites/Treatments', fontsize=10)
    
    # Ensure integer ticks on x-axis for counts
    axes[i].xaxis.set_major_locator(plt.MaxNLocator(integer=True))

  plt.tight_layout()

  # Save figure directly to disk to bypass editor preview rendering glitches
  output_filename = 'eda_outputs/count_features_distribution.png'
  plt.savefig(output_filename, dpi=300, bbox_inches='tight')
  plt.close()

  print(f'Count distribution plot successfully saved as {output_filename}!')

# %% Find the mean of the target_b_soc_diff
target_mean = df["target_b_soc_diff"].mean()
print(target_mean)
print(df["target_b_soc_diff"].median())
# %%
