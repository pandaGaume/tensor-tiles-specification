# P4 | Scientific dataset review

December 31, 2026 · Evidence and reproducible checks for [WD02](../../proposals/wd02/README.md) · US English

## Decision record

Keep the source coordinates available even when a client prefers the cube. For ERA5, converting pressure to height changes the scientific query. For ocean currents, reprojecting a vector requires a basis convention. For SpaceXR, a texture layout can hide several independent axes. A source reader should expose these choices before producing a derived cube revision.

| Case | Inspected evidence | Check completed | Still open |
| --- | --- | --- | --- |
| [SpaceXR](spacexr.md) | Pinned Earth and Mars manifests, packer and consumer code | Reconstructed the angle coordinates and checked endpoints, offsets and a synthetic binary | Fetch and verify the two production binaries, compare samples and shader output |
| [Copernicus Marine](marine.md) | Official dataset record and NetCDF header example | Checked nominal horizontal grid, depth indices, date selection and missing values | Read the depth vector, time bounds, masks and velocities in actual files |
| [ERA5](era5.md) | CDS record and ECMWF pressure list | Checked 37 pressures, nominal global grid, axis reversal convention and a pressure query | Compare decoded temperatures and coordinates with an actual CDS extract |

No production field values were available in this checkout. The R2 Earth binary could not be retrieved here. No authenticated Marine or CDS download was performed. No map, observation, timing or physical accuracy result is inferred from generated samples. These four descriptors are coordinate fixtures. They carry no backing inventory, release identifier for a downloaded forecast, or complete WD02 delivery claim. They do not modify WD01, WD02, the glTF extension or the runtime.

## Reproduce the offline review

Use Python 3.11+, NumPy and jsonschema 4.18+. From the repository root:

```sh
python3 analysis/p4/check_p4.py -v
python3 analysis/p4/build.py
git diff --exit-code -- analysis/p4/descriptors
```

The first command compares checked-in descriptors to their generator and the WD02 delta schema. It tests axis ordering, coordinate counts, selected boundaries, level addresses, the optional composite sketch and synthetic source adapters. The second regenerates the JSON. Review source changes before accepting a new snapshot.

All grids use level zero and zero halos. Explicit coordinates preserve endpoint samples and satisfy J3. Tile sizes are convenient divisors, not tuned GPU dimensions. The two weather windows start on January 1, 2025 UTC. These windows are selected for repeatability. They are not claims about files already retrieved.

| Fixture | Shape | Block shape | Blocks | FP32 bytes per block |
| --- | --- | --- | ---: | ---: |
| [Earth](descriptors/earth-angle.json) and [Mars](descriptors/mars-angle.json), each | 2049 | 683 | 3 | 2,732 |
| [Marine](descriptors/marine.json), two scalars | 2 × 50 × 2041 × 4320 | 1 × 5 × 157 × 120 | 9,360 | 753,600 |
| [ERA5](descriptors/era5.json), one scalar | 24 × 37 × 721 × 1440 | 1 × 37 × 103 × 120 | 2,016 | 1,829,280 |

The full, uncompressed weather windows would use 7,053,696,000 and 3,687,828,480 bytes respectively, before masks and framing. The probes only need a small horizontal subset. Do not fetch a global archive to reproduce one point.

## Verify the production sources

[inspect_source.py](inspect_source.py) opens local files read-only. Add xarray and a NetCDF backend such as netCDF4 for the weather probes. The offline tests exercise the selection logic with simulated arrays. They do not exercise an installed NetCDF backend. The tool expects the names and units in the case notes. Unexpected layouts fail rather than being silently reinterpreted.

```sh
python3 analysis/p4/inspect_source.py earth /data/earth-all.bin
python3 analysis/p4/inspect_source.py mars /data/mars-all.bin
python3 analysis/p4/inspect_source.py marine /data/currents.nc
python3 analysis/p4/inspect_source.py era5 /data/temperature.nc
```

Record retrieval UTC, source product and revision, request parameters, file hash, library versions, output and any transformations. For a live forecast preserve issue time separately from valid time. Verify each reported sample independently in the source software. A missing sample may be correct, but confirmation of value parity needs a valid point too. Keep downloaded data and credentials outside Git. Follow the source license before redistributing any values.

## Implications for WD02

1. **Coordinate metadata.** Allow a versioned external coordinate array with type, length, checksum and ordering. The Marine example spells out thousands of nominal coordinates because an explicit axis is inline. Add sample registration before supporting variable resolution on endpoint grids.
2. **Physical references.** Require the time origin, calendar, interval semantics, vertical coordinate kind, positive direction and vector basis in the appropriate profile. Keep them out of the binary envelope.
3. **Storage boundaries.** Native TT and the proposed dense bindings agree on logical shape. Z1 and T1 currently require aligned metadata and a particular mapping. A source in descending latitude order needs an adapter. No direct compatibility with an arbitrary provider archive is claimed.
4. **Composite addressing.** Review [the candidate](composition.md) separately. Keep the scheme registry unchanged until the input probes and a reprojection error test pass.

## Acceptance gate

The coordinate phase is reproducible. Scientific sign-off remains open until both SpaceXR binaries match their manifests, the two weather probes have independently confirmed values and masks, and a derived cube has a recorded error budget. P5 engine timings are outside this review.
