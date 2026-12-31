# Annex A. Abstract test suite

Normative · TT 1.0 WD 01

## A.1 Procedure

Identify the revision and the claimed classes under [Section 2](../specification/core.md). Obtain the descriptor, an inventory of available addresses, the tile bytes and any earlier publication of that revision. Use the same class key and code as the requirement to form each test identifier. A row passes when all stated conditions hold for every applicable item. Record the first failing address and the observed and expected values. Record unavailable evidence as indeterminate. Only a pass on every required row supports a claim.

For an implementation check, work on a copy. Apply each negative example separately and confirm the validator reports the violated condition. A negative example never changes the published data. Compare computed normalized coordinates to within 10⁻¹² in double precision. Compare integer indices exactly.

## A.2 Core and JSON

| Code | Procedure and pass condition |
| --- | --- |
| C1 | Group inventory entries by revision and address. Verify uniqueness. Compare any previous publication of the same revision for changes in descriptor or decoded content. |
| C2 | Enumerate axes and fields. Verify both lists are nonempty. For each data tensor compare rank with axis count plus valueShape length. |
| C3 | Recompute K, N and j. Check local sample 0 and the last sample on each axis. With two tiles of two cells the centers shall be 0.125, 0.375, 0.625 and 0.875. |
| C4 | Compare the inventory with all legal addresses at every level combination. Check dense completeness or sparse missing semantics, field multiplicity and padding masks. Removing a dense tile fails. |
| J1 | Parse the original UTF-8 bytes with duplicate-key detection. Check all properties, tokens, integer constraints and array lengths against Section 6. A second revision key fails. |
| J2 | Check axis names, units, group coverage, base counts and numeric limits. A skipped group or repeated axis name fails. |
| J3 | Check sampling members and evaluate every center. A power axis [0,16] with four cells and exponent 2 yields 0.25, 2.25, 6.25 and 12.25. Duplicate explicit values fail. |
| J4 | Check field identifiers, names, units, type codes, value dimensions and quantization. For INT16 with scale 0.5 and offset 10, stored −4 yields 8. Zero scale fails. |
| J5 | Remove profiles and extensions. Core addresses, shapes and decoded values shall remain identical. Check the original extension keys and profile list. |

## A.3 Binary

| Code | Procedure and pass condition |
| --- | --- |
| B1 | Unwrap the declared compression and inspect the wire stream. Check the frame count, length limit, version and address presence. Version 2 fails. |
| B2 | Compare the embedded and requested addresses, field ids and type codes. Inspect tags before merging singular fields. Dropping a zero index fails. |
| B3 | Compute each dimension and byte count independently. Check the permitted TensorProto members, element order and numeric representation. Truncate raw_data by one byte and require failure. |
| B4 | Compare mask type and shape with domain dimensions. Check every mask byte and valid float. A mask byte 02 fails. A masked NaN is allowed. |
| B5 | For every halo sample compute j, locate its owner at the same levels and compare validity and valid component bytes. A valid halo beyond a root fails. |

## A.4 Schemes

| Code | Procedure and pass condition |
| --- | --- |
| G1 | Compare vector lengths with axis and group counts. Root 1 fails on a regular grid. |
| G2 | Check every vector against its level and index bounds. Recompute parents for each refinable group. Index K fails. |
| Q1 | Check the horizontal descriptor, root, vector lengths and bounds. Root 6 and unequal horizontal counts fail. |
| Q2 | Evaluate each face center and compare with C. At u = 0.75, v = 0.5 the direction shall be cos(π/8) C + sin(π/8) U. |
| Q3 | Map the 12 signed edge midpoints and 8 signed corners to faces using the tie rule. Check (1,1,1) at level 2 against root 0 and [0,3]. Reject a zero direction. |
| S1 | Check groups, levels, horizontal rules and vertical bounds. With one base block and vertical level 1, z = 2 fails. |
| S2 | Enumerate both split orders from each eligible address. The eight distinct child addresses shall agree. Check the worked example in Section 7.3. |

## A.5 Exchange fixture

[grid.json](../examples/grid.json) and [grid.hex](../examples/grid.hex) describe one uncompressed tile. Decode the hexadecimal pairs as bytes. The address is (0, [0], [0,0]). Field 1 contains FLOAT samples [1,2] in row zero and [3,4] in row one. Its 16 payload bytes start with 00 00 80 3f. A different legal serialization of the same message passes.
