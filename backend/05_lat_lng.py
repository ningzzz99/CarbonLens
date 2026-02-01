import pandas as pd
import random
import math

# Load your CSV
df = pd.read_csv("backend/data/buildings_frontend_ready.csv")

# Define centroid coordinates for each region-country
region_centroids = {
    ("Eastern", "United States"): (40.0, -75.0),
    ("Pacific Southwest", "United States"): (34.0, -118.0),
    ("South Central", "United States"): (32.5, -96.5),
    ("Pacific Northwest", "United States"): (45.5, -122.5),
    ("North Central", "United States"): (44.0, -93.0),
    ("Rocky Mountains", "United States"): (39.5, -105.5),
    ("Canada", "Canada"): (56.0, -106.0),
}

# Spread per region (in degrees)
region_spreads = {
    ("Eastern", "United States"): 1.5,
    ("Pacific Southwest", "United States"): 2.0,
    ("South Central", "United States"): 1.8,
    ("Pacific Northwest", "United States"): 1.5,
    ("North Central", "United States"): 1.2,
    ("Rocky Mountains", "United States"): 2.0,
    ("Canada", "Canada"): 3.0,
}

# Generate random lat/lng with Gaussian spread
def random_offset_gaussian(lat, lng, sigma=1.0):
    return lat + random.gauss(0, sigma), lng + random.gauss(0, sigma)

# Assign lat/lng to each building
def assign_random_latlng(row):
    centroid = region_centroids.get((row['region'], row['country']), (0, 0))
    sigma = region_spreads.get((row['region'], row['country']), 1.0)
    return random_offset_gaussian(*centroid, sigma=sigma)

# Apply to dataframe
df[['lat', 'lng']] = df.apply(lambda row: pd.Series(assign_random_latlng(row)), axis=1)

# Optional: slightly jitter overlapping points
def resolve_overlaps(df, min_distance=0.01):
    coords = []
    for idx, row in df.iterrows():
        lat, lng = row['lat'], row['lng']
        # Check distance to all previous points
        while any(math.hypot(lat - x, lng - y) < min_distance for x, y in coords):
            lat += random.uniform(-min_distance, min_distance)
            lng += random.uniform(-min_distance, min_distance)
        coords.append((lat, lng))
        df.at[idx, 'lat'] = lat
        df.at[idx, 'lng'] = lng
    return df

df = resolve_overlaps(df)

# Save updated CSV
df.to_csv("backend/data/buildings_with_latlng.csv", index=False)
print("✅ Lat/Lng added with realistic spread per region!")
