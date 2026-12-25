# BENV0093 | Onshore wind in Great Britain

Use Python 3.12. Download the repository, open the BENV0093-wind folder and run

```shell
python -m pip install -r requirements.txt
python run.py
```

The offline run uses derived study data. It reproduces the initial spacing test, the non-overlapping shortlist and the weight, land, generation and price scenarios. The final PASS checks are in audit_results.py. Tables are written locally. Use areas.csv for the 20 baseline search rectangles. The old revised.csv is only the initial test.

## What is public

* RQ1. Calculations derived from DESNZ REPD, November 2026 extract, https://www.gov.uk/government/publications/renewable-energy-planning-database-quarterly-extract . Contains public sector information licensed under the Open Government Licence v3.0. Project names and IDs are omitted. X and Y are lower bounds of 25 km east and 50 km north bins, sufficient to reproduce the 50 km grid and its 25 km eastward shift. Do not use them for the 2 km buffer. P is MW.
* RQ2. The 5,945 rows in index.csv contain derived window statistics. E and N are British National Grid centre coordinates. wind, wide and relief are average ranks here, not raw values. Ranking them again gives the same percentiles as the original data. conn is pre-SPA connected area. area is post-SPA total km². Inputs were the UCL course layers, RSPB opportunity class (2015), and JNCC GB SPA boundaries (2026). Contains OS data © Crown copyright and database rights 2016. Original course layers, project points and protected polygons are excluded.
* RQ3. Arup (2025), Tables 3 and 5. The common 38.1% capacity factor is a scenario. Prices are in real 2023 GBP per MWh. support.csv reports an illustrative twenty-year two-way CfD calculation, not an award.
* Reproduction starts from derived data. source/ contains the original upstream scripts for context. These and plot.py require extra local inputs including ukbase.json. They are not called by run.py. For a raw GIS rebuild, supply the original unbinned onshore_full.csv with X and Y, the course wind_speed_5km.nc, terrain.tif, uk_transmission_lines.geojson and ukbase.json, EF_onshore*.gpkg and GB-SPA*.zip. Install scipy, rasterio and geopandas. Run rebuild_gis.py. Do not substitute the public binned coordinates for raw coordinates.

## Revised report checks and maps

After the standard offline run, run 'python report_checks.py'. This adds the connected-land check (five of 36, one of six before SPA subtraction), GB-only denominator, output threshold and priority checks. area_names.csv gives approximate place labels for the numbered rectangles. Name and country labels refer to centres only.

For maps 2 and 4, supply a generalised UK coastline (GeoJSON MultiPolygon geometry in longitude/latitude) and national boundaries (a JSON array of endpoint pairs in longitude/latitude, as in source/Figure1/figure1.py). To also draw map 3, install geopandas and provide the original measured window CSV and the unzipped March 2026 JNCC SPA shapefile. The measured file must include wind in m/s, wide in km, relief in metres and before in square kilometres. Do not use the public ranks for this plot.

~~~shell
python figures.py --coast ukbase.json --borders borders.json
python figures.py --coast ukbase.json --borders borders.json --measurements raw/index.csv --spa raw/GB_SPA_OSGB36_20260331.shp
~~~

Outputs are PDF, SVG and 600 dpi PNG in plots/. The report embeds the lossless map 3 PNG in a PDF to reduce processing time. The original three-panel Figure 1 script uses exact project coordinates and country labels. Figure 5 uses the Arup capacity factor scenarios. Those upstream scripts depend on local inputs. No unbinned course data, private files or account information are included.
