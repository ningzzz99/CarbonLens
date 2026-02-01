# 01_extract.py

import pandas as pd

# -------------------------
# Load raw dataset
# -------------------------
df = pd.read_csv("data/buildings_metadata.csv")

# -------------------------
# Select essential columns for archetype inference
# -------------------------
essential_cols = [
    # Building use / type
    "bldg_proj_type", "bldg_ibc_type", "bldg_prim_use", "bldg_sec_use",

    # Location / climate
    "site_country", "site_region", "site_state_province", "site_clim_zone",
    "str_wind_speed",

    # Geometry
    "bldg_gfa", "bldg_cfa", "bldg_stories_above", "bldg_stories_below", "bldg_height",
    "bldg_wwr", "bldg_rval_walls", "bldg_rval_roofs",

    # Structural systems
    "str_prim_horiz_sys", "str_prim_vert_sys", "str_lat_sys", "str_fdn_type",

    # Occupancy
    "bldg_occupants", "bldg_res_units",

    # LCA / EC metrics (optional, for validation)
    "gwp_a_to_c", "ec_per_occupant_a_to_c", "ec_per_res_unit_a_to_c"
]

df = df[essential_cols]

# -------------------------
# Convert numeric columns to floats
# -------------------------
numeric_cols = ["bldg_gfa", "bldg_cfa", "bldg_stories_above", "bldg_stories_below", "bldg_height",
                "bldg_wwr", "bldg_rval_walls", "bldg_rval_roofs",
                "bldg_occupants", "bldg_res_units",
                "gwp_a_to_c", "ec_per_occupant_a_to_c", "ec_per_res_unit_a_to_c"]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")  # invalid parsing → NaN

# -------------------------
# Bin continuous values (optional, can skip dedup)
# -------------------------
df["gfa_bin"] = pd.cut(df["bldg_gfa"].fillna(0), bins=[0, 1000, 5000, 20000, 100000])
df["height_bin"] = pd.cut(df["bldg_height"].fillna(0), bins=[0, 5, 15, 30, 100])

# -------------------------
# Reset index
# -------------------------
df = df.reset_index(drop=True)

# -------------------------
# Save cleaned CSV
# -------------------------
df.to_csv("data/buildings_data_cleaned.csv", index=False)
print(f"✅ Cleaned dataset saved → data/buildings_data_cleaned.csv")
print(f"Total rows: {len(df)}")
