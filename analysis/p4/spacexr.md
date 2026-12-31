# SpaceXR | What the atmosphere shader reads

## Source record

The reference is [spacexr-rendering at c107cf0](https://github.com/pandaGaume/spacexr-rendering/tree/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric) on atmospheric-gpu-shadows. These results describe that checkout. Check other solver revisions before generalizing the number of bands.

| Body | Publication | Top (m) | Unpacked bytes | Published stellar elevations |
| --- | --- | ---: | ---: | --- |
| Earth | [0a4ea4408cae](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/docs/air-tables/earth-0a4ea4408cae.json) | 84,852 | 101,961,196 | 45 from −10° to 78° |
| Mars | [6533a2677813](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/docs/air-tables/mars-6533a2677813.json) | 130,000 | 103,435,744 | 45 from −10° to 78° |

[Manifest extracts](manifests.json) retain the published hashes and [viewer URLs](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/examples/celestial-viewer/src/atmospheres.json). The selected files have no ridge cases. The separate Earth ridge products need additional coordinates.

## A reproducible LUT

The [producer](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/scripts/air-tables.py) evaluates the inverse lookup from cosine to a fractional source angle index on 2,049 points. For index i the cosine is i/1024 − 1. The stored value comes from interpolating the solver's cosine vector. Reconstructing the coordinates does not reconstruct these values.

A linear center-sampled axis over [−1,1] would start at −1 + 1/2049. The descriptors use explicit coordinates. With 683 samples per block, −1, 0 and +1 map to (block, local) pairs (0,0), (1,341) and (2,682). Do not merge two bodies just because they share these coordinates.

## Decode and inspect

1. Obtain the revision-specific file. Remove HTTP gzip once if the client did not. If the first four bytes are ARP1, use the existing [unpackAir](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/src/air-pack.ts). The [publisher](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/scripts/publish-air.mjs) hashes unpacked bytes.
2. Run the [local probe](README.md#verify-the-production-sources). It checks length, SHA-256, body, top, solar count, angle layout and monotonicity. The first little-endian uint32 gives the padded JSON length. Offsets in places are relative to the byte after that JSON.
3. Compare the angle values at the three probe indices with the source table. Record actual shapes, suns, wavelengths and scales from the header. Do not interpolate stellar elevations from the manifest extrema alone.

## Other tables

The [consumer](https://github.com/pandaGaume/spacexr-rendering/blob/c107cf05a9d7b880cd14a26e0e37d84864ea311e/packages/babylon-atmospheric/src/air-tables.ts) reads several distinct fields. A single shared sample grid under C2 would lose their different domains.

| Array | Interpretation and conversion risk |
| --- | --- |
| star | The shader packs bands in groups of four. Height samples follow top × (row/(rows−1))² including endpoints. Columns interpolate between low and high in sine space. The lightAt path uses exp(stored/scales.star). A scalar linear scale cannot describe this transform. |
| sky | The producer folds solar entries and heights into rows and packs 25 coefficients with eight bands on this revision. Preserve coefficient order and band order. A basis convention must accompany the numbers. |
| againA, againB | The producer splits packed bands and folds dimensions. Read shapes and ridge cases before reconstructing the sample domain. |
| angle | A fixed FP32 index lookup. Its input cosine is dimensionless. Its output is neither an angle in degrees nor radiance. |

For a future conversion, publish separate descriptors for grids that differ and link them through a revision manifest. Preserve packed or decoded semantics explicitly. Compare decoded direct and sky contributions before tone mapping at the horizon, zenith and endpoints. The earlier 512 GiB example was a sizing exercise, not the measured size of these files.
