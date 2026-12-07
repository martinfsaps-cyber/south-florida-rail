"""Exercise 1: Tri-Rail stations as map points.

Run from the project folder with:  uv run python scripts/1_data/01_trirail_stations.py

Input : Data/raw/trirail_gtfs/stops.txt   (23 stops from Tri-Rail's public GTFS feed)
Output: Data/clean/trirail_stations.gpkg  (rail stations only, as points)

Source: South Florida Regional Transportation Authority (Tri-Rail), gtfs.tri-rail.com
"""
import pandas as pd
import geopandas as gpd

# TODO 1: load the stops table and print its shape and column names.
#   Hint: pd.read_csv("Data/raw/trirail_gtfs/stops.txt")
#   (The first column may print with a strange invisible character at the start of its
#    name. That is harmless; we don't use it.)

stops = pd.read_csv("Data/raw/trirail_gtfs/stops.txt")
print(stops.shape)
print(stops.columns.tolist())

# TODO 2: keep only the real rail stations.
#   The airport shuttle-bus stops are not train stations. Their names are:
#   "Terminal 1", "Terminal 2/3", "Terminal 4", "Tri-Rail FLL Airport Station"
#   Hint: AIRPORT_BUS = [...]    stops = stops[~stops["stop_name"].isin(AIRPORT_BUS)]
#   Print len(stops). You should get 19, the same as the Tri-Rail system map.

AIRPORT_BUS = ["Terminal 1", "Terminal 2/3", "Terminal 4", "Tri-Rail FLL Airport Station"]
stops = stops[~stops["stop_name"].isin(AIRPORT_BUS)]
print(len(stops))
stops = stops[["stop_name", "stop_lat", "stop_lon", "wheelchair_boarding"]]

# TODO 3: make it a GeoDataFrame (a table where each row has a location).
#   Hint: gpd.GeoDataFrame(stops,
#                          geometry=gpd.points_from_xy(stops["stop_lon"], stops["stop_lat"]),
#                          crs=4326)
#   Longitude comes FIRST (x), then latitude (y). Mixing them up puts points in the ocean.
#   Print stations.head() and stations.crs

stations = gpd.GeoDataFrame(
    stops,
    geometry=gpd.points_from_xy(stops["stop_lon"], stops["stop_lat"]),
    crs=4326,
)
print(stations.head())
print(stations.crs)

# TODO 4: save it.
#   Hint: stations.to_file("Data/clean/trirail_stations.gpkg", driver="GPKG")
#   Then open that file in QGIS (drag it in) and check the points follow the coast
#   from Mangonia Park down to MiamiCentral.
stations.to_file("Data/clean/trirail_stations.gpkg", driver="GPKG")
print("saved", len(stations), "stations")