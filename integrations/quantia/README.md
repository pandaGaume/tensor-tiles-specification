# P4.1 | Physical quantities in SpaceXR

This review uses [Quantia 0.3.0](https://github.com/pandaGaume/quantia/tree/00586f852196682605d10edef2f2a2e6e076d4ba) to interpret units in the [P4 coordinate fixtures](../../analysis/p4/README.md) and the [WD02 radiance example](../../proposals/wd02/examples/radiance.json). It leaves the descriptors, native Protobuf envelope and glTF extension unchanged. Quantia is a SpaceXR implementation choice. Other readers can implement the same physical conventions independently.

## Contract

The [sidecar profile](profile.json) associates each fixture ID and axis or field name with a role. The role supplies an expected source token and a Quantia IUnitTag. For example, eastward velocity uses the token `m s-1` and the tag `{"quantity":"Speed","unit":"mps"}`. The basis still matters. Eastward and northward velocities share a unit.

[quantities.mjs](quantities.mjs) checks each declared name and token, resolves keys through resolveUnit and converts explicit quantities using Quantity.Convert or the temperature wrappers. Unknown names, unit mismatches and invalid conversion requests fail. A null tag preserves a known semantic role without authorizing conversion. This fixture mapping is scoped to the checked-in examples. Production discovery would also need the descriptor revision and a validated profile version.

| Input | Quantia key | Additional information retained by the application |
| --- | --- | --- |
| ERA5 pressure | Pressure.hPa | Absolute pressure. Height requires separate physical data. |
| Temperature | Temperature.k | Use TemperatureDelta for intervals. An 18 °F difference is 10 K. |
| Time offset | Timespan.Hour | Epoch, calendar, instant or interval, forecast issue and valid time |
| Degrees north or east | Angle.d | Axis orientation, datum, longitude wrap and pole policy |
| Ocean components | Speed.mps | Signed values in the local east and north basis |
| Height | Length.m | Vertical origin, sign and radial or geodetic convention |
| Cosine | Dimensionless.ratio | A cosine is an input to an inverse trigonometric operation. Unit conversion alone cannot recover the angle. |
| Depth index and fractional lookup index | Unmapped | Use the source coordinate table. |
| Spectral radiance | Unmapped | Preserve W m⁻² sr⁻¹ nm⁻¹ and the wavelength convention. Quantia 0.3.0 has no registered spectral radiance type. |

Keys are case sensitive. For example, the display symbol km maps to Length.Km. The [unit catalog](https://github.com/pandaGaume/quantia/blob/00586f852196682605d10edef2f2a2e6e076d4ba/docs/CATALOGUE.md) is the reference. Never infer a class from the display symbol alone.

## Order of operations

1. Resolve the profile and identify the physical quantity. Reject incompatible source metadata before reading a block.
2. Check validity and remove fill values before applying descriptor scale and offset once. Apply unit conversions only to valid values. Preserve the mask.
3. Reconcile time support, vertical datum and vector basis. For periodic longitude, wrap the query against the declared period. For a cube crossing, compare vectors in a common frame.
4. Apply the reduction defined by the field profile. Carry coverage and weighting information to the next level. Quantia cannot choose a reduction from the unit alone.

### Synthetic coarsening check

Two valid cells have areas 1 m² and 30,000 cm². Their masses are 500 g and 1 kg. Their temperatures are 0 °C and 293.15 K. A masked cell covers another 4 m². Valid mass sums to 1.5 kg. The area-weighted temperature over the valid footprint is 288.15 K. Coverage is 50%. The valid mass is a partial sum. It cannot be reported as a total over the full footprint.

This is an illustrative surface statistic. A thermal mixing model would require different weights. For density, preserve the volume integral using physical cell volumes. For a face flux, retain signed orientation and face areas. For spectral radiance, specify the spectral response and angular measure before combining bins. A sample with unknown support should stay at the original resolution.

## Reproduce

From this directory, use Node.js 20.11 or later:

```sh
npm install --no-package-lock --ignore-scripts
npm test
```

The review ran the eight tests against the pinned TypeScript sources transpiled locally with Node.js 24.24.0, using explicit .js suffixes for relative ESM imports. The npm distribution was not tested. No production weather files or GPU measurements were used. This is a unit adapter and test suite. Reprojection, ephemerides, solver validation and the production runtime remain outside this change.
