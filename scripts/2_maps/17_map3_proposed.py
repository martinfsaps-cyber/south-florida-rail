"""Step 17: the finished proposed-corridors map for LinkedIn (4:5 portrait, 2160 x 2700 px).

Run from the project folder with:  uv run python scripts/2_maps/17_map3_proposed.py

Input : Data/clean/proposed_ne_corridor.gpkg, proposed_east_west.gpkg, proposed_beach.gpkg (layers "line", "stations")
        Data/clean/south_florida_rail.gpkg (existing rail, drawn faint), county_base.gpkg, Data/raw/carto_key.txt
Output: exports/map3_proposed_final.png

Same look as maps 1 and 2, zoomed in on the three corridors (tiles at zoom 11, enlarged by K). Proposed lines are dashed and
coloured; existing rail is faint grey. Routes are approximate (placed from county documents).
"""
import io, math, os, urllib.request
import numpy as np
import geopandas as gpd
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString
from shapely.ops import substring

W, H = 2160, 2700
Z = 11
WORLD = 512 * 2 ** Z
LON0, LAT0 = -80.4436, 26.09
K = 1.25                                  # enlarge the zoom-11 tiles so the corridors fill more of the page
KEY = open("Data/raw/carto_key.txt").read().strip()

def px(lon, lat):
    x = (lon + 180) / 360 * WORLD
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * WORLD
    return (x - X0) * K, (y - Y0) * K
X0 = (LON0 + 180) / 360 * WORLD
Y0 = (1 - math.log(math.tan(math.radians(LAT0)) + 1 / math.cos(math.radians(LAT0))) / math.pi) / 2 * WORLD

