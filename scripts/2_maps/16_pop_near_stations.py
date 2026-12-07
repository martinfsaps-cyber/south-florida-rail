"""Step 16: how many residents live within a half mile (and one mile) of a rail station?

Run from the project folder with:  uv run python scripts/2_maps/16_pop_near_stations.py
Input : Data/raw/census/blocks/*.shp (2020 Census blocks with POP20), Data/clean/south_florida_rail.gpkg (stations)
Output: Data/clean/pop_near_stations.csv
Method: a block counts as "near" if its centre point is within the distance of any station
(Brightline, Tri-Rail, Metrorail, Metromover). The TransitWay (bus) is left out.
"""
import glob
import geopandas as gpd, pandas as pd

blocks = pd.concat([gpd.read_file(f) for f in glob.glob("Data/raw/census/blocks/*.shp")])
blocks = gpd.GeoDataFrame(blocks, crs=4269).to_crs(26917)          # metres (UTM 17N)
# population per block from the Census 2020 PL 94-171 file (pipe-separated text)
PL = "Data/raw/census/pl/"
geo = pd.read_csv(PL + "flgeo2020.pl", sep="|", header=None, usecols=[2, 7, 8], names=["lev", "rec", "gid"],
                  dtype=str, encoding="latin-1")
geo = geo[geo["lev"] == "750"]; geo["GEOID20"] = geo["gid"].str[-15:]
pop = pd.read_csv(PL + "fl000012020.pl", sep="|", header=None, usecols=[4, 5], names=["rec", "POP20"],
                  dtype={"rec": str}, encoding="latin-1")
pop["POP20"] = pop["POP20"].astype(int)
blocks = blocks.merge(geo[["GEOID20", "rec"]], on="GEOID20").merge(pop, on="rec")
print("blocks:", len(blocks), "| population:", f"{blocks.POP20.sum():,}")
pts = blocks.copy(); pts["geometry"] = blocks.geometry.representative_point()
st = gpd.read_file("Data/clean/south_florida_rail.gpkg", layer="stations").to_crs(26917)
print("station systems:", st["SYSTEM"].value_counts().to_dict())
st = st[st["SYSTEM"] != "South Dade TransitWay"]
total = int(pts["POP20"].sum()); rows = []
for miles in (0.5, 1.0):
    zone = st.buffer(miles * 1609.34).union_all()
    near = int(pts[pts.within(zone)]["POP20"].sum())
    rows.append({"miles": miles, "near": near, "total": total, "share": round(near / total * 100, 1)})
    print(f"within {miles} mi: {near:,} of {total:,} = {near / total:.1%}")
pd.DataFrame(rows).to_csv("Data/clean/pop_near_stations.csv", index=False)

# -- part 2 (used by map 3): residents of Miami-Dade near the PROPOSED stations ------------------
# "newly reached" = within half a mile of a proposed station but NOT of any existing station
# (existing = Brightline, Tri-Rail, Metrorail, Metromover and the TransitWay bus line).
md = pts[pts["COUNTYFP20"] == "086"]
existing = gpd.read_file("Data/clean/south_florida_rail.gpkg", layer="stations").to_crs(26917)
prop = pd.concat([gpd.read_file(f"Data/clean/proposed_{k}.gpkg", layer="stations").to_crs(26917)
                  for k in ("ne_corridor", "east_west", "beach")])
half = 0.5 * 1609.34
z_old, z_new = existing.buffer(half).union_all(), prop.buffer(half).union_all()
old = int(md[md.within(z_old)]["POP20"].sum())
newly = int(md[md.within(z_new) & ~md.within(z_old)]["POP20"].sum())
both = int(md[md.within(z_new)]["POP20"].sum())
print(f"Miami-Dade pop {int(md.POP20.sum()):,} | near existing {old:,} | near proposed {both:,} | newly reached {newly:,}")
pd.DataFrame([{"md_total": int(md.POP20.sum()), "near_existing": old, "near_proposed": both, "newly_reached": newly}]).to_csv(
    "Data/clean/pop_near_proposed.csv", index=False)
