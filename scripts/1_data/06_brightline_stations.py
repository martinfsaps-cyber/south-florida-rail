"""Exercise 6: Brightline stations as points, checked against the track.

Run from the project folder with:  uv run python scripts/1_data/06_brightline_stations.py

Input : Data/raw/brightline/stations.csv        (4 stations placed by hand)
        Data/clean/brightline_track.gpkg        (made by script 5)
Output: Data/clean/brightline_stations.gpkg

MiamiCentral is also a Brightline station, but it is already in the Tri-Rail file, so we
add it once when we combine everything later.

New idea here: measuring DISTANCE. Latitude/longitude are degrees, not distances, so we
first switch to a CRS measured in feet (EPSG:2236, Florida East). Then .distance() works.
"""
import pandas as pd
import geopandas as gpd

# TODO 1: make the points (longitude FIRST, then latitude).
st = pd.read_csv("Data/raw/brightline/stations.csv")
stations = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st["lon"], st["lat"]), crs=4326)
stations["SYSTEM"] = "Brightline"
print(stations[["name", "county"]])

# TODO 2: load the Brightline track made by script 5.
track = gpd.read_file("Data/clean/brightline_track.gpkg")
print(len(track))

# TODO 3: check each station is close to the track.
#   Latitude/longitude are degrees, so convert to feet (EPSG:2236, Florida East) first.
#   union_all() merges the track pieces into one shape so we can measure to the nearest piece.
#   A real station should be within about 2,500 ft. Much further means a typo.
s_ft = stations.to_crs(2236)
t_ft = track.to_crs(2236)
line = t_ft.geometry.union_all()
stations["FT_FROM_TRACK"] = s_ft.distance(line).round(0)
print(stations[["name", "FT_FROM_TRACK"]])

# TODO 4: save.
stations.to_file("Data/clean/brightline_stations.gpkg", driver="GPKG")
print("saved", len(stations), "stations")