# -- 1. basemap (same as maps 1 and 2) ----------------------------------------------------------
def tiles(style):
    w, h = math.ceil(W / K) + 1, math.ceil(H / K) + 1
    img = Image.new("RGBA", (w, h))
    for tx in range(int(X0 // 512), int((X0 + w) // 512) + 1):
        for ty in range(int(Y0 // 512), int((Y0 + h) // 512) + 1):
            url = f"https://basemaps.cartocdn.com/rastertiles/{style}/{Z}/{tx}/{ty}@2x.png?key={KEY}"
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-project"})).read()
            img.paste(Image.open(io.BytesIO(data)).convert("RGBA"), (round(tx * 512 - X0), round(ty * 512 - Y0)))
    return img.resize((round(w * K), round(h * K)), Image.LANCZOS).crop((0, 0, W, H))

def lighten_water(base, ocean):
    arr = np.array(base).astype(float)
    dist = np.abs(arr[..., :3] - np.array(ocean[:3], float)).max(axis=2)
    wt = np.clip((10 - dist) / 10, 0, 1)[..., None]
    arr[..., :3] = arr[..., :3] * (1 - wt) + np.array([234, 238, 241], float) * wt
    return Image.fromarray(arr.astype("uint8"), "RGBA")

base, labels = tiles("light_nolabels"), tiles("light_only_labels")
ocean = base.getpixel((round(px(-80.05, 25.85)[0]), round(px(-80.05, 25.85)[1])))
ImageDraw.Draw(labels).rectangle([0, 2360, 230, 2600], fill=(0, 0, 0, 0))   # clipped town labels at the left edge
img = lighten_water(base, ocean)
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

# -- 2. existing rail (faint) and proposed corridors ---------------------------------------------
FAINT = (150, 158, 166, 255)
for g in gpd.read_file("Data/clean/south_florida_rail.gpkg", layer="lines").to_crs(4326).geometry:
    draw_lines(g, FAINT, 9)
CORR = {"ne_corridor": ("#d6336c", "Northeast Corridor"), "east_west": ("#e8890c", "East-West Corridor"),
        "beach": ("#1c8a5a", "Beach Corridor")}
for key, (col, _) in CORR.items():
    f = f"Data/clean/proposed_{key}.gpkg"
    for g in gpd.read_file(f, layer="line").to_crs(4326).geometry:
        draw_lines(g, col, 16, dash=(38, 22))
for key, (col, _) in CORR.items():
    for g in gpd.read_file(f"Data/clean/proposed_{key}.gpkg", layer="stations").to_crs(4326).geometry:
        x, y = px(g.x, g.y)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255, 255), outline=col, width=6)

def shift_label(box, dx, dy):                              # move one town label so it clears a marker
    crop = labels.crop(box)
    ImageDraw.Draw(labels).rectangle(box, fill=(0, 0, 0, 0))
    labels.alpha_composite(crop, dest=(box[0] + dx, box[1] + dy))
shift_label((995, 1185, 1260, 1230), 0, -60)
shift_label((850, 1260, 988, 1305), -130, 0)
# labels go back on TOP of the lines, so town names are never hidden (their white halo keeps them readable)
img = Image.alpha_composite(img, labels)
d = ImageDraw.Draw(img, "RGBA")

# -- 3. text (same brand as the other maps) -------------------------------------------------------
import csv
def grotesk(size, weight=700):
    f = ImageFont.truetype("fonts/SpaceGrotesk.ttf", size); f.set_variation_by_axes([weight]); return f
def mono(size, weight=400):
    f = ImageFont.truetype("fonts/JetBrainsMono.ttf", size); f.set_variation_by_axes([weight]); return f
INK, SOFT, GREY = (38, 44, 50, 255), (84, 92, 100, 255), (110, 118, 125, 255)
LEFT = 1330
newly = int(list(csv.DictReader(open("Data/clean/pop_near_proposed.csv")))[0]["newly_reached"])
newly_txt = f"+{round(newly, -3):,}"
d.text((LEFT, 105), "[ 25.8° N, 80.2° W ]  MIAMI-DADE", font=mono(30), fill=GREY)
d.text((LEFT, 190), "Proposed rail\nimprovements", font=grotesk(100), fill=INK, spacing=14)
d.text((LEFT, 430), "Miami-Dade County", font=grotesk(40, 400), fill=SOFT)

# two stats side by side: nothing approved yet, and who would gain a station nearby
d.text((LEFT, 570), "1 of 3", font=grotesk(90), fill=INK)
d.text((LEFT, 685), "corridors is funded.\nNone is built yet.", font=mono(28), fill=SOFT, spacing=8)
d.text((LEFT + 400, 570), newly_txt, font=grotesk(90), fill=(214, 51, 108, 255))
d.text((LEFT + 400, 685), "more residents within\nhalf a mile of a train\nor BRT stop", font=mono(28), fill=SOFT, spacing=8)

ly = 915
rows = [("ne_corridor", "Northeast Corridor", ["Local service on Brightline's", "track, MiamiCentral to Aventura", "Funded; 2032 target, deal with", "Brightline unsettled"]),
        ("east_west", "East-West Corridor (BRT)", ["Bus rapid transit from west", "Miami-Dade to the Miami", "Intermodal Center", "Not funded"]),
        ("beach", "Beach Corridor", ["Downtown Miami to Miami Beach", "Not funded"])]
heights = [56 + 42 * len(r[2]) + 30 for r in rows]
d.rounded_rectangle([LEFT - 50, ly - 45, LEFT + 800, ly + 80 + sum(heights) + 80 + 30], radius=28, fill=(250, 251, 251, 235))
d.text((LEFT, ly), "PROPOSED CORRIDORS", font=mono(30, 600), fill=GREY)
y = ly + 80
for (key, name, lines), hgt in zip(rows, heights):
    col, _ = CORR[key]
    for k in range(3):
        d.line([(LEFT + k * 40, y + 24), (LEFT + k * 40 + 26, y + 24)], fill=col, width=16)
    d.text((LEFT + 150, y - 6), name, font=mono(36, 600), fill=INK)
    for i, ln in enumerate(lines):
        d.text((LEFT + 150, y + 46 + i * 42), ln, font=mono(32), fill=SOFT)
    y += hgt
d.line([(LEFT, y + 24), (LEFT + 110, y + 24)], fill=FAINT, width=9)
d.text((LEFT + 150, y - 6), "Existing transport", font=mono(36, 600), fill=INK)
d.text((LEFT, ly + 80 + sum(heights) + 80 + 90), "Routes and stops are approximate.", font=mono(30), fill=SOFT)

for name, lat in [("BROWARD\nCOUNTY", 26.04), ("MIAMI-DADE\nCOUNTY", 25.93)]:
    x, yy = px(-80.445, lat); d.text((30, yy), name, font=mono(26), fill=GREY, spacing=6)

# sign-off and credits
d.text((LEFT, H - 450), "Martin Francisco Saps", font=grotesk(70), fill=(20, 24, 28, 255))
d.text((LEFT, H - 360), "urban researcher", font=mono(42, 600), fill=(48, 54, 60, 255))
d.line([(LEFT, H - 285), (LEFT + 120, H - 285)], fill=GREY, width=3)
d.text((LEFT, H - 250), "Data: Miami-Dade Dept. of Transportation\nand Public Works, Tri-Rail (SFRTA),\nMiami-Dade Transit, US Census 2020\nBasemap: © OpenStreetMap contributors, © CARTO",
       font=mono(25), fill=GREY, spacing=8)

os.makedirs("exports", exist_ok=True)
img.convert("RGB").save("exports/map3_proposed_final.png")
print("saved exports/map3_proposed_final.png", img.size, newly_txt)
