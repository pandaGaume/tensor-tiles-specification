# Part 2. Descriptor and delivery bindings

## D1. Logical descriptor

Use the [WD01 JSON descriptor](../../specification/core.md#6-json-descriptor) with three changes. The specification token shall be `tt/1.0-wd02-proposal`. The top-level compression property is removed. The optional availableLevels array follows M3. All other applicable JSON constraints remain, including the fixed resolution of explicitly sampled axes. The [delta schema](schemas/descriptor-delta.json) checks the changed properties only. A validator must also check inherited requirements and the selected scheme.

## D2. Discovery

An application may supply a single binding directly or provide a [catalog](examples/catalog.json). The catalog shall follow the [catalog schema](schemas/catalog.json) and name one descriptor URI, its id and revision and a nonempty array of bindings. Resolve relative URI references against the catalog document. Verify the descriptor identity before use. Each binding has a unique name, a kind and a URI template. A client chooses a supported kind explicitly. Report an unsupported binding if none is usable.

The template tokens {root}, {levels}, {indices} and {field} expand to the root, level vector, index vector and numeric field ID respectively. Use decimal integers without leading zeros and join vector components with a hyphen. Native requires {indices} and forbids {field}. Zarr requires {field} and forbids {indices}. TileDB forbids both. Always include root and levels. Reject unknown tokens. Treat the catalog as deployment metadata. Changing a location does not authorize changing its data. A deployment can also use its own resolver for a preexisting archive.

## N1. Native TT exchange

Use the unchanged [TensorTile schema](../../schemas/tensor-tile.proto) with envelope version 1. WD01 B1–B5 apply with compression obtained from the binding, either none or zstd. The envelope contains all fields. A native serializer cannot send a projected subset under the same descriptor. The provider may assemble messages on request. [SpaceXR uses Cyan Protobuf](../../integrations/cyan-protobuf/README.md) for both directions.

## Z1. Zarr v3 mapping

The initial mapping supports dense, zero-halo FLOAT fields. Each root, published level vector and field resolves to a [Zarr v3](https://zarr-specs.readthedocs.io/en/latest/v3/core/) array. Its shape shall be N followed by valueShape. Use float32. Domain dimension names shall match the descriptor in order. Append component dimensions in declared order. Read the M2 half-open interval on each domain axis and all components. Allow any conforming chunk layout and codecs. Only an aligned layout permits a simple correspondence between one TT interior and one chunk.

The binding's validity mode shall be all-valid or mask. For mask, append `.valid` to the array path to obtain a Boolean array of shape N. Missing physical chunks follow Zarr fill semantics. Never infer TT absence from a fill value. A publication using all-valid must guarantee that every logical sample is valid.

## T1. TileDB mapping

The initial mapping supports dense, zero-halo FLOAT fields. Each root and published level vector resolves to one [TileDB dense array](https://documentation.cloud.tiledb.com/academy/structure/arrays/foundation/array-data-model/). Use int64 dimensions named and ordered like the descriptor, with zero-based inclusive domains [0,N[i]−1]. Reject domains beyond the signed range. Select inclusive [start,stop−1] on each axis. Return cells in row-major order.

An attribute named f followed by the field ID shall hold FLOAT32 cells with a fixed component count equal to the product of valueShape, or one for a scalar. Flatten components last index fastest. For validity mode mask use a separate UINT8 attribute named v followed by the field ID, with 0 invalid and 1 valid. All-valid has the same guarantee as Z1. Pin an immutable array snapshot for the declared revision. A changing latest view cannot guarantee M1.

## Worked crosswalk

Use the [descriptor](examples/radiance.json), [catalog](examples/catalog.json) and [request](examples/request.json). These are illustrative paths with no backing archive. The selector is field 1, root 0, levels [1,2], indices [1,2,1]. Domain shape is [16,64,64]. The result has shape [8,16,16,3].

| Binding | Resource relative to the catalog | Selection |
| --- | --- | --- |
| Native | native/0/1-2/1-2-1.ttile | Field 1, 24,576 bytes of FP32 values before framing |
| Zarr | zarr/0/1-2/f1 | [8:16,32:48,16:32,:] |
| TileDB | tiledb/0/1-2 | Attribute f1 over [8,15] × [32,47] × [16,31] |

Check the same address, coordinates, units, validity, value shape and exact valid component values before claiming equivalent delivery. Reordering axes, changing precision or resampling requires explicit handling. A lossy conversion that changes valid values needs a new revision. Direct array access avoids mandatory re-encoding. Existing archives that differ from these conventions need a provider mapping before claiming Z1 or T1.
