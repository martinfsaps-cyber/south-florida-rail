"""Step 13: the proposed Beach Corridor (Design District to Miami Beach).

Run from the project folder with:  uv run python scripts/1_data/13_proposed_beach.py

Input : Data/raw/proposed/beach_stations.csv   (11 stops, north to south to east)
Output: Data/clean/proposed_beach.gpkg              (layers "stations" and "line")

The county has no route data for this corridor, only a schematic map, so the line is
APPROXIMATE: straight segments joining the stops in the order the county map shows.
Seven of the 11 stops were placed by estimate (see the "confidence" column in the CSV).
Status: not funded (reported July 2026). Technology not stated on the county map.
Source: Miami-Dade Dept. of Transportation and Public Works, Beach Corridor map.
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

STATUS = "Proposed (not funded)"

# 1. Load the stops in order and make them points (longitude first).
st = pd.read_csv("Data/raw/proposed/beach_stations.csv").sort_values("order")
stations = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st["lon"], st["lat"]), crs=4326)
print(stations[["order", "name", "confidence"]])

# 2. Join the stops, in order, into one line.
line = gpd.GeoDataFrame(
    {"NAME": ["Beach Corridor"]},
    geometry=[LineString(list(zip(st["lon"], st["lat"])))],
    crs=4326,
)

# 3. Label, then report the length (in miles) as a sanity check.
for layer in (stations, line):
    layer["SYSTEM"] = "Beach Corridor"
    layer["STATUS"] = STATUS
print("approx length (miles):", round(line.to_crs(2236).length.iloc[0] / 5280, 1))

# 4. Save both layers in one file.
stations = stations.rename(columns={"name": "NAME"})[["NAME", "SYSTEM", "STATUS", "geometry"]]
out = "Data/clean/proposed_beach.gpkg"
stations.to_file(out, layer="stations", driver="GPKG")
line.to_file(out, layer="line", driver="GPKG")
print("saved", out)
