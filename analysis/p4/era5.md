# ERA5 | Hourly temperature on pressure levels

## Source and scope

Use the CDS [hourly pressure-level reanalysis](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels?tab=overview), DOI [10.24381/cds.bd0915c6](https://doi.org/10.24381/cds.bd0915c6). The [ECMWF data documentation](https://confluence.ecmwf.int/pages/viewpage.action?pageId=348786747) lists the 37 pressures. Choose the 0.25° reanalysis. The ensemble and the reduced time-series product have different sampling.

The fixture covers 24 instantaneous temperature fields on January 1, 2025 UTC. Normalize the field name to t, unit K, and order dimensions [time,pressure,latitude,longitude]. The chosen global representation includes both poles, 721 latitudes and 1,440 unique longitudes. It is an output convention. Inspect the actual source array before permuting it.

## Coordinate normalization

1. Decode valid time and retain 00 through 23 UTC. Reject duplicate or missing selected times.
2. Convert Pa to hPa only when the unit says Pa. Sort pressures ascending and apply the same permutation to values and masks. At 850 hPa the zero-based normalized index is 30. A descending 37-level source would use index 6.
3. Sort latitude from −90 to +90. For a north-first global source, normalized row i corresponds to source row 720 − i.
4. Normalize longitude modulo 360 and reorder cells. A source at −0.25° maps to 359.75°. Validate any duplicate seam column before dropping it. Preserve all polar values until the destination pole policy is defined.

Pressure surfaces move with atmospheric conditions. Do not equate 850 hPa with a fixed altitude or treat pressure as the z coordinate of a geometric cube. A later geometric product requires geopotential, a stated height convention and an explicit below-ground policy.

## Probe and replay

Select reanalysis, temperature, all 37 pressure levels, January 1, 2025, hourly, NetCDF, area north 45.25°, west 0°, south 44.75°, east 0.5°. Extract the NetCDF file if the CDS response is an archive. Preserve the request and original coordinate attributes. Follow the [local probe instructions](README.md#verify-the-production-sources). The probe accepts t, time or valid_time, and level or pressure_level. It checks the supplied pressure set and reads the noon point by coordinate.

For 12 UTC, 850 hPa, 45° N and 0° E, global indices are [12,30,540,0]. The [descriptor](descriptors/era5.json) gives block [12,0,5,0] and local [0,30,25,0]. Read temperature independently at that coordinate before comparing to an exported tile. Comparing by array offset alone could silently swap north and south.
