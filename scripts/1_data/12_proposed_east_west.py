"""Step 12: the proposed East-West Corridor (bus rapid transit along SR 836).

Run from the project folder with:  uv run python scripts/1_data/12_proposed_east_west.py

Input : Data/raw/proposed/east_west_stations.csv   (6 stops, west to east, checked by hand)
Output: Data/clean/proposed_east_west.gpkg         (layers "stations" and "line")

The county has no route data for this corridor, only a schematic map, so the line is
APPROXIMATE: straight segments joining the six stops in the order the county map shows.
Status: Miami-Dade picked bus rapid transit on dedicated lanes (2020); not funded.
Source: Miami-Dade Dept. of Transportation and Public Works, East-West Corridor map.
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

STATUS = "Proposed (BRT, not funded)"

# 1. Load the stops in order and make them points (longitude first).
st = pd.read_csv("Data/raw/proposed/east_west_stations.csv").sort_values("order")
stations = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st["lon"], st["lat"]), crs=4326)
print(stations[["order", "name"]])

# 2. Join the stops, in order, into one line.
line = gpd.GeoDataFrame(
    {"NAME": ["East-West Corridor"]},
    geometry=[LineString(list(zip(st["lon"], st["lat"])))],
    crs=4326,
)

# 3. Label, then report the length (in miles) as a sanity check.
for layer in (stations, line):
    layer["SYSTEM"] = "East-West Corridor"
    layer["STATUS"] = STATUS
print("approx length (miles):", round(line.to_crs(2236).length.iloc[0] / 5280, 1))

# 4. Save both layers in one file.
stations = stations.rename(columns={"name": "NAME"})[["NAME", "SYSTEM", "STATUS", "geometry"]]
out = "Data/clean/proposed_east_west.gpkg"
stations.to_file(out, layer="stations", driver="GPKG")
line.to_file(out, layer="line", driver="GPKG")
print("saved", out)
