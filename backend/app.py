from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from typing import List

# -----------------------------
# Initialize FastAPI
# -----------------------------
app = FastAPI(
    title="CarbonLens API",
    description="Backend API for Real Estate Embodied Carbon app",
    version="1.0"
)

# -----------------------------
# Enable CORS (for React frontend)
# -----------------------------
origins = [
    "http://localhost:5173",  # Vite dev server
    "http://localhost:3000",  # CRA dev server
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Load cleaned dataset
# -----------------------------
try:
    df = pd.read_csv("data/buildings_data_cleaned.csv")
except FileNotFoundError:
    raise RuntimeError("Cleaned dataset not found. Run 01_extract.py first.")

# -----------------------------
# API Endpoints
# -----------------------------

@app.get("/")
def root():
    return {"message": "CarbonLens FastAPI backend is running."}

@app.get("/api/buildings")
def get_buildings(limit: int = 100):
    """Return a list of buildings (optionally limit rows for testing)."""
    data = df.head(limit).to_dict(orient="records")
    return data

@app.get("/api/building/{index}")
def get_building(index: int):
    """Return details for a specific building by row index."""
    if index < 0 or index >= len(df):
        raise HTTPException(status_code=404, detail="Building not found")
    return df.iloc[index].to_dict()

@app.get("/api/buildings/ec_distribution")
def get_ec_distribution(indices: List[int] = None):
    """
    Return Embodied Carbon distribution for selected buildings.
    If no indices provided, return for all.
    """
    if indices is None:
        data = df[["bldg_prim_use", "gwp_a_to_c", "ec_per_occupant_a_to_c", "ec_per_res_unit_a_to_c"]]
    else:
        data = df.iloc[indices][["bldg_prim_use", "gwp_a_to_c", "ec_per_occupant_a_to_c", "ec_per_res_unit_a_to_c"]]
    return data.to_dict(orient="records")

@app.get("/api/buildings/materials")
def get_material_breakdown(index: int):
    """Return a material contribution breakdown for a building."""
    # Placeholder: update with actual material columns
    material_cols = ["pred_struct_type", "pred_roof_type", "pred_facade_material"]
    if index < 0 or index >= len(df):
        raise HTTPException(status_code=404, detail="Building not found")
    return df.iloc[index][material_cols].to_dict()
