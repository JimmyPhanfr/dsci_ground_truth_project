import numpy as np
import pandas as pd

# THIS MERGE HAS B_SOC AS THE TARGET VARIABLE
# AND INCLUDES SIDE-BY-SIDE MANAGEMENT PRACTICES FOR BOTH CONTROL AND TREATMENT

# ==========================================
# STEP 1: LOAD AND FILTER THE CSV FILES
# ==========================================

rr_lookup = pd.read_csv(
    './data_sources/NAPESHM Datasets/CSV Files/rr_lookup.csv'
)[[
    'sitecode',
    'comparisontype',
    'treatmentid_control',
    'treatmentid_treatment',
]]

treatments = pd.read_csv(
    './data_sources/NAPESHM Datasets/CSV Files/treatments.csv'
)[[
    'treatmentid',
    'sitecode',
    'eu_tillage',
    'eu_cover_crops',
    'eu_crop_rot',
    'eu_crop_cat',
    'eu_residue',
    'eu_irrigation',
    'eu_nutr_type',
    'cash_crop_ct',
    'cover_crop_ct',
    'perennial_ct',
]]

sites = pd.read_csv('./data_sources/NAPESHM Datasets/CSV Files/sites.csv')[
    ['sitecode', 'site_precip', 'site_mean_temp', 'site_elevation']
]

# Filter to only the relevant soil columns for analysis
soildata = pd.read_csv(
    './data_sources/NAPESHM Datasets/CSV Files/soildata.csv'
)[[
    'sitecode',
    'treatmentid',
    'b_soc',
    'b_sand',
    'b_silt',
    'b_clay',
    'bd_2mm',
]]


# ==========================================
# STEP 2: AGGREGATE REPLICATE PLOTS BY TREATMENT
# ==========================================

numerical_soil_cols = ['b_soc', 'b_sand', 'b_silt', 'b_clay', 'bd_2mm']

treatment_soil_summary = (
    soildata.groupby(['sitecode', 'treatmentid'])[numerical_soil_cols]
    .mean()
    .reset_index()
)


# ==========================================
# STEP 3: MERGE DATASETS USING rr_lookup
# ==========================================

# Helper function to merge control or treatment soil metrics cleanly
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


metrics_to_track = numerical_soil_cols

# 1. Merge control soil metrics
ml_df = merge_treatment_side(
    rr_lookup,
    treatment_soil_summary,
    'treatmentid_control',
    'control',
    metrics_to_track,
)

# 2. Merge treatment soil metrics
ml_df = merge_treatment_side(
    ml_df,
    treatment_soil_summary,
    'treatmentid_treatment',
    'treatment',
    metrics_to_track,
)


# Helper function to merge management practices for either control or treatment side
management_cols = [
    'eu_tillage',
    'eu_cover_crops',
    'eu_crop_rot',
    'eu_crop_cat',
    'eu_residue',
    'eu_irrigation',
    'eu_nutr_type',
    'cash_crop_ct',
    'cover_crop_ct',
    'perennial_ct',
]


def merge_management_side(base_df, treatments_df, lookup_col, prefix):
  subset = treatments_df[
      ['sitecode', 'treatmentid'] + management_cols
  ].rename(columns={col: f'{prefix}_{col}' for col in management_cols})
  merged = base_df.merge(
      subset,
      left_on=['sitecode', lookup_col],
      right_on=['sitecode', 'treatmentid'],
      how='inner',
  )
  return merged.drop(columns=['treatmentid'])


# 3. Merge control management practices
ml_df = merge_management_side(
    ml_df, treatments, 'treatmentid_control', 'control'
)

# 4. Merge treatment management practices
ml_df = merge_management_side(
    ml_df, treatments, 'treatmentid_treatment', 'treatment'
)

# 5. Attach site climate/environmental features
ml_df = ml_df.merge(sites, on='sitecode', how='inner')

# Clean up any duplicate sitecode columns resulting from merges
if 'sitecode_y' in ml_df.columns:
  ml_df.drop(columns=['sitecode_y'], inplace=True)
  ml_df.rename(columns={'sitecode_x': 'sitecode'}, inplace=True)


# ==========================================
# STEP 4: TARGET CREATION & EXPORT
# ==========================================

# Calculate net difference for b_soc
ml_df['target_b_soc_diff'] = ml_df['treatment_b_soc'] - ml_df['control_b_soc']

# Round all numerical columns to 3 decimal places
numerical_cols = ml_df.select_dtypes(include=[np.number]).columns
ml_df[numerical_cols] = ml_df[numerical_cols].round(3)

# Save the final merged dataset to CSV
ml_df.to_csv('./ml_dataset3.csv', index=False)
print(f'Successfully created ml_dataset3.csv with {len(ml_df)} rows!')