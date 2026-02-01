import pandas as pd

# Load the CSV
df = pd.read_csv("backend/data/buildings_with_latlng.csv")

# Keep only one row per (region, country) combination
df_cleaned = df.drop_duplicates(subset=['region', 'country'], keep='first')

# Save the cleaned CSV
df_cleaned.to_csv("backend/data/buildings_deduplicated.csv", index=False)

print("✅ Deduplicated CSV saved!")
