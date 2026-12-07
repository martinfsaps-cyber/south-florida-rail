"""Step 11: a quiet county base for the map (Miami-Dade, Broward, Palm Beach + neighbours).

Run from the project folder with:  uv run python scripts/1_data/11_county_base.py

Input : Data/raw/counties/cb_2023_us_county_500k.shp   (US Census county outlines, 2023)
Output: Data/clean/county_base.gpkg   (layer "counties": the three counties + their neighbours)

The three study counties are flagged (STUDY = "yes") so QGIS can show them slightly
stronger than the neighbours. The neighbouring Florida counties give context.
Source: US Census Bureau, cartographic boundary files.
"""
import geopandas as gpd

# County codes: state 12 = Florida. Study counties: Miami-Dade 086, Broward 011, Palm Beach 099.
STUDY = {"086": "Miami-Dade", "011": "Broward", "099": "Palm Beach"}
# Neighbours for context: Monroe (Keys), Collier, Hendry, Glades, Okeechobee, Martin.
NEIGHBOURS = {"087": "Monroe", "021": "Collier", "051": "Hendry", "043": "Glades",
              "093": "Okeechobee", "085": "Martin"}

# 1. Load all US counties and keep the Florida ones we want.
us = gpd.read_file("Data/raw/counties/cb_2023_us_county_500k.shp")
print("US counties:", len(us), "| CRS:", us.crs)
fl = us[(us["STATEFP"] == "12") & (us["COUNTYFP"].isin(list(STUDY) + list(NEIGHBOURS)))].copy()
print("kept:", sorted(fl["NAME"]))

# 2. Mark the three study counties.
fl["STUDY"] = fl["COUNTYFP"].apply(lambda c: "yes" if c in STUDY else "no")
fl["NAME"] = fl["NAME"] + " County"          # "Miami-Dade" -> "Miami-Dade County"
fl = fl[["NAME", "COUNTYFP", "STUDY", "geometry"]]

# 3. Latitude/longitude, like the other layers, then save.
fl = fl.to_crs(4326)
fl.to_file("Data/clean/county_base.gpkg", layer="counties", driver="GPKG")
print("saved", len(fl), "counties")
