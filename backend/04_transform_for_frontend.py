import pandas as pd
import json
import ast

# -------------------------
# Load EC results
# -------------------------
df = pd.read_csv("backend/data/buildings_ec_results.csv")

# -------------------------
# CLEAN: remove unusable rows
# -------------------------

# Drop rows with missing or weak explanations
df = df[df["ec_summary"].notna()]
df = df[df["ec_summary"] != "Unknown"]
df = df[df["ec_summary"].str.len() > 30]

# Drop rows with invalid EC values
df = df[df["ec_mean"] > 0]
df = df[df["ec_std"] > 0]

print(f"✅ Remaining rows after cleaning: {len(df)}")

# -------------------------
# Parse dict-like columns safely
# -------------------------

def parse_dict(val):
    try:
        return ast.literal_eval(val)
    except:
        return {}

df["material_contrib"] = df["material_contrib"].apply(parse_dict)
df["sensitivity"] = df["sensitivity"].apply(parse_dict)

# -------------------------
# Transform to frontend format
# -------------------------

frontend_rows = []

for i, row in df.iterrows():
    building = {
        "id": str(row["bldg_id"]),
        "name": f"{row['bldg_prim_use']} Building {row['bldg_id']}",
        "type": row["bldg_prim_use"],
        "region": row["site_region"],
        "country": row["site_country"],
        "climateZone": row["site_clim_zone"],

        "ecMean": round(row["ec_mean"], 2),
        "ecStd": round(row["ec_std"], 2),
        "ecMin": round(row["ec_mean"] - 2 * row["ec_std"], 2),
        "ecMax": round(row["ec_mean"] + 2 * row["ec_std"], 2),

        "area": row["bldg_gfa"],
        "height": row["bldg_height"],
        "floors": row["bldg_stories_above"],

        "structureType": row["pred_struct_type"],
        "facadeMaterial": row["pred_facade_material"],
        "glazingRatio": row["pred_glazing_ratio"],

        "materials": row["material_contrib"],
        "sensitivity": row["sensitivity"],

        "ecSummary": row["ec_summary"]
    }

    frontend_rows.append(building)

# -------------------------
# Save outputs
# -------------------------


# CSV backup
pd.DataFrame(frontend_rows).to_csv(
    "backend/data/buildings_frontend_ready.csv",
    index=False
)

print("✅ Frontend-ready dataset saved:")
print(" → frontend/public/buildings.json")
print(" → data/buildings_frontend_ready.csv")
