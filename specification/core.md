# Tensor Tiles 1.0 | Core specification

TT 1.0 WD 01 · December 31, 2026 · Working draft

## 1. Scope

This document defines how to exchange a partitioned, sampled field. It covers the information a reader needs to locate a sample, recover its value and determine whether that value is valid. A tile set consists of a descriptor and the tiles it identifies. A tile has meaning within a particular revision of that set.

A producer can store tiles in files, object storage or a database. This document leaves transport, cache policy, interpolation, generation of coarser levels and GPU memory layout to the application. Annex B describes where a community may need additional rules.

## 2. Conformance

The target of conformance is a tile set at one revision. A claim identifies the set, revision, draft edition and applicable classes. Each row defines one requirements class and its matching conformance class. All requirements in the row and its dependencies apply. Passing a sample of tiles establishes a result only for that sample.

| Class key | Requirements | Depends on |
| --- | --- | --- |
| core | C1–C4 | None |
| json | J1–J5 | core |
| binary | B1–B5 | core |
| grid | G1–G2 | core |
| cube | Q1–Q3 | core |
| stratified | S1–S2 | cube |

A complete exchange claim requires core, json, binary and the class selected by the scheme. The stratified class includes the horizontal rules of cube. [Annex A](../annexes/A-tests.md) specifies how to assess each requirement.

The identifier base is `https://github.com/pandaGaume/tensor-tiles-specification#tt-1.0-wd01/`. Append `req/{key}` for a requirements class, `conf/{key}` for a conformance class, `req/{key}/{code}` for a requirement and `test/{key}/{code}` for its test. Codes are case sensitive. For example, `req/binary/B3` identifies the payload length rule.

## 3. Normative references

- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259), JSON syntax and UTF-8 interchange.
- [Protocol Buffers encoding](https://protobuf.dev/programming-guides/encoding/), wire types and field encoding, as used by the [TT schema](../schemas/tensor-tile.proto).
- [ONNX 1.17.0, onnx/onnx.proto](https://github.com/onnx/onnx/blob/v1.17.0/onnx/onnx.proto), TensorProto and TensorProto.DataType. This draft uses the subset in Section 8.
- [RFC 8878](https://www.rfc-editor.org/rfc/rfc8878), when the descriptor specifies Zstandard.

## 4. Terms and notation

“Shall” states a requirement. “May” grants permission. Examples and notes are informative. Array indices start at zero. Products over empty arrays equal one.

| Term | Meaning |
| --- | --- |
| Domain axis | One ordered coordinate along which samples can be located. |
| Value shape | Dimensions of the value at one sample. A scalar has shape `[]`. |
| Root | One independently indexed region, such as a cube face. |
| Level group | Axes whose tile counts double together at each refinement. |
| Interior | Samples owned by a tile. |
| Halo | Additional samples stored outside the interior for neighborhood operations. |
| Field | A named quantity with a fixed type and value shape throughout a revision. |
| Profile | Published constraints that give fields and coordinates a shared application meaning. |

## 5. Sampled fields

**C1. Identity.** The pair (id, revision) shall identify one immutable descriptor and mapping from addresses to tiles. Within a revision, each address shall resolve to at most one tile. Changing a published sample, mask, grid or field definition requires a new revision.

**C2. Domain and values.** A set shall have at least one domain axis and one field. Fields share the same sample locations. For n domain axes and a value of rank m, each data tensor shall have rank n + m. Domain dimensions precede value dimensions.

For example, a three-component velocity at each point of a volume has value shape [3]. When a client needs to fetch one wavelength independently, the producer can make wavelength a domain axis. When a client always consumes a spectrum as a unit, the producer can use a vector value.

**C3. Address.** An address shall consist of a root, a level vector and an index vector in descriptor axis order. The [scheme](schemes.md) determines the valid ranges. Each axis i belongs to exactly one group g through its group property. For level vector L, define

```text
K[i] = baseTiles[i] * 2^L[g]       tile count
N[i] = K[i] * tileShape[i]        sample count
j[i] = indices[i] * tileShape[i] + local[i]
```

An interior sample has 0 ≤ local[i] < tileShape[i]. Its normalized coordinate is (j[i] + 0.5) / N[i]. An interior tile covers the half-open interval [index/K, (index+1)/K). The last tile also includes the outer endpoint for coordinate lookup. Samples lie at cell centers.

**C4. Coverage.** In dense mode every legal address shall have a tile. In sparse mode an absent tile shall mean that every sample in its interior is missing. A retrieval error leaves availability unknown. A stored tile shall contain each declared field exactly once. Edge tiles retain their full shape. Producers shall mask padded samples outside the measured region. A missing sample never implies a numerical zero.

## 6. JSON descriptor

**J1. Document.** The descriptor shall be a UTF-8 JSON object with unique member names in every object. The following tables define required members unless marked optional. Names and tokens are case sensitive. Unlisted members are prohibited outside extensions. All numbers shall be finite. Integer properties shall be exact integers.

| Member | Required content |
| --- | --- |
| specification | String `tt/1.0-wd01` |
| id, revision | Nonempty strings |
| scheme | One scheme token from Section 7 |
| axes | Array of axis objects in address and tensor order |
| maxLevels | Nonempty array of integers from 0 through 63, one per group |
| tileShape | Positive integers, one per axis, in samples |
| halo | Nonnegative integers, one per axis, applied on both sides |
| fields | Array of field objects |
| coverage | `dense` or `sparse` |
| compression | `none` or `zstd` |
| profiles | Optional array of distinct nonempty profile identifiers |
| extensions | Optional object keyed by absolute URIs |

**J2. Axes.** Each axis shall have a unique nonempty string name, a nonempty string unit, an integer group in [0, length(maxLevels)), a positive integer baseTiles and a sampling object. Every group shall be used. Unit `1` denotes a dimensionless quantity. Counts and products expressed in JSON shall stay within 2^53 − 1. Derived tile counts may reach 2^64. Implementations need exact integer arithmetic for large addresses.

**J3. Sampling.** The sampling object shall use one of the following forms. Let t be the normalized cell center from C3. Only the listed properties apply.

| kind | Other members | Coordinate |
| --- | --- | --- |
| linear | min, max | min + (max − min) t |
| power | min, max, exponent | min + (max − min) t^exponent |
| explicit | values | values[j] |

Bounds shall be numbers with min < max. The exponent shall be positive. Explicit coordinates shall be strictly increasing finite numbers, one per sample of the whole axis. Their group shall have maximum level zero. For vertical refinement on a power axis the formula applies to the whole column. Restarting it in each tile would shift the sample locations.

**J4. Fields.** Each field shall have a unique integer id in [1, 2^32 − 1], a unique nonempty string name, a nonempty string unit, a numeric dataType from Section 8 and an array valueShape of positive integers, which may be empty. Optional numeric scale and offset default to 1 and 0. A nonzero scale and an offset may be specified only for integer types other than BOOL. The decoded value is stored value × scale + offset, component by component.

**J5. Extensions.** A descriptor shall remain decodable when a reader ignores profiles and extensions. An extension shall not change the meaning of any core member. A claim about application semantics requires separate assessment against the named profile. An unknown profile leaves those semantics unverified.

## 7. Scheme selection

The tokens `tt:regular-grid:1`, `tt:cube-equiangular:1` and `tt:cube-stratified:1` select grid, cube and stratified respectively. [Tiling schemes](schemes.md) defines each class. The token describes geometry independently of the field names.

## 8. Binary representation

**B1. Envelope.** Each tile shall contain one serialized TensorTile message with version 1 and a present address. The message has no length prefix. Compression none stores its bytes directly. Compression zstd stores one complete Zstandard frame without a dictionary or trailing bytes. The uncompressed message shall be smaller than 2^31 bytes. File extension `.ttile` is recommended.

**B2. Binding.** The decoded address shall match the requested address. A root omitted under proto3 defaults to zero. A zero level or index still occupies an element in its repeated vector. Each TensorField shall carry the declared id and one data tensor with matching data_type. Message field numbers and wire types are fixed by the schema. Producers shall use only the defined fields and shall avoid duplicate singular fields.

**B3. Storage.** A data tensor shall contain only dims, data_type and raw_data. Dimensions shall equal (tileShape + 2 × halo) followed by valueShape. Samples use contiguous row-major order, last index fastest. raw_data shall contain exactly the product of the dimensions times the element width in bytes. Use ONNX little-endian numeric encodings. BOOL permits bytes 00 and 01 only.

| Bytes | ONNX identifiers |
| --- | --- |
| 1 | UINT8 2, INT8 3, BOOL 9 |
| 2 | UINT16 4, INT16 5, FLOAT16 10, BFLOAT16 16 |
| 4 | FLOAT 1, INT32 6, UINT32 12 |
| 8 | INT64 7, DOUBLE 11, UINT64 13 |

**B4. Validity.** An optional mask shall use the same storage rules with BOOL and the domain dimensions including halos, without value dimensions. One true bit expressed as byte 01 marks the entire sample valid. An absent mask means all samples are valid. Valid floating-point values shall be finite. Readers disregard invalid elements before applying scale or offset.

**B5. Halos.** The interior starts at stored index halo on each axis. A halo that coincides with a sample on the same root and level shall reproduce its validity and, when valid, its stored component bytes. A halo outside the root or over an absent tile shall be invalid. A cross-face filter may obtain samples at runtime using the direction mapping in Section 7. This edition leaves resampling across faces to the application.

## 9. Implementation notes and references

Check all sizes before allocating storage. A decoder can bound output while decompressing and reject impossible dimension products before multiplying them in a fixed-width integer. A cache key needs the revision as well as the address. Protocol Buffers permits equivalent encodings, so byte-for-byte comparison of entire messages is unsuitable as an interoperability test.

The organization follows [OGC 08-131r3, The Specification Model](https://docs.ogc.org/pol/08-131r3.pdf). [OGC 17-083r4, Two Dimensional Tile Matrix Set and Tile Set Metadata](https://docs.ogc.org/doi/17-083r4) provides related terminology for 2D tiling. This draft defines its own N-dimensional address. An adapter would need to state the CRS, matrix dimensions, origin and axis ordering before claiming a mapping to an OGC tile matrix set.

For an optional association between an external scene and a TT field, see [Annex C](../annexes/C-3d-tiles.md). The host reads scene documents and supplies neutral references. The association adds no core requirement and does not change J5.
