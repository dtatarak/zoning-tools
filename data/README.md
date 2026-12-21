# Data

Small GIS extracts used by the examples. All layers are for Somerville, MA; the examples reproject them to
Massachusetts State Plane Mainland (EPSG:26986, meters).

| Path | Contents | Source |
|:---|:---|:---|
| `somerville/zoning/Zoning.shp` | Zoning districts (`ZONECODE`, `ZONEDESC`) | City of Somerville open data, https://data.somervillema.gov/GIS-Data/ |
| `somerville/neighborhoods/Neighborhoods.shp` | Neighborhood boundaries | City of Somerville open data, https://data.somervillema.gov/GIS-Data/ |
| `somerville/M274_parcels_CY25_FY25_sde.gdb` | Tax parcels (layer `M274TaxPar`, includes `ROW` polygons for streets) and assessor records, CY25 / FY25 | MassGIS Property Tax Parcels, town code M274 |
| `somerville/mbta_rapid_transit/MBTA_NODE.shp` | MBTA rapid transit stations | MassGIS, https://www.mass.gov/info-details/massgis-data-mbta-rapid-transit |
| `osm_cache/` | Cached OpenStreetMap (Overpass) responses used by the walkshed check in the Gilman Square example, so it runs offline | OpenStreetMap contributors (ODbL) |
| `somerville/Buildings/Buildings.shp` | Building footprints, with the street address but no height. The 2040 scenario in the Gilman Square example takes each building's stories from the assessor's record of the parcel it stands on (`M274Assess` in the parcel geodatabase, joined through `LOC_ID`) | City of Somerville GIS (its `.shp.xml` names the city's `CityDownloads/Buildings` file, created 2023-07-13, so it is older than the CY25 parcels) |

Each shapefile's `.shp.xml` file holds the publisher's metadata. Check the publishers' terms before redistributing
the data outside this repository.
