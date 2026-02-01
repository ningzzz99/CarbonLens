import pandas as pd
import numpy as np

# -------------------------
# Load dataset with GenAI output
# -------------------------
df = pd.read_csv("backend/data/buildings_with_genai.csv")

# -------------------------
# Probabilistic EC model
# -------------------------
def estimate_ec(row, n_samples=1000):
    gfa = row.get("bldg_gfa", 1000)
    if gfa == 0:
        gfa = 1000

    struct = str(row.get("pred_struct_type", "concrete_frame")).lower()
    facade = str(row.get("pred_facade_material", "curtain_wall")).lower()

    material_factors = {
        "steel": np.random.normal(35, 5, n_samples),
        "concrete": np.random.normal(45, 6, n_samples),
        "wood": np.random.normal(15, 3, n_samples),
        "timber": np.random.normal(12, 2, n_samples),
        "curtain": np.random.normal(10, 2, n_samples),
        "metal": np.random.normal(12, 2, n_samples),
        "glass": np.random.normal(14, 3, n_samples),
    }

    def pick_factor(label):
        for key in material_factors:
            if key in label:
                return material_factors[key]
        return np.random.normal(30, 5, n_samples)

    struct_factor = pick_factor(struct)
    facade_factor = pick_factor(facade)

    ec_samples = gfa * (0.7 * struct_factor + 0.3 * facade_factor)
    return ec_samples


# -------------------------
# Run EC simulation
# -------------------------
results = []

for i, row in df.iterrows():
    samples = estimate_ec(row)

    ec_mean = np.mean(samples)
    ec_std = np.std(samples)
    ec_min = np.percentile(samples, 2.5)
    ec_max = np.percentile(samples, 97.5)

    results.append({
        "bldg_id": i,
        "ec_mean": ec_mean,
        "ec_std": ec_std,
        "ec_min": ec_min,
        "ec_max": ec_max
    })

ec_df = pd.DataFrame(results)
df = df.merge(ec_df, left_index=True, right_on="bldg_id")

# -------------------------
# Material contribution (frontend compatible)
# -------------------------
def material_breakdown(row):
    struct = str(row.get("pred_struct_type", "")).lower()
    facade = str(row.get("pred_facade_material", "")).lower()

    materials = {
        "concrete": 0,
        "steel": 0,
        "glass": 0,
        "finishes": 0,
        "insulation": 0,
    }

    if "concrete" in struct:
        materials["concrete"] += 50
    elif "steel" in struct:
        materials["steel"] += 50
    elif "wood" in struct or "timber" in struct:
        materials["finishes"] += 40

    if "glass" in facade or "curtain" in facade:
        materials["glass"] += 30
    elif "metal" in facade:
        materials["steel"] += 20
    elif "wood" in facade:
        materials["finishes"] += 20

    remaining = 100 - sum(materials.values())
    materials["insulation"] = max(remaining, 0)

    return materials

df["material_contrib"] = df.apply(material_breakdown, axis=1)

# -------------------------
# Sensitivity (placeholder but structured)
# -------------------------
def sensitivity_scores(row):
    return {
        "height": 0.4,
        "gfa": 0.4,
        "glazing_ratio": 0.2
    }

df["sensitivity"] = df.apply(sensitivity_scores, axis=1)

# -------------------------
# Save
# -------------------------
df.to_csv("backend/data/buildings_ec_results.csv", index=False)

print("✅ EC model complete")
print(df[["bldg_id", "ec_mean", "ec_min", "ec_max"]].head())
