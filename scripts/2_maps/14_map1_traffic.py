"""Step 14: the finished traffic map for LinkedIn (4:5 portrait, 2160 x 2700 px).

Run from the project folder with:  uv run python scripts/2_maps/14_map1_traffic.py

Input : Data/clean/traffic_aadt.gpkg (layer "major")   FDOT daily traffic, 2025
        Data/clean/county_base.gpkg                    county outlines
        Data/raw/carto_key.txt                         your CARTO key (stays on your computer)
Output: exports/map1_traffic_final.png

It draws the map itself: CARTO Positron tiles (no labels), the town labels, county lines,
then the roads on top (grey / yellow / orange / red by traffic, thicker = busier), then the
title, legend, I-95 callout and credits.
"""
import io, math, os, urllib.request
import geopandas as gpd
from PIL import Image, ImageDraw, ImageFont

W, H = 2160, 2700                       # final size in pixels (4:5)
Z = 10                                  # tile zoom (tiles are fetched at 2x = 512 px)
WORLD = 512 * 2 ** Z                    # width of the whole world in pixels at this zoom
LON0, LAT0 = -80.62, 27.05              # top-left corner of the map
KEY = open("Data/raw/carto_key.txt").read().strip()

# -- classes (lower bound, colour, legend label) ----------------------------------------
CLASSES = [(200_000, "#a50026", "200,000 or more"), (150_000, "#f46d43", "150,000 to 200,000"),
           (100_000, "#fee08b", "100,000 to 150,000"), (50_000, "#c9ced3", "50,000 to 100,000")]

def colour(v):
    for lo, c, _ in CLASSES:
        if v >= lo:
            return c

def width(v):                           # 0.3 -> 1.8 "mm" in QGIS; here in pixels, like scale_linear
    return round(5 + (v - 50_000) / (336_000 - 50_000) * 12)

def px(lon, lat):                       # lon/lat -> pixel on our canvas (web mercator)
    x = (lon + 180) / 360 * WORLD
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * WORLD
    return x - X0, y - Y0

X0 = (LON0 + 180) / 360 * WORLD
Y0 = (1 - math.log(math.tan(math.radians(LAT0)) + 1 / math.cos(math.radians(LAT0))) / math.pi) / 2 * WORLD

