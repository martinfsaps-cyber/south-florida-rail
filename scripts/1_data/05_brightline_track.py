"""Exercise 5: the Brightline track as a clean line layer.

Run from the project folder with:  uv run python scripts/1_data/05_brightline_track.py

Input : Data/raw/brightline/brightline_track.geojson   (43 track segments, 3 counties)
Output: Data/clean/brightline_track.gpkg

Source: US Bureau of Transportation Statistics / Federal Railroad Administration,
        North American Rail Network (a US government work, unrestricted public use).

Difference from scripts 3 and 4: this file ALREADY holds lines, so there are no points
to join up. We just read it, keep what we need, and tidy the names.
"""
import geopandas as gpd

# TODO 1: load the file and look at it.
#   Hint: track = gpd.read_file("Data/raw/brightline/brightline_track.geojson")
#   Print len(track), track.crs and track.columns.tolist().
#   Expect 43 rows and EPSG:4326. There are lots of columns; most are not needed.

track = gpd.read_file("Data/raw/brightline/brightline_track.geojson")
print(len(track), track.crs)
print(track.columns.tolist())

# TODO 2: keep only the useful columns.
#   Hint: track = track[["STCNTYFIPS", "SUBDIV", "TRACKS", "MILES", "geometry"]].copy()
#   STCNTYFIPS is the state+county code: 12011 Broward, 12086 Miami-Dade, 12099 Palm Beach.
#   Print track.head().

track = track[["STCNTYFIPS", "SUBDIV", "TRACKS", "MILES", "geometry"]].copy()
print(track.head())

# TODO 3: add a county NAME column and a SYSTEM column.
#   Hint: COUNTIES = {"12011": "Broward", "12086": "Miami-Dade", "12099": "Palm Beach"}
#         track["COUNTY"] = track["STCNTYFIPS"].map(COUNTIES)
#         track["SYSTEM"] = "Brightline"
#   Print track.groupby("COUNTY").size(). Expect Broward 17, Miami-Dade 7, Palm Beach 19.

COUNTIES = {"12011": "Broward", "12086": "Miami-Dade", "12099": "Palm Beach"}
track["COUNTY"] = track["STCNTYFIPS"].map(COUNTIES)
track["SYSTEM"] = "Brightline"
print(track.groupby("COUNTY").size())

# TODO 4: add up the length, then save.
#   Hint: print(track.groupby("COUNTY")["MILES"].sum().round(1))
#         track.to_file("Data/clean/brightline_track.gpkg", driver="GPKG")
#         print("saved", len(track), "segments")
#   Open it in QGIS with the Tri-Rail files. Brightline should run along the coast
#   from MiamiCentral northwards, a little east of the Tri-Rail line.

print(track.groupby("COUNTY")["MILES"].sum().round(1))
track.to_file("Data/clean/brightline_track.gpkg", driver="GPKG")
print("saved", len(track), "segments")