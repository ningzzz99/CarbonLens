# 02_genai_for_partial_csv.py
import pandas as pd
import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# -------------------------
# Load API key from .env
# -------------------------
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("❌ OPENAI_API_KEY not found in .env file")

client = OpenAI(api_key=api_key)

# -------------------------
# Load CSV
# -------------------------
df = pd.read_csv("backend/data/buildings_data_cleaned.csv")

# -------------------------
# Fill missing values
# -------------------------
# Strings → "Unknown"
string_cols = df.select_dtypes(include="object").columns
df[string_cols] = df[string_cols].fillna("Unknown")

# Numeric → 0
numeric_cols = [
    "bldg_gfa", "bldg_cfa", "bldg_stories_above", "bldg_stories_below",
    "bldg_height", "bldg_wwr", "bldg_rval_walls", "bldg_rval_roofs",
    "bldg_occupants", "bldg_res_units", "gwp_a_to_c", "ec_per_occupant_a_to_c", "ec_per_res_unit_a_to_c"
]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# -------------------------
# Prepare output columns
# -------------------------
predicted_columns = [
    "pred_struct_type",
    "pred_roof_type",
    "pred_facade_material",
    "pred_glazing_ratio",
    "pred_floor_layout"
]
for col in predicted_columns:
    df[col] = ""

df['ec_summary'] = ""

# -------------------------
# GenAI loop
# -------------------------
for i, row in df.iterrows():
    prompt = f"""
You are a building design and sustainability expert.

1️⃣ Infer likely building design parameters.
2️⃣ Explain in 1-2 sentences why the embodied carbon (EC) for this building would be high, medium, or low.

Building info:
Primary use: {row['bldg_prim_use']}
Secondary use: {row['bldg_sec_use']}
Project type: {row['bldg_proj_type']}
Country: {row['site_country']}
Region: {row['site_region']}
State/Province: {row['site_state_province']}
Climate zone: {row['site_clim_zone']}
Wind speed: {row['str_wind_speed']}
Stories above/below: {row['bldg_stories_above']}/{row['bldg_stories_below']}
Height: {row['bldg_height']}
Gross floor area: {row['bldg_gfa']}
Window-to-wall ratio: {row['bldg_wwr']}
R-values walls/roof: {row['bldg_rval_walls']}/{row['bldg_rval_roofs']}
Primary horizontal/vertical system: {row['str_prim_horiz_sys']}/{row['str_prim_vert_sys']}
Lateral system: {row.get('str_lat_sys','Unknown')}
Foundation type: {row['str_fdn_type']}

Return ONLY in this JSON format:
{{
  "struct_type": "...",
  "roof_type": "...",
  "facade_material": "...",
  "glazing_ratio": ...,
  "floor_layout": "...",
  "ec_summary": "1-2 sentence explanation for EC"
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        content = response.choices[0].message.content.strip()

        # Safe parsing
        import json
        try:
            result = json.loads(content.replace("'", '"'))
            for col in predicted_columns:
                df.loc[i, col] = result.get(col, "Unknown")
            df.loc[i, 'ec_summary'] = result.get("ec_summary", "Explanation unavailable.")
        except Exception:
            print(f"⚠️ Could not parse JSON for row {i}: {content}")
            df.loc[i, predicted_columns] = ["Unknown"] * 5
            df.loc[i, 'ec_summary'] = "Explanation unavailable."

    except Exception as e:
        print(f"❌ Error on row {i}: {e}")
        df.loc[i, predicted_columns] = ["Unknown"] * 5
        df.loc[i, 'ec_summary'] = "Explanation unavailable."

    time.sleep(1)

# -------------------------
# Save output CSV
# -------------------------
df.to_csv("backend/data/buildings_with_genai.csv", index=False)
print("✅ GenAI enrichment complete → data/buildings_partial_with_genai.csv")
