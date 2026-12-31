# DOTV_tensor_tiles

**Status** Experimental vendor extension, draft 0.1 · December 31, 2026  
**Vendor** DotVision · [Registered prefix DOTV](https://github.com/KhronosGroup/glTF/issues/2192)  
**Applies to** glTF nodes · Optional use only

A glTF node can point to samples in a Tensor Tiles dataset. A viewer can draw a seabed mesh while a separate application reads the currents above it. The mesh remains usable if the application has no Tensor Tiles provider.

DotVision maintains this proposal independently of the [Tensor Tiles core](../../specification/core.md). A TT implementation can conform to the core without implementing this extension. The registered prefix identifies the vendor. The draft carries no Khronos or OGC endorsement.

## 1. Dependencies and scope

This draft targets [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) and the [TT 1.0 WD 01 exchange format](../../specification/core.md). Section 5 describes a separate experimental use with the proposed glTF 2.1 representation of 3D Tiles 2.0. Ordinary glTF files need no 3D Tiles extension.

Extension version 0.1 uses scene binding version 0.1. The binding version selects the link syntax. The revision string selects a specific publication of the dataset. Neither changes the TT binary version.

## 2. Placement and fallback

The following rules apply to assets claiming this draft. MUST and SHOULD have the meanings defined in [BCP 14](https://www.rfc-editor.org/info/bcp14).

- **D1.** A producer MUST place the payload at `nodes[i].extensions.DOTV_tensor_tiles`. It applies to that node alone. Children, mesh instances on other nodes and external documents do not inherit it.
- **D2.** A producer MUST list `DOTV_tensor_tiles` exactly once in the document's `extensionsUsed` and MUST omit it from `extensionsRequired`. Preserve the declarations required by the base asset. The scene MUST remain usable if a loader ignores this extension.
- **D3.** A producer MUST NOT attach a second copy of the same binding through the [Annex C extras key](../../annexes/C-3d-tiles.md) on that node. If the two carriers conflict, the host MUST disable the association and report the conflict.

For example, the following node requests one field. The mesh is independent of that field.

```json
{
  "mesh": 0,
  "extensions": {
    "DOTV_tensor_tiles": {
      "bindingVersion": "0.1",
      "links": [
        {
          "descriptor": "ocean.json",
          "id": "ocean",
          "revision": "1",
          "fieldIds": [1]
        }
      ]
    }
  }
}
```

## 3. Payload

**D4.** Each payload MUST validate against the [node extension schema](schema/node.DOTV_tensor_tiles.schema.json). It references the [shared link schema](../../schemas/scene-binding.schema.json) by relative URI. Resolve the schema reference against the schema file. Resolve dataset references against the containing asset. The schemas use JSON Schema 2020-12.

| Property | Meaning |
| --- | --- |
| bindingVersion | Required string `0.1`. |
| links | One or more independent field requests. |
| links[].descriptor | URI reference to the TT descriptor. |
| links[].id, revision | Exact strings from the descriptor. |
| links[].fieldIds | Distinct field IDs selected for consumption. The stored tile still carries all fields. |
| links[].address | Optional fixed root, levels and indices in descriptor order. Express each index as a canonical unsigned decimal string. |
| links[].tile | Optional URI reference to a binary tile. Requires a fixed address. |

**D5.** Before requesting a tile, the provider MUST verify dataset identity, revision and field membership. For a fixed address, check exact unsigned 64-bit index values, group counts, rank and scheme bounds under TT C3. Reject an index above 18446744073709551615 even when its decimal string satisfies the schema. Without an address the application supplies the sampling query. Without a tile URI the provider resolves addresses through its catalog. No filename convention is implied.

**D6.** Resolve both URI references against the owning document URI, including a nested GLB. The host MUST enforce its resource access policy. A relative URI without a usable base leaves that link unavailable. The TT provider MUST verify the binary payload and embedded address against TT B1–B5 before exposing samples.

## 4. Host behavior

**D7.** An unsupported version, unavailable resource or invalid link MUST leave the base scene usable. A consumer MUST report the affected field as unavailable. Never substitute zero or a newer forecast. Process independent valid links where possible.

In SpaceXR, the Babylon.js host adapter handles glTF and GLB loading. It passes the owner, document URI and neutral binding to the application. The TT provider handles numerical data. The shared traversal code needs no glTF parser. Hosts can implement the [same interface](../../annexes/C-3d-tiles.md#c3-runtime-boundary) with other engines.

The link identifies data. It supplies no transform, interpolation rule or material binding. The application reconciles the scene frame with dataset coordinates before performing a spatial query. A fixed address can also point to a lookup table with no geographic coordinates.

## 5. 3D Tiles integration

In the [pinned 2.0 draft](https://github.com/CesiumGS/glTF/tree/3519901e86866926ab20b03bf85e936c586257bf/extensions/2.1/Vendor/3DTILES_tileset), put the optional extension beside `3DTILES_tileset` on a tile node. Keep `3DTILES_tileset` in both declaration lists. The [placement fragment](examples/tileset.fragment.json) omits scene geometry and other required structure. It is not a complete tileset.

For 3D Tiles 1.x, use an application association or tile extras as described in [Annex C](../../annexes/C-3d-tiles.md). A glTF content asset can independently carry this extension on its own nodes. A 1.x tileset JSON object is outside the extension's scope.

## 6. Interoperability fixtures

[Triangle.gltf](examples/Triangle.gltf) contains a triangle and a link to a fixed 2 × 2 field. The binary TT bytes are embedded in a data URI for this local test. Its relative descriptor points to the repository's [grid fixture](../../examples/grid.json). Preserve the directory structure. A host that disallows data URIs can still show the triangle.

From the repository root, run `python3 extensions/DOTV_tensor_tiles/tests/check_extension.py` with Python 3.9+ and jsonschema 4.18+. Tests resolve both schemas offline, exercise declarations and link failures, and compare the embedded bytes with the TT reference vector. Run `python3 tests/check.py` separately to check the vector's numerical values.

For a host integration test, load the asset with support enabled and disabled. Both runs should display the same triangle. With access permitted, the enabled run should expose rows [1,2] and [3,4]. Repeat with a missing descriptor and check D7. Record loader versions and diagnostics. The fixture checks do not certify loader support.
