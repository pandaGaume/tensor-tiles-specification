# Tensor Tiles 1.0

Working draft 01 · December 31, 2026 · US English

A Tensor Tile carries one block of samples. A reader gets the grid and field definitions from a JSON descriptor, locates the block by its address, and reads each field as an ONNX TensorProto inside a Protocol Buffers message.

For example, an ocean model can refine depth without splitting a surface tile. A radiative transfer table can split its angle axes and keep every wavelength together. Both use the same binary message.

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
