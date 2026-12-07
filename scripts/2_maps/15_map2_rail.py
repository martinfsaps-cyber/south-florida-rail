"""Step 15: the finished existing-rail map for LinkedIn (4:5 portrait, 2160 x 2700 px).

Run from the project folder with:  uv run python scripts/2_maps/15_map2_rail.py

Input : Data/clean/south_florida_rail.gpkg (layers "lines" and "stations")
        Data/clean/county_base.gpkg, Data/raw/carto_key.txt
Output: exports/map2_rail_final.png

Same look as map 1 (script 14): CARTO tiles, lighter water, county lines, brand fonts.
Rail is drawn by system; no red/orange/yellow, so it can't be mistaken for traffic.
"""
import io, math, os, urllib.request
import numpy as np
import geopandas as gpd
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString
from shapely.ops import substring

W, H = 2160, 2700
Z = 10
WORLD = 512 * 2 ** Z
LON0, LAT0 = -80.62, 27.05
KEY = open("Data/raw/carto_key.txt").read().strip()

def px(lon, lat):
    x = (lon + 180) / 360 * WORLD
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * WORLD
    return x - X0, y - Y0
X0 = (LON0 + 180) / 360 * WORLD
Y0 = (1 - math.log(math.tan(math.radians(LAT0)) + 1 / math.cos(math.radians(LAT0))) / math.pi) / 2 * WORLD

# -- 1. basemap (same as map 1) ----------------------------------------------------------------
def tiles(style):
    img = Image.new("RGBA", (W, H))
    for tx in range(int(X0 // 512), int((X0 + W) // 512) + 1):
        for ty in range(int(Y0 // 512), int((Y0 + H) // 512) + 1):
            url = f"https://basemaps.cartocdn.com/rastertiles/{style}/{Z}/{tx}/{ty}@2x.png?key={KEY}"
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-project"})).read()
            img.paste(Image.open(io.BytesIO(data)).convert("RGBA"), (round(tx * 512 - X0), round(ty * 512 - Y0)))
    return img

base, labels = tiles("light_nolabels"), tiles("light_only_labels")
ocean = base.getpixel((round(px(-79.6, 26.5)[0]), round(px(-79.6, 26.5)[1])))
x1, y1 = px(-79.5, 25.95); x2, y2 = px(-79.0, 25.0)          # hide the Bahamas
ImageDraw.Draw(base).rectangle([x1, y1, x2, y2], fill=ocean)
ImageDraw.Draw(labels).rectangle([x1, y1, x2, y2], fill=(0, 0, 0, 0))
arr = np.array(base).astype(float)                           # lighter water
dist = np.abs(arr[..., :3] - np.array(ocean[:3], float)).max(axis=2)
wt = np.clip((10 - dist) / 10, 0, 1)[..., None]
arr[..., :3] = arr[..., :3] * (1 - wt) + np.array([234, 238, 241], float) * wt
img = Image.fromarray(arr.astype("uint8"), "RGBA")
d = ImageDraw.Draw(img, "RGBA")

def draw_lines(geom, fill, w, dash=None):
    for g in getattr(geom, "geoms", [geom]):
        if g.geom_type == "LineString":
            pts = [px(x, y) for x, y in g.coords]
            if dash:
                ls = LineString(pts); s = 0
                while s < ls.length:
                    seg = substring(ls, s, min(s + dash[0], ls.length))
                    d.line(list(seg.coords), fill=fill, width=w, joint="curve"); s += dash[0] + dash[1]
            else:
                d.line(pts, fill=fill, width=w, joint="curve")
        elif g.geom_type == "Polygon":
            for ring in [g.exterior, *g.interiors]:
                d.line([px(x, y) for x, y in ring.coords], fill=fill, width=w, joint="curve")
        elif hasattr(g, "geoms"):
            draw_lines(g, fill, w, dash)

counties = gpd.read_file("Data/clean/county_base.gpkg")
for geom in counties[counties["STUDY"] == "yes"].geometry:
    draw_lines(geom, (110, 118, 125, 170), 4)

# -- 2. rail: lines then stations --------------------------------------------------------------
STYLE = {   # system: (colour, line width, dashed?, station dot radius or None)
    "South Dade TransitWay": ("#5f6b76", 9, True, None),
    "Metromover": ("#b69bde", 8, False, 7),
    "Metrorail": ("#8250c4", 12, False, 10),
    "Tri-Rail": ("#0f9d8a", 12, False, 10),
    "Brightline": ("#1f3a8a", 12, False, 17),
}
lines = gpd.read_file("Data/clean/south_florida_rail.gpkg", layer="lines").to_crs(4326)
stations = gpd.read_file("Data/clean/south_florida_rail.gpkg", layer="stations").to_crs(4326)
for system, (col, w, dashed, _) in STYLE.items():
    for g in lines[lines["SYSTEM"] == system].geometry:
        draw_lines(g, col, w, dash=(30, 20) if dashed else None)
for system, (col, _, _, r) in STYLE.items():
    if not r:
        continue
    for g in stations[stations["SYSTEM"] == system].geometry:
        x, y = px(g.x, g.y)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255), outline=col, width=(6 if r >= 15 else 4))
n_bl = int((stations["SYSTEM"] == "Brightline").sum()); n_tr = int((stations["SYSTEM"] == "Tri-Rail").sum())
print("Brightline stations:", n_bl, "| Tri-Rail stations:", n_tr)

# -- 3. text (same brand as map 1) ---------------------------------------------------------------
def grotesk(size, weight=700):
    f = ImageFont.truetype("fonts/SpaceGrotesk.ttf", size); f.set_variation_by_axes([weight]); return f
def mono(size, weight=400):
    f = ImageFont.truetype("fonts/JetBrainsMono.ttf", size); f.set_variation_by_axes([weight]); return f
INK, SOFT, GREY = (38, 44, 50, 255), (84, 92, 100, 255), (110, 118, 125, 255)
LEFT = 1180
d.text((LEFT, 105), "[ 26.1° N, 80.2° W ]  SOUTH FLORIDA", font=mono(30), fill=GREY)
d.text((LEFT, 190), "Where South\nFlorida's rail\nruns today", font=grotesk(100), fill=INK, spacing=14)

# legend: descriptions only where a system needs explaining
ly = 1590
rows = [("Brightline", "Brightline", "Intercity rail, opened 2018"),
        ("Tri-Rail", "Tri-Rail", "Commuter rail (non-electrified)"),
        ("Metrorail", "Metrorail", None),
        ("Metromover", "Metromover", None),
        ("South Dade TransitWay", "TransitWay", "Bus rapid transit, opened 2025")]
total = sum(100 if r[2] else 66 for r in rows) + 66
d.rounded_rectangle([LEFT - 50, ly - 45, LEFT + 900, ly + 80 + total + 30], radius=28, fill=(250, 251, 251, 235))
d.text((LEFT, ly), "EXISTING SERVICE", font=mono(30, 600), fill=GREY)
y = ly + 80
for sysname, lab, desc in rows:
    col, w, dashed, _ = STYLE[sysname]
    cy = y + 22
    if dashed:
        for k in range(3):
            d.line([(LEFT + k * 40, cy), (LEFT + k * 40 + 26, cy)], fill=col, width=w)
    else:
        d.line([(LEFT, cy), (LEFT + 110, cy)], fill=col, width=w)
    d.text((LEFT + 150, y - 6), lab, font=mono(38, 600), fill=INK)
    if desc:
        d.text((LEFT + 150, y + 44), desc, font=mono(29), fill=SOFT)
    y += 100 if desc else 66
d.ellipse([LEFT + 40, y + 4, LEFT + 66, y + 30], fill=(255, 255, 255, 255), outline=INK, width=5)
d.text((LEFT + 150, y - 2), "station", font=mono(34), fill=INK)

# how big the region is: Homestead to Jupiter in a straight line
def miles(a, b):
    (lat1, lon1), (lat2, lon2) = a, b
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))
HOMESTEAD, JUPITER = (25.4687, -80.4776), (26.9342, -80.0942)
dist = round(miles(HOMESTEAD, JUPITER) / 5) * 5
print("Homestead to Jupiter, straight line:", round(miles(HOMESTEAD, JUPITER), 1), "miles")
hx, hy = px(HOMESTEAD[1], HOMESTEAD[0]); jx, jy = px(JUPITER[1], JUPITER[0])
LS = LineString([(hx, hy), (jx, jy)]); t = 0
while t < LS.length:                                   # thin dashed measuring line on the map
    seg = substring(LS, t, min(t + 22, LS.length)); d.line(list(seg.coords), fill=(38, 44, 50, 150), width=4); t += 40
