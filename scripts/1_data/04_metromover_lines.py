"""Exercise 4: the Metromover track as lines, from Miami-Dade Transit's GTFS shapes.

Run from the project folder with:  uv run python scripts/1_data/04_metromover_lines.py

Input : Data/raw/miamidade_gtfs/shapes.txt   (shapes for the WHOLE county, buses included)
Output: Data/clean/metromover_lines.gpkg     (one line per Metromover shape)

Source: Miami-Dade Transit GTFS feed, miamidade.gov/transit

This is script 3 again with one new step: the file holds thousands of bus shapes, so we
first pick out the six Metromover shapes by their shape_id.
  Inner Loop:           123750, 123751
  Omni/Brickell Loop:   123745, 123746, 123747, 123748
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

# The six Metromover shapes and the loop each belongs to.
LOOPS = {
    123750: "Inner Loop", 123751: "Inner Loop",
    123745: "Omni/Brickell Loop", 123746: "Omni/Brickell Loop",
    123747: "Omni/Brickell Loop", 123748: "Omni/Brickell Loop",
}

# TODO 1: load shapes.txt and print how big it is.
#   Hint: pd.read_csv("Data/raw/miamidade_gtfs/shapes.txt")
#   Print shapes.shape and shapes["shape_id"].nunique().
#   Lots of rows: this file covers every bus route in the county.

shapes = pd.read_csv("Data/raw/miamidade_gtfs/shapes.txt")
print(shapes.shape)
print(shapes["shape_id"].nunique())

# TODO 2: keep only the six Metromover shapes, and put their points in order.
#   Hint: shapes = shapes[shapes["shape_id"].isin(LOOPS.keys())]
#         shapes = shapes.sort_values(["shape_id", "shape_pt_sequence"])
#   Print shapes.groupby("shape_id").size(). Expect 56, 53, 78, 147, 139, 95 points
#   (shown in shape_id order: 123745, 123746, 123747, 123748, 123750, 123751 =
#    78, 147, 139, 95, 56, 53).

shapes = shapes[shapes["shape_id"].isin(LOOPS.keys())]
shapes = shapes.sort_values(["shape_id", "shape_pt_sequence"])
print(shapes.groupby("shape_id").size())

# TODO 3: turn each group of points into one line. Same as script 3.
#   Hint: rows = []
#         for shape_id, g in shapes.groupby("shape_id"):
#             points = list(zip(g["shape_pt_lon"], g["shape_pt_lat"]))
#             rows.append({"shape_id": shape_id, "geometry": LineString(points)})
#         lines = gpd.GeoDataFrame(rows, crs=4326)
#   Print len(lines). You should get 6.
rows = []
for shape_id, g in shapes.groupby("shape_id"):
    points = list(zip(g["shape_pt_lon"], g["shape_pt_lat"]))
    rows.append({"shape_id": shape_id, "geometry": LineString(points)})
lines = gpd.GeoDataFrame(rows, crs=4326)
print(len(lines))

# TODO 4: label each line with its loop, then save.
#   Hint: lines["LOOP"] = lines["shape_id"].map(LOOPS)
#         lines.to_file("Data/clean/metromover_lines.gpkg", driver="GPKG")
#         print("saved", len(lines), "lines")
#   Open it in QGIS with miamidade_rail.gpkg. The loops should run through the
#   Metromover stations, the cluster that had no lines before.
lines["LOOP"] = lines["shape_id"].map(LOOPS)
lines.to_file("Data/clean/metromover_lines.gpkg", driver="GPKG")
print("saved", len(lines), "lines")