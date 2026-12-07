"""Step 7: combine all the rail layers into TWO layers (stations and lines).

Run from the project folder with:  uv run python scripts/1_data/07_combine_rail.py

Input : Data/clean/trirail_stations.gpkg, trirail_lines.gpkg
        Data/clean/miamidade_rail.gpkg   (layers "stations" and "lines": Metrorail, Metromover)
        Data/clean/metromover_lines.gpkg
        Data/clean/brightline_stations.gpkg, brightline_track.gpkg
        Data/clean/south_dade_transitway.gpkg   (layers "stations" and "line"; script 10)
Output: Data/clean/south_florida_rail.gpkg   (layers "stations" and "lines")

Every row ends up with the same columns, so QGIS can colour by SYSTEM:
  stations: NAME, SYSTEM, STATUS, geometry
  lines   : ROUTE, SYSTEM, STATUS, geometry
"""
import pandas as pd
import geopandas as gpd

C = "Data/clean/"

# ---- STATIONS -------------------------------------------------------------------------
# Tri-Rail: rename stop_name to NAME, drop the word "Station", keep NAME + geometry.
tri = gpd.read_file(C + "trirail_stations.gpkg")
tri = tri.rename(columns={"stop_name": "NAME"})[["NAME", "geometry"]]
tri["NAME"] = tri["NAME"].str.replace(" Station", "", regex=False)
tri["SYSTEM"] = "Tri-Rail"

# Metrorail + Metromover: already has NAME and SYSTEM from script 2.
md = gpd.read_file(C + "miamidade_rail.gpkg", layer="stations")[["NAME", "SYSTEM", "geometry"]]

# Brightline: rename "name" to NAME.
br = gpd.read_file(C + "brightline_stations.gpkg").rename(columns={"name": "NAME"})
br = br[["NAME", "SYSTEM", "geometry"]]

# MiamiCentral is a Brightline station too. Copy the Tri-Rail point and relabel it.
mc = tri[tri["NAME"] == "MiamiCentral"].copy()
mc["SYSTEM"] = "Brightline"

# South Dade TransitWay (bus rapid transit, route 601): made by script 10.
tw = gpd.read_file(C + "south_dade_transitway.gpkg", layer="stations")[["NAME", "SYSTEM", "STATUS", "geometry"]]

stations = pd.concat([tri, md, br, mc, tw], ignore_index=True)
stations["STATUS"] = stations["STATUS"].fillna("Open")       # everything except the TransitWay was blank
stations = gpd.GeoDataFrame(stations, geometry="geometry", crs=4326)
print(stations.groupby("SYSTEM").size())
print("stations:", len(stations))

# ---- LINES ----------------------------------------------------------------------------
tri_l = gpd.read_file(C + "trirail_lines.gpkg")[["ROUTE", "geometry"]]
tri_l["SYSTEM"] = "Tri-Rail"

md_l = gpd.read_file(C + "miamidade_rail.gpkg", layer="lines")[["geometry"]]
md_l["ROUTE"] = "Metrorail"
md_l["SYSTEM"] = "Metrorail"

mm_l = gpd.read_file(C + "metromover_lines.gpkg").rename(columns={"LOOP": "ROUTE"})[["ROUTE", "geometry"]]
mm_l["SYSTEM"] = "Metromover"

br_l = gpd.read_file(C + "brightline_track.gpkg").rename(columns={"SUBDIV": "ROUTE"})
br_l = br_l[["ROUTE", "SYSTEM", "geometry"]]

tw_l = gpd.read_file(C + "south_dade_transitway.gpkg", layer="line")[["ROUTE", "SYSTEM", "STATUS", "geometry"]]

lines = pd.concat([tri_l, md_l, mm_l, br_l, tw_l], ignore_index=True)
lines["STATUS"] = lines["STATUS"].fillna("Open")
lines = gpd.GeoDataFrame(lines, geometry="geometry", crs=4326)
print(lines.groupby("SYSTEM").size())
print("lines:", len(lines))

# ---- SAVE -----------------------------------------------------------------------------
out = C + "south_florida_rail.gpkg"
stations.to_file(out, layer="stations", driver="GPKG")
lines.to_file(out, layer="lines", driver="GPKG")
print("saved", out)
