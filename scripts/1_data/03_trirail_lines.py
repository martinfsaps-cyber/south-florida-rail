"""Exercise 3: the Tri-Rail track as lines, built from the GTFS "shapes" table.

Run from the project folder with:  uv run python scripts/1_data/03_trirail_lines.py

Input : Data/raw/trirail_gtfs/shapes.txt   (about 1,700 points, grouped by shape_id)
Output: Data/clean/trirail_lines.gpkg      (one line per shape)

Source: South Florida Regional Transportation Authority (Tri-Rail), gtfs.tri-rail.com

How the table works: each row is ONE point on the track. shape_id says which line the
point belongs to, and shape_pt_sequence says the order of the points along that line.
Shapes 1, 2, 5, 6 are the Mainline, 3 and 4 are the Downtown Miami Link, and 7 is the
airport shuttle BUS, which we leave out.
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

# TODO 1: load shapes.txt, print its shape and the first few rows.
#   Hint: pd.read_csv("Data/raw/trirail_gtfs/shapes.txt")
#   Then count the points in each line:  print(shapes.groupby("shape_id").size())
#   You should see shape_ids 1 to 7.

shapes = pd.read_csv("Data/raw/trirail_gtfs/shapes.txt")
print(shapes.head())
print(shapes.groupby("shape_id").size())


# TODO 2: drop shape 7 (the bus) and put the points in order.
#   Hint: shapes = shapes[shapes["shape_id"] != 7]
#         shapes = shapes.sort_values(["shape_id", "shape_pt_sequence"])
#   A line is only right if its points are joined in order, so the sorting matters.

shapes = shapes[shapes["shape_id"] != 7]
shapes = shapes.sort_values(["shape_id", "shape_pt_sequence"])

# TODO 3: turn each group of points into ONE line.
#   Hint: rows = []
#         for shape_id, g in shapes.groupby("shape_id"):
#             points = list(zip(g["shape_pt_lon"], g["shape_pt_lat"]))
#             rows.append({"shape_id": shape_id, "geometry": LineString(points)})
#   zip pairs each longitude with its latitude. Longitude goes FIRST (x, then y).
#   Then:  lines = gpd.GeoDataFrame(rows, crs=4326)
#   Print len(lines). You should get 6.

rows = []
for shape_id, g in shapes.groupby("shape_id"):
    points = list(zip(g["shape_pt_lon"], g["shape_pt_lat"]))
    rows.append({"shape_id": shape_id, "geometry": LineString(points)})
lines = gpd.GeoDataFrame(rows, crs=4326)
print(len(lines))

# TODO 4: label each line with its route, then save.
#   Hint: ROUTES = {1: "Mainline", 2: "Mainline", 5: "Mainline", 6: "Mainline",
#                   3: "Downtown Miami Link", 4: "Downtown Miami Link"}
#         lines["ROUTE"] = lines["shape_id"].map(ROUTES)
#         lines.to_file("Data/clean/trirail_lines.gpkg", driver="GPKG")
#   Open it in QGIS next to trirail_stations.gpkg. The line should run through the stations.

ROUTES = {1: "Mainline", 2: "Mainline", 5: "Mainline", 6: "Mainline",
          3: "Downtown Miami Link", 4: "Downtown Miami Link"}
lines["ROUTE"] = lines["shape_id"].map(ROUTES)
lines.to_file("Data/clean/trirail_lines.gpkg", driver="GPKG")
print("saved", len(lines), "lines")