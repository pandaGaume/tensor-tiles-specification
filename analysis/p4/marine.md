# Copernicus Marine | Daily horizontal currents

## Source and scope

[Global Ocean Physics Analysis and Forecast](https://data.marine.copernicus.eu/product/GLOBAL_ANALYSISFORECAST_PHY_001_024/description) · [service catalog](https://data.marine.copernicus.eu/product/GLOBAL_ANALYSISFORECAST_PHY_001_024/services) · [Product User Manual, issue 2.2, October 2025, pp. 31–32](https://documentation.marine.copernicus.eu/PUM/CMEMS-GLO-PUM-001-024.pdf#page=31).

Use cmems_mod_glo_phy-cur_anfc_0.083deg_P1D-m. The time series is a daily mean. A noon label does not represent an instantaneous velocity. Check actual time bounds in the downloaded product. The example header uses hours since 1950 and a Gregorian calendar. Normalize to the fixture epoch only after decoding the native time metadata.

## Source mapping

| Dimension | Source evidence | Coordinate fixture |
| --- | --- | --- |
| Time | One time in the manual's file example | Jan 1 and 2, 2025 at 12 UTC, offsets 12 and 36 h |
| Depth | 50 levels, positive down, valid range 0.494025 to 5727.917 m | Integer indices 0 through 49 pending source coordinates |
| Latitude | 2,041 samples from −80° to 90° | −80 + i/12 degrees north |
| Longitude | 4,320 samples from −180° to about 179.9167° | −180 + j/12 degrees east |

The analytic horizontal grid follows the nominal resolution. The header reports floating-point steps. Never accumulate rounded steps to reconstruct exact file coordinates. Compare each actual coordinate with the nominal one before claiming an exact match. The full depth vector belongs to this dataset revision. Do not borrow depths from a different ocean product or assume they are uniformly spaced.

Keep uo and vo as separate eastward and northward FP32 fields in m/s. The two components can have distinct validity masks. Read the file's fill value before scaling. The manual's 9.96921e36 sentinel is finite. Testing only for NaN would turn land into extreme currents. A zero component can be valid. The fixture has no vertical velocity.

## Probe and replay

Use the Marine Toolbox subset interface on the daily currents dataset. Request uo and vo, all depths, longitude −0.1° to 0.1°, latitude 44.9° to 45.1°, and January 1–2, 2025 inclusive. Save NetCDF with decoded coordinates available to xarray. Keep the two dates in a single file or concatenate along time after verifying equal grids. Record the service version, analysis or forecast status and issue time. Follow the [local probe instructions](README.md#verify-the-production-sources).

The selected point is 45° N, 0° E on January 1 at noon, first depth. Its global indices in the **full nominal grid** are [0,0,1500,2160]. Divide by [1,5,157,120] to obtain block [0,0,9,18] and local [0,0,87,0]. A regional subset has different array offsets. The probe selects by coordinate to avoid this ambiguity.

After verifying depth values, replace depthIndex with an explicit meter axis and publish a new revision. For reprojection, convert the horizontal vector from its local tangent basis into a common body-fixed basis before interpolation. Account for masks across coastlines. Reject points south of 80° S unless an explicit alternate source is available. The [composite sketch](composition.md) does not fill that gap.
