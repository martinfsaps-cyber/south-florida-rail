# South Florida: traffic and rail

Three maps of Miami-Dade, Broward and Palm Beach counties, built with Python (geopandas, Pillow):

1. **Traffic** (`images/map1_traffic_final.png`): average daily vehicles on major roads, 2025.
2. **Existing rail** (`images/map2_rail_final.png`): Brightline, Tri-Rail, Metrorail, Metromover and the South Dade TransitWay, with the share of residents living within half a mile of a station.
3. **Proposed corridors** (`images/map3_proposed_final.png`): three proposed Miami-Dade corridors. None are approved; only the Northeast corridor has funding. Counts residents newly within half a mile of a proposed stop.

## Run it

- `scripts/1_data/` (01-13) builds the layers into `Data/clean/`: rail systems, traffic, county base and the proposed corridors.
- `scripts/2_maps/` (14-17) draws the three maps (14, 15, 17) and computes the population statistics (16).

Run from the project folder, for example `uv run python scripts/2_maps/14_map1_traffic.py`. The map scripts fetch CARTO basemap tiles and read a CARTO key from `Data/raw/carto_key.txt` (not included; get your own key).

## Data (not included, download from the sources)

- Traffic counts (AADT): Florida DOT, Transportation Data and Analytics, 2025.
- Tri-Rail: SFRTA GTFS. Metrorail, Metromover, TransitWay: Miami-Dade Transit.
- Brightline track: US DOT North American Rail Network. Brightline stations were placed by hand.
- Population: US Census Bureau, 2020 PL 94-171 redistricting data and block boundaries.
- Basemap: © OpenStreetMap contributors, © CARTO.

## Caveats

Traffic is volume, not delay. Station-access figures are straight-line half-mile buffers, not walking distance, and are approximate.
Brightline station positions are hand-placed; proposed corridors are drawn from published plans and are not official alignments.
