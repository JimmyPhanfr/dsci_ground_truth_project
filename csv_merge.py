import numpy as np
import pandas as pd

# ==========================================
# STEP 1: LOAD AND FILTER THE CSV FILES
# ==========================================

rr_lookup = pd.read_csv('./data_sources/NAPESHM Datasets/CSV Files/rr_lookup.csv')[
    ['sitecode', 'comparisontype', 'treatmentid_control', 'treatmentid_treatment']
]

treatments = pd.read_csv('./data_sources/NAPESHM Datasets/CSV Files/treatments.csv')[[
    'treatmentid',
    'sitecode',
    'eu_tillage',
    'eu_cover_crops',
    'eu_crop_rot',
    'eu_crop_cat',
    'eu_residue',
    'eu_irrigation',
]]

sites = pd.read_csv('./data_sources/NAPESHM Datasets/CSV Files/sites.csv')[
    ['sitecode', 'site_precip', 'site_mean_temp', 'site_elevation']
]

# Filter to only the relevant columns for analysis (fixed missing commas)
soildata = pd.read_csv('./data_sources/NAPESHM Datasets/CSV Files/soildata.csv')[[
    'sitecode',
    'treatmentid',
    'b_soc',
    'a_stabi',
    'd_co2_c',
    'a_act_c',
    'b_wsa',
    'b_total_n',
    'b_sand',
    'b_silt',
    'b_clay',
    'b_texture_class',
    'bd_2mm',
]]


# ==========================================
# STEP 2: AGGREGATE REPLICATE PLOTS BY TREATMENT
# ==========================================

# NOTE: We only take the .mean() of NUMERICAL columns.
# Categorical columns like b_texture_class should be handled separately or dropped from numeric aggregation.
numerical_soil_cols = [
    'b_soc',
    'a_stabi',
    'd_co2_c',
    'a_act_c',
    'b_wsa',
    'b_total_n',
    'b_sand',
    'b_silt',
    'b_clay',
    'bd_2mm',
]

treatment_soil_summary = (
    soildata.groupby(['sitecode', 'treatmentid'])[numerical_soil_cols]
    .mean()
    .reset_index()
)

# To keep b_texture_class in final dataset, grab the first mode or value per treatment
texture_summary = (
    soildata.groupby(['sitecode', 'treatmentid'])['b_texture_class']
    .first()
    .reset_index()
)
treatment_soil_summary = treatment_soil_summary.merge(
    texture_summary, on=['sitecode', 'treatmentid']
)


# ==========================================
# STEP 3: MERGE DATASETS USING rr_lookup
# ==========================================

# Helper function to merge control or treatment metrics cleanly
def merge_treatment_side(
    base_df, summary_df, lookup_col, suffix, metrics
):
  temp_summary = summary_df.rename(
      columns={m: f'{suffix}_{m}' for m in metrics}
  )
  merged = base_df.merge(
      temp_summary,
      left_on=['sitecode', lookup_col],
      right_on=['sitecode', 'treatmentid'],
      how='inner',
  )
  return merged.drop(columns=['treatmentid'])


metrics_to_track = numerical_soil_cols + ['b_texture_class']

# Merge control metrics
ml_df = merge_treatment_side(
    rr_lookup,
    treatment_soil_summary,
    'treatmentid_control',
    'control',
    metrics_to_track,
)

# Merge treatment metrics
ml_df = merge_treatment_side(
    ml_df,
    treatment_soil_summary,
    'treatmentid_treatment',
    'treatment',
    metrics_to_track,
)

# Attach site climate/environmental features
ml_df = ml_df.merge(sites, on='sitecode', how='inner')

# Attach treatment management practices
ml_df = ml_df.merge(
    treatments,
    left_on=['sitecode', 'treatmentid_treatment'],
    right_on=['sitecode', 'treatmentid'],
    how='inner',
)

if 'sitecode_y' in ml_df.columns:
  ml_df.drop(columns=['sitecode_y'], inplace=True)
  ml_df.rename(columns={'sitecode_x': 'sitecode'}, inplace=True)
if 'treatmentid' in ml_df.columns:
  ml_df.drop(columns=['treatmentid'], inplace=True)


# ==========================================
# STEP 4: CREATE CSH AND TARGETS LATER
# ==========================================

# Example: Calculate net difference for each individual numerical metric
for m in numerical_soil_cols:
  ml_df[f'target_{m}_diff'] = ml_df[f'treatment_{m}'] - ml_df[f'control_{m}']

# Round all numerical columns to 3 decimal places
numerical_cols = ml_df.select_dtypes(include=[np.number]).columns
ml_df[numerical_cols] = ml_df[numerical_cols].round(3)

print(ml_df.head())
print(f'Total rows in ML dataset: {len(ml_df)}')

# Save the final merged dataset to CSV for further analysis
ml_df.to_csv('./ml_dataset.csv', index=False) 