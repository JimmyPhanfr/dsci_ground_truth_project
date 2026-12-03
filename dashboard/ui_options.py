# #################################################################
# This file contains the options for the selectboxes used in the field input page and the scenario selection page. 
# These options are stored in a separate file to avoid circular imports between app.py and ui.options.py.
# #################################################################
TILLAGE_OPTIONS = ["None", "Minimum", "Moderate", "Intense"]
ROTATION_LEN_OPTIONS = ["Perennial or None", "1", "2", "3", "+4"]
RESIDUE_OPTIONS = ["None", "Partial Removal", "Full Removal"]
COVER_OPTIONS = ["None", "Legume", "Grasses", "Mixed/Other"]
FERTILIZER_OPTIONS = ["None", "Organic", "Synthetic", "Both (Mixed)"]
CROP_ROT_CAT_OPTIONS = ["Row Crop", "Perennial", "Woody Perennial", "Integrated Row Crop and Perennial"]
IRRIGATION_OPTIONS = ["None", "Surface", "Sprinkler", "Drip"]
COMPARISON_TYPE_OPTIONS = [
    "None",
    "Cropping System",
    "Crop Count",
    "Tillage Disturbance",
    "Residue Removal",
    "Cropping Diversity",
    "Fertilizer Check",
    "Nutrient Rate",
    "Cover Cropping",
    "Nutrient Type",
]