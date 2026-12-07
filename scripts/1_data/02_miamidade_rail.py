"""Exercise 2: Metrorail and Metromover (Miami-Dade Transit) as map layers.

Run from the project folder with:  uv run python scripts/1_data/02_miamidade_rail.py

Input : Data/raw/miamidade_transit/metrorail_stations.geojson
        Data/raw/miamidade_transit/metromover_stations.geojson
        Data/raw/miamidade_transit/metrorail_line.geojson
Output: Data/clean/miamidade_rail.gpkg  (two layers: "stations" and "lines")

Source: Miami-Dade Transit, Geographic Information System (GIS).
"""
import pandas as pd
import geopandas as gpd

# TODO 1: load the three files and print how many rows each has.
#   Hint: gpd.read_file("Data/raw/miamidade_transit/metrorail_stations.geojson")
#   Call them rail_st, mover_st and rail_line.
#   Expect 23, 21 and 1 rows. Print rail_st.crs too (it should say EPSG:4326).

rail_st = gpd.read_file("Data/raw/miamidade_transit/metrorail_stations.geojson")
mover_st = gpd.read_file("Data/raw/miamidade_transit/metromover_stations.geojson")
rail_line = gpd.read_file("Data/raw/miamidade_transit/metrorail_line.geojson")
print(len(rail_st), len(mover_st), len(rail_line))
print(rail_st.crs)
print(rail_st.columns.tolist())
print(mover_st.columns.tolist())
print(rail_line.columns.tolist())

# TODO 2: keep only the columns we need, and say which system each station belongs to.
#   Hint: rail_st = rail_st[["NAME", "geometry"]].copy()
#         rail_st["SYSTEM"] = "Metrorail"
#   Do the same for mover_st, with "Metromover".
#   (Keeping "geometry" is essential. Without it the table has no locations.)

rail_st = rail_st[["NAME", "geometry"]].copy()
rail_st["SYSTEM"] = "Metrorail"
mover_st = mover_st[["NAME", "geometry"]].copy()
mover_st["SYSTEM"] = "Metromover"

# TODO 3: put both station tables into one, and tidy the names.
#   Hint: stations = pd.concat([rail_st, mover_st], ignore_index=True)
#         stations["NAME"] = stations["NAME"].str.title()
#   .str.title() turns "DADELAND SOUTH" into "Dadeland South".
#   Print stations.groupby("SYSTEM").size().
#   Notice the station called "Tri-Rail": that is the Metrorail Transfer stop.
#   We will deal with it when we combine this with the Tri-Rail file.

stations = pd.concat([rail_st, mover_st], ignore_index=True)
stations["NAME"] = stations["NAME"].str.title()
print(stations.groupby("SYSTEM").size())

# TODO 4: tidy the line layer, then save both layers into one GeoPackage.
#   Hint: rail_line = rail_line[["ROUTE", "geometry"]].copy()
#         rail_line["SYSTEM"] = "Metrorail"
#         stations.to_file("Data/clean/miamidade_rail.gpkg", layer="stations", driver="GPKG")
#         rail_line.to_file("Data/clean/miamidade_rail.gpkg", layer="lines", driver="GPKG")
#   One GeoPackage file can hold several layers. In QGIS you will be asked which to add.
rail_line = rail_line[["ROUTE", "geometry"]].copy()
rail_line["SYSTEM"] = "Metrorail"
stations.to_file("Data/clean/miamidade_rail.gpkg", layer="stations", driver="GPKG")
rail_line.to_file("Data/clean/miamidade_rail.gpkg", layer="lines", driver="GPKG")
print("saved")