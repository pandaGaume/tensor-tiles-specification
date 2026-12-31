# Tiling schemes

Normative · TT 1.0 WD 01 · Section 7 of the [core specification](core.md)

The order in the descriptor applies to both the index vector and the leading tensor dimensions. A SpaceXR address written as (face, lod, x, y) therefore maps to (face, [lod], [y, x]). This keeps adjacent columns contiguous in memory.

## 7.1 Regular grid

**G1. Root and rank.** For `tt:regular-grid:1`, root shall be 0. The number of indices shall equal the number of axes. The number of levels shall equal the number of groups.

**G2. Range.** Each level shall lie between zero and the corresponding maxLevels entry, inclusive. Each index shall be in [0, K) for its axis. When a group is coarsened by one level, each index in that group becomes floor(index/2). Other indices stay fixed. These rank, range and parent rules also apply to the cube schemes below.

A two-axis grid with one group and one base tile on each axis gives a quadtree. Three axes in one group give an octree. A table with fixed resolution uses maxLevels [0].

## 7.2 Equiangular cube

**Q1. Face and axes.** For `tt:cube-equiangular:1`, axes shall be [y, x] in group 0 with one base tile each. Both shall use unit 1, linear sampling from 0 to 1 and equal interior counts. There shall be one level. The root shall be a face number in the table. The stratified scheme inherits these rules for its horizontal subaddress. G1 vector lengths and G2 ranges apply to the complete address.

| Root | Center C | Increasing x, U | Increasing y, V |
| --- | --- | --- | --- |
| 0 | +X | +Y | −Z |
| 1 | +Y | −X | −Z |
| 2 | −X | −Y | −Z |
| 3 | −Y | +X | −Z |
| 4 | +Z | +Y | +X |
| 5 | −Z | +Y | −X |

**Q2. Forward mapping.** The direction at horizontal coordinates u = x and v = y shall be the unit vector parallel to

```text
C + tan((2u − 1) π/4) U + tan((2v − 1) π/4) V
```

Here x and y denote normalized coordinates, not tile indices. A profile supplies the physical reference surface. For a sphere of radius R, the surface point is R times the direction.

**Q3. Inverse mapping.** For a finite nonzero direction d, the owner shall be the face of the largest absolute component, with ties resolved in X, Y, Z order. The sign selects the face. Compute

```text
u = 0.5 + (2/π) atan((d · U)/(d · C))
v = 0.5 + (2/π) atan((d · V)/(d · C))
index(q) = min(2^L − 1, floor(q 2^L))
```

Apply index to v first and u second. Exact boundary points belong to one face. For instance, (1,1,1) belongs to face 0 at (u,v) = (1,0). At level 2 its index vector is [0,3]. An implementation should clamp tiny roundoff errors at the endpoints.

The frame follows SpaceXR [cube-face.ts](https://github.com/pandaGaume/spacexr-tiling/blob/main/packages/tiles/src/cube/cube-face.ts) and [cube-mapping.ts](https://github.com/pandaGaume/spacexr-tiling/blob/main/packages/tiles/src/cube/cube-mapping.ts). The table and equations above govern this edition.

## 7.3 Stratified cube

**S1. Column address.** For `tt:cube-stratified:1`, axes shall be [z, y, x], groups [1, 0, 0], levels [horizontal, vertical] and indices [z, y, x]. The horizontal subaddress shall satisfy Q1–Q3. The vertical axis may have any positive baseTiles count allowed by the core. It uses J3 and increases with its coordinate.

**S2. Independent refinement.** A horizontal split shall preserve the vertical index and level and create four horizontal children. A vertical split shall preserve the face and both horizontal indices and create two vertical children numbered 2z and 2z + 1. Splits apply only below the corresponding maximum. The two operations shall yield the same address set in either order. For sparse sets these are legal addresses even when some children have no data.

Example: root 4, levels [3,1], indices [1,2,5] has vertical children [2,2,5] and [3,2,5] at levels [3,2]. Its horizontal parent at [2,1] has indices [1,1,2].
