# Tensor Tiles 1.0

Working draft 01 · December 31, 2026 · US English

A Tensor Tile carries one block of samples. A reader gets the grid and field definitions from a JSON descriptor, locates the block by its address, and reads each field as an ONNX TensorProto inside a Protocol Buffers message.

## Where Tensor Tiles fits

The [OGC 2D Tile Matrix Set](https://www.ogc.org/standards/tms/) defines how to address map tiles at different scales. [3D Tiles 1.0 and 1.1](https://www.ogc.org/standards/3dtiles/) organize content such as buildings and point clouds into spatial hierarchies. [3D Tiles 2.0](https://github.com/CesiumGS/3d-tiles/tree/main/next/2.0) adds dense and sparse voxels and time-varying content.

### What does the client need to fetch?

Both 3D Tiles 2.0 and Tensor Tiles can carry ocean temperature and currents. The choice depends on how the client selects the data.

| Task | 3D Tiles 2.0 | Tensor Tiles 1.0 working draft |
| --- | --- | --- |
| Explore a coastal scene | A viewer can stream the seabed mesh and a voxel field in the same scene. | A solver can read temperature and velocity as typed arrays. A separate scene layer supplies the mesh. |
| Resolve a shallow temperature gradient | The viewer selects finer spatial tiles where the producer supplied more detail. | The stratified cube lets the client request finer depth intervals while keeping the same horizontal tile. |
| Step through a forecast | Time-varying content can track the scene clock. | A regular grid can include time as an axis. The cube schemes use an external catalog of time slices. |
| Look up underwater radiance by depth, viewing angle, and wavelength | A scene can carry computed results. An application needs its own convention to address the lookup table by optical parameters. | Each parameter can be a grid axis. The client can request a block of wavelengths without changing the spatial level of detail. |

For example, a viewer can keep the same coastal scene in memory as the sun moves. A lighting solver can then fetch the next block of solar angles from a Tensor Tiles lookup table. The application connects the two datasets.

**Standards status (December 31, 2026).** Cesium [reported an OGC ratification vote in November](https://cesium.com/blog/2026/11/16/cesium-at-iitsec-2026/) and [announced optional 2.0 output in Cesium ion in December](https://cesium.com/blog/2026/12/04/cesium-releases-in-december-2026/). The [OGC catalog](https://www.ogc.org/standards/3dtiles/) lists 1.1 as the latest published edition. The comparison describes the 2.0 proposal. Support varies by client.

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
