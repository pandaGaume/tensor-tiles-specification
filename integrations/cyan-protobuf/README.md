# SpaceXR binary I/O

SpaceXR uses [Cyan Protobuf](https://github.com/pandaGaume/cyan-protobuf) for Tensor Tiles reads and writes. The [Mapbox Vector Tiles reader](https://github.com/pandaGaume/spacexr-tiling/blob/main/packages/tiles/src/vector/mvt.ts) already uses the same package. Reuse its stream, tag, packed-field and error handling patterns. MVT geometry and TT tensors have separate schemas and resource budgets.

Use PBReader with MemoryStream for the TT envelope, nested fields and the ONNX TensorProto subset. Check EPBError after each loop. Use PBWriter for the reverse path. Preserve exact uint64 indices with BigInt and keep raw_data as bytes. Validate lengths against the declared shape before interpreting numeric samples. Choose bounded reader and writer limits for the expected tensor payloads. Apply compression outside the codec.

The Babylon.js host still handles glTF and GLB. The DOTV_tensor_tiles payload is JSON. The TT provider invokes Cyan Protobuf only for the binary tile. The core wire specification remains portable to other Protobuf implementations.

## Reproduce the fixture check

From this directory with Node.js 20.11+:

```sh
npm install --no-save --package-lock=false @cyanmycelium/protobuf@0.1.1
node check.mjs
```

The check decodes the [reference tile](../../examples/grid.hex), verifies the float samples, writes the same fixture in the same field order and checks two large unsigned indices separately. Byte equality here tests a deliberate encoding choice. Other legal serializations can carry the same data. The script is a fixture check, not a production codec.
