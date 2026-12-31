# Part 1. Abstract model

This proposal retains the mathematics of [WD01 C1–C3 and J2–J4](../../specification/core.md) and its [grid, cube and stratified cube schemes](../../specification/schemes.md). The following rules supersede C4 for WD02. They apply equally to a stored or computed field.

## M1. Logical identity

The pair (id, revision) shall identify immutable field definitions, sample locations, published resolutions, validity and valid values. A logical address consists of that pair, root, levels and indices. A service endpoint, object key or physical chunk number has no place in this identity. A new mirror may serve an existing revision if it preserves those properties.

## M2. Samples and values

For axis i in group g, level vector L and tile index q, define

```text
K[i] = baseTiles[i] × 2^L[g]
N[i] = K[i] × tileShape[i]
start[i] = q[i] × tileShape[i]
stop[i] = start[i] + tileShape[i]
t[i] = (start[i] + local[i] + 0.5) / N[i]
```

The interior shall cover [start, stop) in global sample indices. Apply the axis sampling function to t, or use the global index for an explicit coordinate vector. A value's component dimensions follow the domain dimensions. They never add indices to the address. The WD01 numeric IDs name scalar types without requiring ONNX software. Scale and offset apply once, after validity checks. Invalid payload bytes have no scientific meaning.

## M3. Published resolutions

An optional availableLevels list shall contain distinct, complete level vectors. Its scope is the whole revision across all roots and fields. Each component lies in [0, maxLevels[g]]. The list is nonempty and unordered. When omitted, all combinations are published. A maximum is an upper bound, not a promise that its component appears with every other maximum.

Geometric parents and children still exist mathematically. They need not be published. A split under S2 defines potential addresses only. The client shall check membership before fetching. No implicit nearest-level substitution is permitted. An application may issue a second request under a documented error policy. Incomparable vectors have no default ordering.

For example, the [radiance fixture](examples/radiance.json) publishes [0,0], [0,1], [1,1] and [1,2]. The horizontal axis of this level table is angular refinement. Its other group controls height.

| Height level | Angle 0 | Angle 1 | Angle 2 |
| --- | --- | --- | --- |
| 0 | Published | Published | Unpublished |
| 1 | Unpublished | Published | Published |

At [1,2], lowering height alone yields [0,2]. A client cannot assume this coarser combination is available. The [1,1] combination is available and reduces angular detail instead.

## M4. Coverage and validity

Dense coverage shall provide every legal address at published levels. Sparse coverage permits whole missing blocks at those levels. A present block defines every declared field. A provider may project requested fields if the binding supports projection. A missing block makes all its samples unavailable. A present block with all samples masked remains present.

Validity attaches to a whole scalar or tensor value at a sample. A mask excludes the component dimensions. All valid floating-point components shall be finite. Halo widths are per side and follow WD01 B5 at the same resolution. A backend may assemble halos on demand. The initial array mappings below are limited to zero halo.

## M5. Observable outcomes

A provider shall distinguish these outcomes, regardless of API or transport. Evaluate in table order. Resolve a descriptor first. A failure to obtain it is a retrieval error.

| Outcome | Condition |
| --- | --- |
| INVALID_ADDRESS | Wrong identity, root, field, rank, level bounds or index range |
| LEVEL_UNPUBLISHED | Structurally valid request outside the published set |
| MISSING_TILE | Authoritative sparse inventory confirms absence at a published level |
| ERROR | Retrieval failed, evidence is insufficient, payload is corrupt or a promised dense block is absent |
| OK | Requested block returned with its validity information |

A cache shall keep these outcomes distinct. A timeout cannot establish absence. A valid zero never signals a missing measurement.
