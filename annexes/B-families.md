# Annex B. Application families and candidate profiles

Informative · TT 1.0 WD 01

## B.1 What a family adds

Two producers can agree on the shape [32,64,64,3] and still disagree about every velocity in the tile. One may store east, north and up. The other may store components along body-fixed X, Y and Z. A profile settles that question before either producer publishes data.

A family groups applications that share conventions. A profile is a versioned contract for a specific exchange. The labels below identify candidates for review. They confer no conformance status under this edition.

| Candidate | Typical scheme | Questions the profile settles |
| --- | --- | --- |
| TT-SURFACE | Equiangular cube | Body, reference surface, elevation datum, image color space |
| TT-VOLUME | Stratified cube | Meaning of z, reference level, column direction, wet or solid cells |
| TT-OPTICAL-MEDIUM | Grid or stratified cube | Spectral bands, coefficient units, scattering convention |
| TT-ATM | Stratified cube | Altitude or pressure, gas composition, time, aerosol properties |
| TT-OCEAN | Equiangular or stratified cube | Sea level, vertical datum, currents, salinity, coastline mask |
| TT-RT | Regular grid | Angular conventions, wavelength, normalization and radiometric quantity |
| TT-SUB | Stratified cube or grid | Geological datum, layers, porosity, discontinuities |
| TT-CFD | Regular grid | Cell locations, boundary conditions, velocity frame |
| TT-MECH | Regular grid | Stress measure, sign, tensor symmetry and component order |
| TT-EM | Regular grid | Frequency, phase reference, phasor sign and complex components |
| TT-ML | Regular grid | Feature order, preprocessing, model revision and normalization |

## B.2 Planetary geometry

A surface profile records the body name, body-fixed frame, epoch if relevant, length unit and reference shape. For a triaxial ellipsoid with semiaxes a, b and c, a radial model intersects the unit direction d at radius

```text
r = 1 / sqrt((dx/a)^2 + (dy/b)^2 + (dz/c)^2)
```

A radial column places height h at (r + h)d. A geodetic model instead offsets a reference point along the ellipsoid normal. These conventions give different positions away from the principal axes. State the convention explicitly, including the mapping from cube direction to the reference point. For a moving sea surface, identify the surface revision and time used by the volume.

A producer can ingest Web Mercator imagery, reproject it to the cube and record the source CRS and resampling method in provenance. Mark missing polar coverage invalid. A native Mercator exchange needs its own scheme definition and tests.

## B.3 Atmosphere and ocean

A useful first exchange pairs two volumes with a surface field. Give them the same body frame, horizontal grid and time reference. Keep vertical resolution independent. The air column can concentrate samples near the ground while the water column concentrates them near the surface.

| Field | Unit | Value shape | Interpretation |
| --- | --- | --- | --- |
| temperature | K | [] | Specify in situ, potential or conservative temperature |
| pressure | Pa | [] | State absolute or gauge pressure and reference |
| density | kg/m³ | [] | Mass per unit volume |
| velocity | m/s | [3] | Body-fixed Cartesian components in X, Y, Z order |
| absolute_salinity | g/kg | [] | Mass fraction expressed in grams per kilogram |
| surface_height | m | [] | Displacement from the named datum, positive up |
| aerosol_extinction | m⁻¹ | [B] | Extinction by aerosols in each of B bands |

The [ocean example](../examples/ocean.json) uses depth positive downward from a fixed spherical reference. At vertical level 1, two blocks of four cells span 200 m. With exponent 2 the centers nearest and farthest from the surface lie at 0.78125 m and 175.78125 m. A current of zero is a valid observation. Land has an invalid mask. Rotating a face must preserve the direction of a body-fixed velocity.

Currents on staggered grids require separate tile sets for components at different positions, or an explicit collocation step before publication. A shared mask cannot describe three independent component locations.

For a time series, identify the time scale, epoch, interval boundaries and whether each value is instantaneous or averaged. A regular grid can include time as an axis. The cube schemes in this edition use a separate tile set per time slice, indexed by an external catalog.

## B.4 Optical properties and radiative transfer

For a shared optical medium profile, list wavelengths in vacuum or specify the chosen medium. Distinguish point samples from band averages. Record band edges and response weights for averages. Use the same order in every spectral field.

| Quantity | Unit | Suggested consistency check |
| --- | --- | --- |
| Absorption and scattering coefficients | m⁻¹ | Both are nonnegative in a passive medium |
| Extinction coefficient | m⁻¹ | Equals absorption plus scattering for the same constituents and band |
| Single-scattering albedo | 1 | Scattering divided by extinction when extinction is positive |
| Transmittance | 1 | Between zero and one for passive direct transmission |
| Spectral radiance | W m⁻² sr⁻¹ nm⁻¹ | Specify propagation direction and wavelength convention |
| Spectral irradiance | W m⁻² nm⁻¹ | Identify the receiving surface normal |

A proposed TT-RT table uses the outward local normal and directions from the sample toward the star and the viewer. Positive zenith cosines lie above the horizon. Record whether relative azimuth is signed or folded into [0,π]. Folding assumes symmetry. State whether the phase function integrates to 1 or 4π over solid angle.

The [radiative transfer example](../examples/radiance.json) partitions height and two zenith cosines. The three wavelengths travel together as one value. A client reading the middle component obtains the 550 nm sample. A profile for separate spectral requests would move wavelength into the domain.

At the air–water interface, keep incident and transmitted radiance distinct. Record the normal orientation, refractive indices and which side owns each quantity. Document any Fresnel factors already applied so a renderer can avoid applying them twice.

## B.5 Publishing a profile

A profile author can start with one reproducible exchange. Publish the profile identifier and version, dependencies, supported schemes, required metadata, field dictionary, coordinate transforms, missing-data policy and level aggregation rules. Supply at least one valid example and a failing case that passes the core tests.

For instance, two ocean tiles can each pass every core check while using opposite depth signs. A profile test can compare the declared positive direction with the position of a known seabed sample. If two profiles give incompatible meanings to the same field, publish separate fields or separate sets until the conflict is resolved.
