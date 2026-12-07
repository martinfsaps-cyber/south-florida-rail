"""Step 8: FDOT traffic counts (AADT) for Miami-Dade, Broward and Palm Beach.

Run from the project folder with:  uv run python scripts/1_data/08_traffic.py

Input : Data/raw/fdot_aadt/aadt.shp   (all of Florida, 2025 counts, UTM zone 17N in metres)
Output: Data/clean/traffic_aadt.gpkg  (the three counties, in latitude/longitude)

AADT = Annual Average Daily Traffic: the average number of vehicles per day on a road
segment. It measures VOLUME (how busy), not delay (how slow).
Source: Florida Department of Transportation, Transportation Data and Analytics.
"""
import pandas as pd
import geopandas as gpd

COUNTIES = ["Miami-Dade", "Broward", "Palm Beach"]
MAJOR_MIN = 50_000   # vehicles per day; segments at or above this count as "major"

# 1. Load all of Florida and see what we have.
traffic = gpd.read_file("Data/raw/fdot_aadt/aadt.shp")
print("Florida segments:", len(traffic), "| CRS:", traffic.crs)

# 2. Keep our three counties.
traffic = traffic[traffic["COUNTY"].isin(COUNTIES)].copy()
print("three counties:", len(traffic))
print(traffic.groupby("COUNTY").size())

# 3. Keep only the useful columns, with clear names.
traffic = traffic[["COUNTY", "ROADWAY", "DESC_FRM", "DESC_TO", "AADT", "YEAR_", "geometry"]]
traffic = traffic.rename(columns={"YEAR_": "YEAR"})
traffic["AADT"] = pd.to_numeric(traffic["AADT"], errors="coerce")

# 4. Group the counts into bands, so QGIS can colour or thicken by band.
BANDS = [0, 25_000, 50_000, 100_000, 200_000, 1_000_000]
LABELS = ["under 25,000", "25,000-50,000", "50,000-100,000", "100,000-200,000", "over 200,000"]
traffic["BAND"] = pd.cut(traffic["AADT"], bins=BANDS, labels=LABELS)
traffic["BAND"] = traffic["BAND"].astype(str)
print(traffic.groupby("BAND").size())

# 5. Switch to latitude/longitude (EPSG:4326) so it matches the rail layers.
traffic = traffic.to_crs(4326)

# 6. Save two layers in one file: every segment, and only the heavy roads (MAJOR_MIN or more).
#    The FDOT file has no "road type" column, so the traffic count is our way to pick out
#    the highways and big arterials. Change MAJOR_MIN to 75_000 for an even cleaner map.
import os
out = "Data/clean/traffic_aadt.gpkg"
if os.path.exists(out):
    os.remove(out)          # start fresh so no old layer is left behind
major = traffic[traffic["AADT"] >= MAJOR_MIN]
traffic.to_file(out, layer="all", driver="GPKG")
major.to_file(out, layer="major", driver="GPKG")
print("saved", len(traffic), "segments in layer 'all' and", len(major), "in layer 'major'")
print("busiest segments:")
print(traffic.sort_values("AADT", ascending=False)[["COUNTY", "ROADWAY", "AADT"]].head(5))
