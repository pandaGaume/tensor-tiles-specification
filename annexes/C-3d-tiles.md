# Annex C. Using Tensor Tiles with 3D Tiles

Informative proposal 0.1 · December 31, 2026 · Independent of TT 1.0 WD 01 conformance

A coastal viewer can display the seabed before a current forecast arrives. The scene supplies the mesh and camera-dependent detail. A separate Tensor Tiles provider selects the velocity samples for the requested depth. Losing the forecast should leave the seabed visible. This annex defines a proposed link between those resources and a test for that behavior.

The link changes neither the [TT descriptor](../specification/core.md) nor the [Protobuf message](../schemas/tensor-tile.proto). A standalone TT reader needs no scene, glTF loader or rendering engine. A standalone scene viewer needs no TT decoder. No conversion between formats is implied.

## C.1 Choose a delivery method

| Method | Where the link lives | Behavior without TT support |
| --- | --- | --- |
| Application association | The application supplies the link and its base URI for a scene or selected tile. This also works for read-only scenes. | The original scene is unchanged. |
| 3D Tiles 1.0 or 1.1 | A tile object's `extras`, under the key below. For the root, use `root.extras`. | The ordinary bounding volume, refinement and content remain sufficient. |
| Proposed 3D Tiles 2.0 | The glTF tile node's `extras` under the same key. Use the glTF node itself, outside its `3DTILES_tileset` object. | A viewer supporting the underlying 2.0 features can ignore the link. |
| Candidate glTF extension | A tile node's `extensions` map in a controlled prototype. See C.5. | The optional extension may be ignored. |

Use the key `https://github.com/pandaGaume/tensor-tiles-specification#binding-0.1` in an object-valued extras member. Retain the other members. If extras already holds a scalar or an array, use an application association. Some tools discard extras during export. Check the exported asset or keep the association outside the scene.

The payload applies only to its owner. It does not propagate to children, implicit descendants or external tilesets. For a dataset shared by the whole application, bind it at application scope. A child request never inherits a fixed address from a parent. Do not publish two carriers for one owner. Treat duplicate carriers as a conflict and leave the underlying scene active.

## C.2 Link payload

The [JSON Schema](../schemas/scene-binding.schema.json) describes the candidate payload in all carriers. The binding version evolves separately from the TT revision and the scene format.

```json
{
  "bindingVersion": "0.1",
  "links": [
    {
      "descriptor": "../ocean.json",
      "id": "ocean",
      "revision": "1",
      "fieldIds": [1]
    }
  ]
}
```

This example resolves relative to a document in examples/bindings. It selects the velocity field from the [ocean descriptor](../examples/ocean.json). It does not identify a particular depth, time slice or tile.

| Member | Interpretation |
| --- | --- |
| descriptor | URI reference to a TT descriptor. Resolve it against the containing document URI, including for a GLB or nested external tileset. For an application association, use the explicit association base URI. |
| id, revision | Expected descriptor strings. Compare exactly before requesting tile bytes. Never silently substitute the latest revision. |
| fieldIds | Distinct declared field IDs requested by the consumer. Each stored TT tile still contains all its fields under C4. |
| address | Optional exact TT address. Supply root, levels and indices together. Indices are canonical unsigned decimal strings so a JavaScript reader can retain all 64 bits. Convert to exact integers before checking C3 and scheme bounds. This convention is local to the link. |
| tile | Optional URI reference to the exact binary payload. Requires address. Resolve it against the same base as descriptor. Apply descriptor compression and verify B1–B5, including the embedded address. |

With no address, the application selects the sampling domain and resolution. With no tile URI, an injected provider resolves the selected address using the dataset catalog. There is no implicit URL template. Missing resolution information leaves the field unavailable. A binding supplies no implicit coordinate transform.

## C.3 Runtime boundary

The host owns scene decoding. In SpaceXR the first host is the Babylon.js adapter in spacexr-rendering. The existing 1.x JSON path remains in place. For 2.0, the host reads glTF or GLB, handles extensions and supplies only a neutral link, its owner scope and its document URI. This includes external documents and subtrees. Neither the TT library nor the shared 3D Tiles runtime needs a glTF reader. Another engine can supply the same records.

The following TypeScript sketch illustrates the boundary. An application can use existing resource and cancellation ports. No Babylon types or glTF objects cross it.

```ts
interface IFieldLink {
  readonly descriptor: string
  readonly id: string
  readonly revision: string
  readonly fieldIds: readonly number[]
  readonly address?: {
    readonly root: number
    readonly levels: readonly number[]
    readonly indices: readonly string[]
  }
  readonly tile?: string
}

interface IFieldBinding {
  readonly bindingVersion: "0.1"
  readonly links: readonly IFieldLink[]
}

interface ISceneFieldSource {
  binding(owner: string): {
    readonly documentUri: string
    readonly binding: IFieldBinding
  } | undefined
}
```

