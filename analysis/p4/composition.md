# Review sketch | A cube with independent axes

**Status** Experimental, outside WD02. [composite.json](composite.json) is a topology sketch, not a conforming descriptor.

The three cases suggest a limited product of one cube and one regular grid. A pure LUT stays a regular grid. A chronological stack of pressure charts can use the cube for horizontal queries and retain pressure and time as coordinates. Physical altitude is unnecessary for that operation.

## Proposed composition rules

1. Accept exactly one equiangular cube over y and x, and one regular grid over the remaining nonempty axis list. Reject overlap, missing names, nested composites and additional roots. The cube alone supplies the face. The grid's local root is always zero.
2. Descriptor axis order determines index order, tensor layout and halo widths. Component order does not reorder data. Groups are global. Reserve group 0 for both horizontal axes. Keep other groups independent. Apply availableLevels once to complete vectors under M3.
3. Project a request onto each component. Apply Q1–Q3 to the horizontal pair and G1–G2 to the others, using local group numbering after projection. Crossing a face changes horizontal coordinates and potentially a local vector basis. It preserves time, pressure and wavelength indices. Halo rules remain B5.
4. The restricted case [z,y,x] with groups [1,0,0] and levels [horizontal,vertical] reproduces stratified cube addressing when all other constraints match. Existing stratified descriptors keep their token and wire address.
5. The existing root, levels and indices vectors can express this layout. A new scheme identifier and validation rules are still required. Do not pass an unrecognized scheme to a WD02-only reader.

## Example and limits

A body-fixed direction (1,0,1) lies on two faces. Q3 gives face 0, v = 0 and u = 0.5. At horizontal level 3, the owner tile is [0,4]. Attach the noon time block and the single pressure block to get root 0, levels [3,0], indices [12,0,0,4]. The pressure sample is at local index 30. The example is an exact direction test. A geodetic latitude of 45° on an ellipsoid is not generally this geocentric direction.

No cube sample was interpolated in this test. A point on a face edge determines ownership, not a cell-center value. To evaluate the scheme, compare reconstructed values with held-out source samples by latitude band, cube edge, corner and coastline. Publish RMS and maximum errors, missing-mask agreement and velocity-direction error above a stated minimum speed. Keep time and vertical coordinate fixed. Choose tolerances with the solver before acceptance.

**Recommendation.** Keep regular-grid access for source fidelity. Publish cube data as a derived revision with explicit frame, interpolation and provenance. Revisit composition after those measurements. No change to glTF parsing, Cyan Protobuf or the 3D Tiles runtime is needed to run this investigation.