# -- 1. tiles ---------------------------------------------------------------------------
def tiles(style):
    img = Image.new("RGBA", (W, H))
    for tx in range(int(X0 // 512), int((X0 + W) // 512) + 1):
        for ty in range(int(Y0 // 512), int((Y0 + H) // 512) + 1):
            url = f"https://basemaps.cartocdn.com/rastertiles/{style}/{Z}/{tx}/{ty}@2x.png?key={KEY}"
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-project"})).read()
            img.paste(Image.open(io.BytesIO(data)).convert("RGBA"), (round(tx * 512 - X0), round(ty * 512 - Y0)))
    return img

base = tiles("light_nolabels")
labels = tiles("light_only_labels")
# hide the Bahamas (islands and their labels) in the ocean on the right
ocean = base.getpixel((round(px(-79.6, 26.5)[0]), round(px(-79.6, 26.5)[1])))
x1, y1 = px(-79.5, 25.95); x2, y2 = px(-79.0, 25.0)
ImageDraw.Draw(base).rectangle([x1, y1, x2, y2], fill=ocean)
ImageDraw.Draw(labels).rectangle([x1, y1, x2, y2], fill=(0, 0, 0, 0))
# lighten the water (ocean, bays, lakes) so the big ocean area doesn't look heavy
import numpy as np
WATER_NEW = np.array([234, 238, 241], float)
arr = np.array(base).astype(float)
dist = np.abs(arr[..., :3] - np.array(ocean[:3], float)).max(axis=2)
w = np.clip((10 - dist) / 10, 0, 1)[..., None]
arr[..., :3] = arr[..., :3] * (1 - w) + WATER_NEW * w
base = Image.fromarray(arr.astype("uint8"), "RGBA")
img = base

# -- 2. county lines --------------------------------------------------------------------
d = ImageDraw.Draw(img, "RGBA")
counties = gpd.read_file("Data/clean/county_base.gpkg")
counties = counties[counties["STUDY"] == "yes"]
def draw_lines(geom, fill, w):
    for g in getattr(geom, "geoms", [geom]):
        if g.geom_type == "LineString":
            d.line([px(x, y) for x, y in g.coords], fill=fill, width=w, joint="curve")
        elif g.geom_type == "Polygon":
            for ring in [g.exterior, *g.interiors]:
                d.line([px(x, y) for x, y in ring.coords], fill=fill, width=w, joint="curve")
        elif hasattr(g, "geoms"):
            draw_lines(g, fill, w)
for geom in counties.geometry:
    draw_lines(geom, (110, 118, 125, 170), 4)

# -- 3. roads, busiest last so they sit on top ---------------------------------------------
roads = gpd.read_file("Data/clean/traffic_aadt.gpkg", layer="major").to_crs(4326).sort_values("AADT")
for _, r in roads.iterrows():
    draw_lines(r.geometry, colour(r["AADT"]), width(r["AADT"]))
peak = roads.loc[roads["AADT"].idxmax()]

def shift_label(box, dx, dy):                              # move one town label so it clears a marker
    crop = labels.crop(box)
    ImageDraw.Draw(labels).rectangle(box, fill=(0, 0, 0, 0))
    labels.alpha_composite(crop, dest=(box[0] + dx, box[1] + dy))
shift_label((535, 1487, 865, 1538), 215, 0)
# labels go back on TOP of the lines, so town names are never hidden (their white halo keeps them readable)
img = Image.alpha_composite(img, labels)
d = ImageDraw.Draw(img, "RGBA")

# -- 4. text (brand: Space Grotesk for headings, JetBrains Mono for the small technical type) --
def grotesk(size, weight=700):
    f = ImageFont.truetype("fonts/SpaceGrotesk.ttf", size); f.set_variation_by_axes([weight]); return f
def mono(size, weight=400):
    f = ImageFont.truetype("fonts/JetBrainsMono.ttf", size); f.set_variation_by_axes([weight]); return f
INK, SOFT, GREY = (38, 44, 50, 255), (84, 92, 100, 255), (110, 118, 125, 255)
d = ImageDraw.Draw(img, "RGBA")
LEFT = 1180
d.text((LEFT, 105), "[ 26.1° N, 80.2° W ]  SOUTH FLORIDA", font=mono(30), fill=GREY)
d.text((LEFT, 190), "Where South\nFlorida's traffic\nis heaviest", font=grotesk(100), fill=INK, spacing=14)
d.text((LEFT, 560), "Average vehicles per day on major\nroads in Miami-Dade, Broward\nand Palm Beach counties", font=grotesk(40, 400), fill=SOFT, spacing=10)

# legend
ly = 830
d.rounded_rectangle([LEFT - 50, ly - 45, LEFT + 870, ly + 80 + 4 * 76 + 5], radius=28, fill=(250, 251, 251, 235))   # pale card so the grey swatch shows
d.text((LEFT, ly), "VEHICLES PER DAY", font=mono(30, 600), fill=GREY)
for i, (lo, c, lab) in enumerate(reversed(CLASSES)):      # least to most
    y = ly + 80 + i * 76
    d.line([(LEFT, y + 22), (LEFT + 110, y + 22)], fill=c, width=width(lo + 1_000 if lo > 50_000 else 60_000))
    d.text((LEFT + 150, y), lab, font=mono(38), fill=INK)

# county names (small, in the empty land to the west)
for name, lat in [("PALM BEACH\nCOUNTY", 26.78), ("BROWARD\nCOUNTY", 26.30), ("MIAMI-DADE\nCOUNTY", 25.62)]:
    x, y = px(-80.60, lat)
    d.text((x, y), name, font=mono(26), fill=GREY, spacing=6)

# callout on the busiest segment
c = peak.geometry.interpolate(0.5, normalized=True)
cx, cy = px(c.x, c.y)
tx, ty = LEFT, 1730                       # text sits below the town label, so the line misses it
d.line([(cx + 8, cy + 18), (tx - 30, ty + 60)], fill=INK, width=4)
d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=INK, width=5)
d.text((tx, ty), "I-95 through\nFort Lauderdale", font=grotesk(56), fill=INK, spacing=8)
d.text((tx, ty + 150), "~336,000 vehicles a day", font=mono(40, 500), fill=(165, 0, 38, 255))

# road tags: I-95 and Florida's Turnpike (road IDs checked against OpenStreetMap)
I95 = {86070000, 87270000, 93220000, 93220903, 93220904}
TPK = {86470000, 86471000, 87470000, 87471000, 93470000}
def tag(ids, target_lat, text, dark, side=0):          # side=-1 puts the tag to the left of the road
    pts = [pt for g in roads[roads["ROADWAY"].astype(int).isin(ids)].geometry
           for part in getattr(g, "geoms", [g]) for pt in part.coords]
    lon, lat = min(pts, key=lambda p: abs(p[1] - target_lat))[:2]
    rx, y = px(lon, lat)
    f = mono(30, 700); w = d.textlength(text, font=f)
    x = rx + side * (w / 2 + 16 + 40)
    if side:                                            # short line joining the tag to the road
        d.line([(x - side * (w / 2 + 16), y), (rx, y)], fill=(10, 12, 14, 255) if dark else INK, width=4)
    box = [x - w / 2 - 16, y - 28, x + w / 2 + 16, y + 28]
    d.rounded_rectangle(box, radius=12, fill=(10, 12, 14, 255) if dark else (255, 255, 255, 255), outline=(255, 255, 255, 255) if dark else INK, width=3)
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255) if dark else INK, anchor="mm")
for lat in (26.66, 26.27, 25.86):
    tag(I95, lat, "I-95", True, side=1)
for lat in (26.55, 25.79):
    tag(TPK, lat, "FL TURNPIKE", False, side=-1)

# sign-off and credits
d.text((LEFT, H - 450), "Martin Francisco Saps", font=grotesk(70), fill=(20, 24, 28, 255))
d.text((LEFT, H - 360), "urban researcher", font=mono(42, 600), fill=(48, 54, 60, 255))
d.line([(LEFT, H - 285), (LEFT + 120, H - 285)], fill=GREY, width=3)
d.text((LEFT, H - 250), "Data: Florida DOT, 2025 traffic counts\nBasemap: © OpenStreetMap contributors, © CARTO\nRoads above 50,000 vehicles/day only",
       font=mono(25), fill=GREY, spacing=8)

os.makedirs("exports", exist_ok=True)
img.convert("RGB").save("exports/map1_traffic_final.png")
print("saved exports/map1_traffic_final.png", img.size, "| peak segment at", round(c.y, 3), round(c.x, 3), "AADT", peak["AADT"])
