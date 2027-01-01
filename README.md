# Tensor Tiles 1.0

Working draft 01 · December 31, 2026 · US English

A Tensor Tile carries one block of samples. A reader gets the grid and field definitions from a JSON descriptor, locates the block by its address, and reads each field as an ONNX TensorProto inside a Protocol Buffers message.

## WD02 proposal for review

[Review the proposed model and delivery bindings](proposals/wd02/README.md). A producer can list the resolutions it publishes and describe how to read the same samples through native TT messages, Zarr v3 or TileDB. The [worked example](proposals/wd02/bindings.md#worked-crosswalk) follows one atmospheric query across all three. These are proposed mappings. WD01 remains the reference for existing consumers and DOTV_tensor_tiles 0.1.

## P4 scientific review

[SpaceXR, Copernicus Marine and ERA5](analysis/p4/README.md) exercise the draft against published layouts and coordinate conventions. The review includes four coordinate descriptors, source probes, evidence limits and a [composite scheme sketch](analysis/p4/composition.md). Numerical checks against production files remain open.

## Where Tensor Tiles fits

The [OGC 2D Tile Matrix Set](https://www.ogc.org/standards/tms/) defines how to address map tiles at different scales. [3D Tiles 1.0 and 1.1](https://www.ogc.org/standards/3dtiles/) organize content such as buildings and point clouds into spatial hierarchies. [3D Tiles 2.0](https://github.com/CesiumGS/3d-tiles/tree/main/next/2.0) adds dense and sparse voxels and time-varying content.

### When are parallel datasets enough?

A coastal viewer can stream the seabed and a current forecast as two independent tilesets. An atmospheric solver can already query a six-dimensional radiance table in Zarr or TileDB. Both approaches are reasonable starting points.

Tensor Tiles gives a producer and a consumer a common way to name a block of samples. For example, two solvers can use the same descriptor to refine solar and viewing angles together while keeping height and wavelength fixed. They still need a provider to locate the block and a scientific profile to agree on what each value means.

The [comparison with Zarr v3 and TileDB](analysis/array-stores.md) works through a 512 GiB radiance table. It shows when independent resolution levels become expensive and includes a [reproducible block-count model](analysis/lut_layout.py). The review leaves WD01 unchanged.

**Standards status (December 31, 2026).** Cesium [reported an OGC ratification vote in November](https://cesium.com/blog/2026/11/16/cesium-at-iitsec-2026/) and [announced optional 2.0 output in Cesium ion in December](https://cesium.com/blog/2026/12/04/cesium-releases-in-december-2026/). The [OGC catalog](https://www.ogc.org/standards/3dtiles/) lists 1.1 as the latest published edition. The comparison describes the 2.0 proposal. Support varies by client.

## P6 interoperability review

[CPU voxel compatibility](analysis/p6/README.md) checks layout, validity and ownership against the SpaceXR draft implementation. The probe reads a prepared grid without loading glTF or starting a renderer.

## P7 interoperability review

[Selecting a forecast](analysis/p7/README.md) shows when two revisions can appear together and how to handle a late response after switching back.

## P8 interoperability review

[Who releases a tile after cancellation?](analysis/p8/README.md) traces duplicate and late results through Babylon and the runtime, including the case where a solver still needs the data.

## Optional glTF extension

A viewer can display the seabed even if the current forecast is unavailable. The application can supply a [field link](examples/bindings/ocean-link.json) separately or attach it to a 1.x tile or a 2.0 glTF node through `extras`. The host adapter reads scene metadata. The Tensor Tiles provider reads the numerical field. Neither the binary format nor the descriptor changes.

[DOTV_tensor_tiles 0.1](extensions/DOTV_tensor_tiles/README.md) is a separate experimental vendor extension. It uses the [Tensor Tiles core](specification/core.md) without adding a glTF dependency to it. Its [node schema](extensions/DOTV_tensor_tiles/schema/node.DOTV_tensor_tiles.schema.json) and [sample glTF asset](extensions/DOTV_tensor_tiles/examples/Triangle.gltf) accompany the extension. [Annex C](annexes/C-3d-tiles.md) covers the common field link and coordinate mapping.

## Read WD01

| Document | Scope | Status |
| --- | --- | --- |
| [Specification](specification/core.md) | Data model, descriptor, addressing, binary encoding and conformance | Normative |
| [Tiling schemes](specification/schemes.md) | Regular grids, equiangular cube and stratified cube | Normative for the selected scheme |
| [Annex A](annexes/A-tests.md) | Abstract test suite | Normative |
| [Annex B](annexes/B-families.md) | Application families and proposed profiles | Informative |
| [Annex C](annexes/C-3d-tiles.md) | General scene interoperability and spatial mapping | Informative |
| [Scene binding schema](schemas/scene-binding.schema.json) | Optional link payload 0.1 | Experimental |
| [Protocol Buffers schema](schemas/tensor-tile.proto) | Wire types and field numbers | Normative |
| [Examples](examples/) | Descriptors and a binary test vector in hexadecimal | Informative |

The draft follows the modular structure of OGC standards. It is an independent proposal. OGC has neither reviewed nor adopted it.

## SpaceXR implementation

[P4.1 physical quantities](integrations/quantia/README.md) uses Quantia for unit checks and conversions across the P4 datasets. Its sidecar keeps the application-specific tags outside the exchange format.

SpaceXR uses [Cyan Protobuf](integrations/cyan-protobuf/README.md) for binary TT reads and writes, sharing the library already used for Vector Tiles. The [round-trip check](integrations/cyan-protobuf/check.mjs) runs independently of the optional glTF extension.

## Check the examples

Run `python3 tests/check.py` from the repository root with Python 3.9 or later. The script uses the standard library. It checks selected cases from Annex A. A full conformance assessment also requires the remaining tests.

Run `python3 tests/bindings.py` for the optional scene binding checks. Schema tests use the Python `jsonschema` package (4.18 or later). The remaining checks use the standard library.

Run `python3 extensions/DOTV_tensor_tiles/tests/check_extension.py` for the separate extension fixtures with jsonschema 4.18 or later.

The [license](LICENSE) applies to this repository. Implementers supply the ONNX schema separately.
