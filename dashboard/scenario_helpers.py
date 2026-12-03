from model_adapter import _norm

PRACTICE_KEYS = [
    "tillage_intensity",
    "crop_rotation_length",
    "residue_management",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
    "fertilizer_type",
    "crop_rot_cat",
    "irrigation_type",
]

TOTAL_CROPS_KEYS = ["cash_crop_ct", "cover_crop_ct", "perennial_crop_ct"]
DIVERSITY_KEYS = [
    "crop_rotation_length",
    "crop_rot_cat",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
]
CROPPING_SYSTEM_KEYS = [
    "crop_rotation_length",
    "crop_rot_cat",
    "cover_crop_type",
    "cash_crop_ct",
    "cover_crop_ct",
    "perennial_crop_ct",
]


def _total_crops(d: dict) -> int:
  """Returns total crop count across cash, cover, and perennial crops."""
  return sum(int(d.get(k, 0)) for k in TOTAL_CROPS_KEYS)


def has_any_practice_change(base: dict, scen: dict) -> bool:
  """Returns True if at least one management practice differs from baseline."""
  return any(scen[k] != base[k] for k in PRACTICE_KEYS)


def validate_comparison_focus(
    base: dict, scen: dict, focus: str
) -> str | None:
  """Validates that the selected comparison focus matches at least one relevant
    change between the baseline field and candidate scenario.

    Returns an error message string if inconsistent, or None if valid.
    """
  if focus == "Tillage Disturbance":
    if scen["tillage_intensity"] == base["tillage_intensity"]:
      return (
          "Comparison Focus is **Tillage Disturbance**, but **Tillage"
          " Intensity** has not changed from your baseline."
      )

  elif focus == "Residue Removal":
    if scen["residue_management"] == base["residue_management"]:
      return (
          "Comparison Focus is **Residue Removal**, but **Residue"
          " Management** has not changed from your baseline."
      )

  elif focus == "Cover Cropping":
    cover_changed = (
        scen["cover_crop_type"] != base["cover_crop_type"]
        or int(scen["cover_crop_ct"]) != int(base["cover_crop_ct"])
    )
    if not cover_changed:
      return (
          "Comparison Focus is **Cover Cropping**, but neither **Cover Crop"
          " Type** nor **Cover Crop Count** changed from your baseline."
      )

  elif focus == "Crop Count":
    if _total_crops(scen) == _total_crops(base) and all(
        int(scen[k]) == int(base[k]) for k in TOTAL_CROPS_KEYS
    ):
      return (
          "Comparison Focus is **Crop Count**, but cash, cover, and perennial"
          " crop counts are all unchanged from your baseline."
      )

  elif focus == "Cropping Diversity":
    if not any(scen[k] != base[k] for k in DIVERSITY_KEYS):
      return (
          "Comparison Focus is **Cropping Diversity**, but rotation length,"
          " rotation category, cover crop type, and crop counts are all"
          " unchanged."
      )

  elif focus == "Cropping System":
    if not any(scen[k] != base[k] for k in CROPPING_SYSTEM_KEYS):
      return (
          "Comparison Focus is **Cropping System**, but no rotation, cover"
          " crop, or crop-count fields changed from your baseline."
      )

  elif focus == "Nutrient Type":
    if scen["fertilizer_type"] == base["fertilizer_type"]:
      return (
          "Comparison Focus is **Nutrient Type**, but **Fertilizer Type** has"
          " not changed from your baseline."
      )

  elif focus == "Fertilizer Check":
    base_has_fert = _norm(base.get("fertilizer_type")) != "none"
    scen_has_fert = _norm(scen.get("fertilizer_type")) != "none"
    if (
        scen["fertilizer_type"] == base["fertilizer_type"]
        and base_has_fert == scen_has_fert
    ):
      return (
          "Comparison Focus is **Fertilizer Check**, but **Fertilizer Type**"
          " has not changed from your baseline."
      )

  # "Nutrient Rate" and "Grazing" are not tracked directly in field_payload,
  # so allow them once any practice change is confirmed.
  return None


def build_scenario_name(
    custom_label: str, base: dict, scen: dict, lbl_fn
) -> str:
  """Uses a custom label if provided; otherwise summarizes changed fields."""
  if custom_label.strip():
    return custom_label.strip()

  # Track (field_key, suffix) pairs so auto-naming stays concise and DRY
  field_specs = [
      ("tillage_intensity", ""),
      ("cover_crop_type", ""),
      ("crop_rotation_length", " yr"),
      ("residue_management", ""),
      ("cash_crop_ct", ""),
      ("cover_crop_ct", ""),
      ("perennial_crop_ct", ""),
      ("fertilizer_type", ""),
      ("crop_rot_cat", ""),
      ("irrigation_type", ""),
  ]

  changes = []
  for key, suffix in field_specs:
    if scen[key] != base[key]:
      changes.append(f"{lbl_fn(key)}: {scen[key]}{suffix}")

  if scen.get("comparisontype") != base.get("comparisontype"):
    changes.append(f"{lbl_fn('comparisontype')}: {scen['comparisontype']}")

  return " + ".join(changes) if changes else "Baseline (Unchanged)"


def is_duplicate_scenario(scen: dict, queued_scenarios: list[dict]) -> bool:
  """Checks whether an identical scenario payload (ignoring name) is already queued."""
  return any(
      all(scen[k] == existing[k] for k in scen if k != "scenario_name")
      for existing in queued_scenarios
  )