The owner is a host-local lookup handle. Never use a transient runtime tile key as a persistent dataset identifier. The application resolves coordinates, checks the frame and units, and calls the TT provider. The provider owns TT decompression, validation, caching and release. A cache key includes the resolved dataset identity, revision and complete address. Keep time slices distinct. If a request becomes stale, discard its result and release its resources.

Apply the host's URI and access policies before fetching anything. An unrecognized binding version, unavailable host hook, inaccessible URI, stale revision, unknown field or invalid address disables the affected association. Report the reason and continue normal scene traversal. No fallback parser, duplicate scene download or synthesized zero field is needed. A scientific operation that requires the missing field must report unavailable data.

## C.4 Spatial compatibility

A scene tile and a TT tile need not share boundaries, orientation or resolution. A 3D Tiles octree index does not identify a face of the equiangular cube. Use physical coordinates to connect the two.

1. Transform the query point from scene coordinates to the dataset's body-fixed frame. Verify body, units, epoch and vertical reference. If a required transform is unavailable, stop the field query.
2. Apply [Q3](../specification/schemes.md) to the body-fixed direction. Select horizontal and vertical levels independently. For a power-sampled depth axis, invert J3 before computing the vertical block.
3. Build the TT address in descriptor order. For an area spanning more than one face, query all intersected faces. A center sample alone cannot represent the footprint.

**Worked example.** In the spherical ocean fixture, the point (6,370,900, 0, 0) m lies 100 m below the reference radius of 6,371,000 m. Face 0 has u = v = 0.5. At horizontal level 3 both indices are 4. With vertical level 2 and exponent 2, the depth block is floor(4 × sqrt(100/200)) = 2. The address is root 0, levels [3,2], indices [2,4,4]. Sparse coverage means this legal address may have no stored data.

A native voxel field can serve as a visual fallback when its spatial support, units and component frame are known. Mapping an irregular depth grid to uniform voxels generally requires resampling. Preserve the TT source and document the interpolation, mask policy and any precision loss. A multidimensional lookup table can remain independent of any spatial voxel grid.

## C.5 Candidate glTF extension

**Prototype only.** `DOTV_tensor_tiles` uses the `DOTV` prefix that [Khronos lists for DotVision](https://github.com/KhronosGroup/glTF/blob/main/extensions/Prefixes.md) ([request #2192](https://github.com/KhronosGroup/glTF/issues/2192)). The registration covers the vendor prefix. The extension itself remains a proposal. Use C.1 application associations or extras for ordinary exchange.

The candidate attaches the C.2 payload to the glTF node representing a tile. The host reads it through its glTF extension mechanism. Declare the candidate once in the document's `extensionsUsed` and omit it from `extensionsRequired`. Preserve all existing declarations, including the required `3DTILES_tileset` extension. Only use this optional form when the scene still works after removing the candidate. A TT-only payload cannot replace a required mesh, glTF external asset, 1.x content URI or voxel resource.

The [prototype fragment](../examples/bindings/candidate.fragment.json) shows the placement. It is an excerpt, not a complete glTF asset. No 1.x extension registration is implied. A future required form would need its own negotiation rules and compatibility tests.

Before publishing the extension, align the payload schema with the target glTF extension schema conventions and demonstrate independent readers using the same fixtures. Compare the supported and unsupported paths on complete assets. Record which loader versions expose node metadata before activation.

## C.6 Interoperability checks

| Test | Expected result |
| --- | --- |
| Strip the optional link and its declaration | The original scene and required extension declarations survive unchanged. |
| Read the same link through all four carriers | The host supplies the same dataset, revision and fields. |
| Change the base URI to a nested external document | Relative references follow that document. |
| Change revision, field ID or one index beyond its range | The field request fails before use. The scene remains available. |
| Resolve the ocean point in C.4 | Obtain [2,4,4] in z, y, x order. |
| Cancel an in-flight field request while changing time | No old sample replaces a newer one. Release the old handle once. |

[Fixture tests](../tests/bindings.py) cover JSON fragments and address calculations. Full scene rendering, cancellation, real loader behavior and glTF conformance need host integration tests.

## References

- [OGC 3D Tiles 1.1](https://docs.ogc.org/cs/22-025r4/22-025r4.html) and the [1.x tile schema](https://github.com/CesiumGS/3d-tiles/blob/main/specification/schema/tile.schema.json).
- [3DTILES_tileset draft used for node placement](https://github.com/CesiumGS/glTF/tree/3519901e86866926ab20b03bf85e936c586257bf/extensions/2.1/Vendor/3DTILES_tileset).
- [Khronos extension policy](https://github.com/KhronosGroup/glTF/blob/main/extensions/README.md) and [vendor prefixes](https://github.com/KhronosGroup/glTF/blob/main/extensions/Prefixes.md).
