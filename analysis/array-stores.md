# Does a radiance table need its own format?

Design review · December 31, 2026 · Informative, outside WD01

For a single solver reading a large atmospheric table, start with the array store it already supports. For a scene that overlays seabed geometry and currents, parallel tilesets may suffice. A reason to add Tensor Tiles would be a second consumer that needs to select the same physical samples without knowing how the producer stores them.

## Compare the same job

| Question | Zarr v3 | TileDB | Tensor Tiles WD01 |
| --- | --- | --- | --- |
| Can a client read part of a six-axis table? | Yes. A regular grid addresses chunks by an index tuple. Indexed sharding can pack several chunks into one object. | Yes. A subarray query selects dimension ranges. Dense tile extents affect physical I/O. | Yes, given a provider that maps addresses to resources. WD01 leaves transport open. |
| Can a sample carry several quantities? | A group can hold aligned arrays with shared dimension names. | Cells can hold multiple typed attributes. | Each field has a type and value shape. C4 puts every field in each stored tile. A request for one field may still transfer all of them. |
| Can resolution vary by axis? | The separate multiscales convention describes levels with per-axis scale and translation. | Applications can organize arrays by resolution. SOMA provides a multiscale image model. | A group level doubles the tile count on every axis in the group. The resulting product of levels can be costly. |
| What does sparse mean? | Absent chunks use the array's fill semantics. | Sparse arrays store individual occupied cells. | Absent blocks mean missing samples. A partially occupied block still has a dense tensor and may carry a mask. |
| What does a second reader need? | Agreement on coordinates, array paths and level conventions. | An array schema, query interface and conventions for physical coordinates and levels. | The descriptor, a provider and a profile for scientific meaning. Annex B still contains candidate profiles. |

The reusable part of WD01 is a particular combination of sampling rules, group levels, cube conventions and field shapes. These can be represented in other systems. Demonstrating that an independent reader needs less custom code would be stronger evidence than counting supported dimensions.

## Reproducible size and access model

Run `python3 analysis/lut_layout.py`. This calculation uses a hypothetical dense FP32 radiance field. It allocates no full array and runs no storage engine. All units are binary. There are no halos, masks, compression, metadata, network costs or interpolation margins.

| Axis in storage order | Samples |
| --- | ---: |
| Height | 128 |
| Solar zenith cosine | 256 |
| View zenith cosine | 128 |
| Relative azimuth | 64 |
| Wavelength | 32 |
| Optical depth | 16 |

The product is 137,438,953,472 samples, or 512 GiB. Putting three axes in a spatial volume and enumerating the rest gives 32,768 parameter combinations. That count assumes a particular encoding. It imposes no minimum number of 3D Tiles datasets.

### What changes the read size?

Compare two block shapes of 256 KiB each. A is [8,8,8,8,8,2]. B is [16,1,16,16,16,1]. Each query starts at zero on every axis. Repeat the query one solar sample later with all first-query blocks still cached. Count full logical blocks for one field.

| Query shape | Layout | First read | Additional read after shift |
| --- | --- | ---: | ---: |
| B, one solar angle and one optical depth | A | 4 MiB | 0 |
| B | B | 256 KiB | 256 KiB |
| A, a local neighborhood | A | 256 KiB | 256 KiB |
| A | B | 4 MiB | 512 KiB |

The 16-fold cold-read difference reverses when the workload changes. The same geometry applies to a dense TileDB attribute, Zarr chunks and TT blocks under these assumptions. Physical requests, compressed bytes and latency require measurements. A model that counts blocks cannot rank the engines.

### What does independent refinement cost?

Use block A throughout. Under WD01 C3, axis i has baseTiles[i] × 2^level[group[i]] blocks. Under C4 a dense set covers every legal address. Sum the product of those counts over the legal level vectors.

| Publication policy | Level vectors | Blocks | Raw field bytes if materialized |
| --- | ---: | ---: | ---: |
| Finest grid only | 1 | 2,097,152 | 512 GiB |
| Six independent groups with maxima [4,5,4,3,2,3], one base block per axis | 7,200 | 95,355,225 | 22.73 TiB |
| Three angular axes refined together, other axes fixed | 4 | 2,396,160 | 585 GiB |

For the last row use baseTiles [16,4,2,1,4,8], groups [0,1,1,1,0,0] and maxLevels [0,3]. Each coarser angular grid has one eighth as many values. The same finest grid appears in all rows. These totals describe fully materialized logical data. Providers may generate blocks on demand. A sparse missing tile cannot stand in for an unpublished resolution because C4 assigns it a different meaning.

## Recommendation for the next review

1. Keep WD01 frozen. For the first atmospheric test, compare the finest grid with the four angular levels. Confirm angular errors against the reference solver, especially near the solar disk. Explicit sampling under J3 currently requires a fixed level.
2. Prototype a mapping after the 3D Tiles port. For each published root and level vector, map one field to a Zarr array or TileDB attribute. Preserve units, group ordering, value shape, validity and revision. Start with tile-aligned chunks and no halos. Keep coordinates and masks explicit. A raw Zarr chunk or a TileDB query result does not by itself satisfy TT B1–B5.
3. Test two delivery paths on identical traces. Compare direct array reads with a provider that emits TT envelopes on demand. Record stored bytes, bytes fetched, request counts, CPU conversion time, peak memory, GPU upload time and p95 time to first usable sample. Separate cold and warm runs. Check equal sample locations, masks and decoded values before comparing time.
4. For a future draft, consider an explicit list of published level vectors and a provider discovery convention. Define how a client distinguishes unavailable resolution, missing data and failed retrieval. A descriptor-only conformance claim would also require a specification change. WD01 currently requires binary for a complete exchange.
5. If a Zarr convention plus the optional scene link meets the same interoperability tests, prefer that path for Zarr-native clients. Keep the binary envelope where it demonstrably helps independent or constrained consumers. Do not require a second permanent copy of the archive.

## Primary references

- [Zarr v3 core](https://zarr-specs.readthedocs.io/en/latest/v3/core/), [indexed sharding](https://zarr-specs.readthedocs.io/en/latest/v3/codecs/sharding-indexed/index.html) and the separate [multiscales convention](https://github.com/zarr-conventions/multiscales).
- TileDB [array data model](https://documentation.cloud.tiledb.com/academy/structure/arrays/foundation/array-data-model/), [tiling and data layout](https://documentation.cloud.tiledb.com/academy/structure/arrays/tutorials/performance/tiling-and-data-layout/) and [SOMA spatial data](https://documentation.cloud.tiledb.com/academy/structure/life-sciences/single-cell/spatial/tutorials/data-access/index.html).
- [TT core](../specification/core.md), [tiling schemes](../specification/schemes.md) and [family proposals](../annexes/B-families.md).