for (xx, yy) in [(hx, hy), (jx, jy)]:
    d.ellipse([xx - 13, yy - 13, xx + 13, yy + 13], fill=(38, 44, 50, 255))
import csv
near = [r for r in csv.DictReader(open("Data/clean/pop_near_stations.csv")) if r["miles"] == "0.5"][0]
def stat(y, big, text, colour=INK):
    d.text((LEFT, y), big, font=grotesk(110), fill=colour)
    d.text((LEFT, y + 140), text, font=mono(36), fill=SOFT, spacing=10)
stat(640, f"~{round(float(near['share']))}%", "of residents in the three counties\nlive within half a mile of a station")
stat(950, "~37 mph", "Tri-Rail's average speed, end to\nend, on diesel locomotives", (15, 157, 138, 255))
stat(1260, f"~{dist} miles", "Homestead to Jupiter in a straight\nline. No train serves either end.")

def shift_label(box, dx, dy):                              # move one town label so it clears a marker
    crop = labels.crop(box)
    ImageDraw.Draw(labels).rectangle(box, fill=(0, 0, 0, 0))
    labels.alpha_composite(crop, dest=(box[0] + dx, box[1] + dy))
shift_label((725, 177, 812, 208), 50, 0)
shift_label((730, 512, 931, 588), 95, 0)
shift_label((687, 1112, 885, 1148), 106, 0)
shift_label((535, 1487, 865, 1538), 215, 0)
shift_label((572, 2056, 682, 2094), 30, 40)
# labels go back on TOP of the lines, so town names are never hidden (their white halo keeps them readable)
img = Image.alpha_composite(img, labels)
d = ImageDraw.Draw(img, "RGBA")

# county names
for name, lat in [("PALM BEACH\nCOUNTY", 26.78), ("BROWARD\nCOUNTY", 26.30), ("MIAMI-DADE\nCOUNTY", 25.62)]:
    x, y = px(-80.60, lat)
    d.text((x, y), name, font=mono(26), fill=GREY, spacing=6)

# sign-off and credits
d.text((LEFT, H - 450), "Martin Francisco Saps", font=grotesk(70), fill=(20, 24, 28, 255))
d.text((LEFT, H - 360), "urban researcher", font=mono(42, 600), fill=(48, 54, 60, 255))
d.line([(LEFT, H - 285), (LEFT + 120, H - 285)], fill=GREY, width=3)
d.text((LEFT, H - 250), "Data: Tri-Rail (SFRTA), Miami-Dade Transit,\nUS DOT rail network (Brightline), US Census 2020\nBasemap: © OpenStreetMap contributors, © CARTO",
       font=mono(25), fill=GREY, spacing=8)

os.makedirs("exports", exist_ok=True)
img.convert("RGB").save("exports/map2_rail_final.png")
print("saved exports/map2_rail_final.png", img.size)
