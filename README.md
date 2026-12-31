# Tensor Tiles 1.0

Working draft 01 · December 31, 2026 · US English

A Tensor Tile carries one block of samples. A reader gets the grid and field definitions from a JSON descriptor, locates the block by its address, and reads each field as an ONNX TensorProto inside a Protocol Buffers message.

## Where Tensor Tiles fits

The [OGC 2D Tile Matrix Set](https://www.ogc.org/standards/tms/) defines how to address map tiles at different scales. [3D Tiles 1.0 and 1.1](https://www.ogc.org/standards/3dtiles/) organize 3D content such as buildings and point clouds into spatial hierarchies for streaming and rendering. The [3D Tiles 2.0 draft](https://github.com/CesiumGS/3d-tiles/tree/main/next/2.0) extends that model to voxels and time-varying data. Tensor Tiles complements these approaches by letting applications partition a numerical field along any of its independent axes, including axes that have no geographic coordinates. For example, a renderer can stream a mountain range with 3D Tiles and use Tensor Tiles to fetch just the portion of an atmospheric radiance table it needs for the current altitude, sun angle, and viewing direction.

## Read the draft

| Document | Scope | Status |
| --- | --- | --- |
| [Specification](specification/core.md) | Data model, descriptor, addressing, binary encoding and conformance | Normative |
| [Tiling schemes](specification/schemes.md) | Regular grids, equiangular cube and stratified cube | Normative for the selected scheme |
| [Annex A](annexes/A-tests.md) | Abstract test suite | Normative |
| [Annex B](annexes/B-families.md) | Application families and proposed profiles | Informative |
| [Protocol Buffers schema](schemas/tensor-tile.proto) | Wire types and field numbers | Normative |
| [Examples](examples/) | Descriptors and a binary test vector in hexadecimal | Informative |

The draft follows the modular structure of OGC standards. It is an independent proposal. OGC has neither reviewed nor adopted it.

## Check the examples

Run `python3 tests/check.py` from the repository root with Python 3.9 or later. The script uses the standard library. It checks selected cases from Annex A. A full conformance assessment also requires the remaining tests.

The [license](LICENSE) applies to this repository. Implementers supply the ONNX schema separately.
