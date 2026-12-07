"""Step 10: the South Dade TransitWay bus rapid transit, from the county feed.

Run from the project folder with:  uv run python scripts/1_data/10_south_dade_transitway.py

Route 601 Metro Express is the bus rapid transit service on the dedicated South Dade road,
Dadeland South to SW 344 St (Florida City). The local bus on the same road (602) is left out.
Input : Data/raw/miamidade_gtfs/  trips.txt, shapes.txt, stop_times.txt, stops.txt
Output: Data/clean/south_dade_transitway.gpkg   (layers "stations" and "line")

Status: OPEN. Metro Express started October 2025.
Source: Miami-Dade Transit GTFS feed, miamidade.gov/transit

The chain: route -> its trips -> the shape each trip follows -> the points that make the line
                              -> the stops each trip calls at -> the station points
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

G = "Data/raw/miamidade_gtfs/"
ROUTES = {31451: "601"}                                    # route_id in routes.txt -> bus number
# (602 Transitway Local, route_id 31452, is left out: it is a local bus, not the BRT service.)
SERVICE = {"601": "Metro Express"}
STATUS = "Open (bus rapid transit, since Oct 2025)"

# 1. The trips on these two routes, and which route each one belongs to.
trips = pd.read_csv(G + "trips.txt", usecols=["route_id", "trip_id", "shape_id"])
trips = trips[trips["route_id"].isin(ROUTES)].copy()
trips["ROUTE"] = trips["route_id"].map(ROUTES)
shape_route = trips.drop_duplicates("shape_id").set_index("shape_id")["ROUTE"]
print("trips:", len(trips), "| shapes:", list(shape_route.index))

# 2. The points of those shapes, in order, joined into lines.
shapes = pd.read_csv(G + "shapes.txt")
shapes = shapes[shapes["shape_id"].isin(shape_route.index)]
shapes = shapes.sort_values(["shape_id", "shape_pt_sequence"])
rows = []
for shape_id, g in shapes.groupby("shape_id"):
    points = list(zip(g["shape_pt_lon"], g["shape_pt_lat"]))      # longitude first
    rows.append({"shape_id": shape_id, "ROUTE": shape_route[shape_id], "geometry": LineString(points)})
line = gpd.GeoDataFrame(rows, crs=4326)
line["SERVICE"] = line["ROUTE"].map(SERVICE)
line["SYSTEM"] = "South Dade TransitWay"
line["STATUS"] = STATUS
print(line.groupby("ROUTE").size())

# 3. The stops those trips call at, and which route(s) call at each one.
#    (stop_times.txt is big, so read only the columns we need.)
stop_times = pd.read_csv(G + "stop_times.txt", usecols=["trip_id", "stop_id"])
stop_times = stop_times.merge(trips[["trip_id", "ROUTE"]], on="trip_id")      # keeps only our trips
routes_at_stop = stop_times.groupby("stop_id")["ROUTE"].agg(lambda s: ", ".join(sorted(set(s))))

stops = pd.read_csv(G + "stops.txt")
stops = stops[stops["stop_id"].isin(routes_at_stop.index)].copy()
stations = gpd.GeoDataFrame(
    {"NAME": stops["stop_name"].str.title().values,
     "ROUTES": stops["stop_id"].map(routes_at_stop).values},
    geometry=gpd.points_from_xy(stops["stop_lon"], stops["stop_lat"]),
    crs=4326,
)
stations["SYSTEM"] = "South Dade TransitWay"
stations["STATUS"] = STATUS
print("stations:", len(stations))
print(stations.groupby("ROUTES").size())

# 4. Save both layers in one file.
out = "Data/clean/south_dade_transitway.gpkg"
stations.to_file(out, layer="stations", driver="GPKG")
line.to_file(out, layer="line", driver="GPKG")
print("saved", out)
