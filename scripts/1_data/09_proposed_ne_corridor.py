"""Step 9: the proposed Northeast Corridor commuter rail (MiamiCentral to Aventura).

Run from the project folder with:  uv run python scripts/1_data/09_proposed_ne_corridor.py

Input : Data/raw/proposed/ne_corridor_stations.csv   (5 new stations, placed by hand)
        Data/clean/brightline_track.gpkg             (the FEC track; made by script 5)
Output: Data/clean/proposed_ne_corridor.gpkg         (layers "stations" and "line")

What this is: commuter rail on the EXISTING FEC track, with five new stops between
MiamiCentral and Aventura. So the line is the Brightline track clipped to that stretch,
and the stations are snapped onto it.
Status (county DTPW fact sheet, Aug 2024 + later reporting): funded, in federal engineering,
2032 revenue-service target, operating agreement with Brightline not settled. NOT confirmed.
Source: Miami-Dade Dept. of Transportation and Public Works.
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import box
from shapely.ops import nearest_points

STATUS = "Proposed (2032 target, not confirmed)"

# 1. Load the five stations as points (longitude first), and the Brightline track.
st = pd.read_csv("Data/raw/proposed/ne_corridor_stations.csv")
stations = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st["lon"], st["lat"]), crs=4326)
track = gpd.read_file("Data/clean/brightline_track.gpkg")

# 2. Work in feet (EPSG:2236, Florida East) so distances mean something.
s_ft = stations.to_crs(2236)
t_ft = track.to_crs(2236)
line_all = t_ft.geometry.union_all()

# 3. How far was each hand-placed point from the track?  Then snap it onto the track.
s_ft["FT_OFF_TRACK"] = s_ft.distance(line_all).round(0)
s_ft["geometry"] = s_ft.geometry.apply(lambda p: nearest_points(p, line_all)[1])
print(s_ft[["name", "cross_street", "FT_OFF_TRACK"]])

# 4. The proposed line = the track between MiamiCentral and Aventura.
#    We clip to a box that covers that stretch (south end 25.78 N, north end 25.96 N).
clip_box = gpd.GeoSeries([box(-80.21, 25.78, -80.14, 25.96)], crs=4326).to_crs(2236).iloc[0]
line = t_ft.clip(clip_box)[["geometry"]].copy()
print("line pieces:", len(line))

# 5. Label, go back to latitude/longitude, and save.
stations = s_ft[["name", "cross_street", "geometry"]].rename(columns={"name": "NAME", "cross_street": "CROSS_STREET"})
stations["SYSTEM"] = "Northeast Corridor"
stations["STATUS"] = STATUS
stations = stations.to_crs(4326)

line["SYSTEM"] = "Northeast Corridor"
line["STATUS"] = STATUS
line = line.to_crs(4326)

out = "Data/clean/proposed_ne_corridor.gpkg"
stations.to_file(out, layer="stations", driver="GPKG")
line.to_file(out, layer="line", driver="GPKG")
print("saved", len(stations), "stations and", len(line), "line pieces to", out)
