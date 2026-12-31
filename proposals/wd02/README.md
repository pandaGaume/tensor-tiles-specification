# Tensor Tiles 1.0 | WD02 proposal

December 31, 2026 · Editor's proposal for review · US English

A producer can publish a radiance table once and give a simulation and a viewer access to the same samples. A viewer might read native TT messages while the simulation reads a Zarr archive directly. Both clients need the same answer to a simple question. Which physical samples belong to this address?

This proposal separates that question from storage and delivery. It leaves [WD01](../../specification/core.md) in force for existing exchanges. No adoption by an external standards body is implied.

| Part | Responsibility | Review status |
| --- | --- | --- |
| [Abstract model](model.md) | Identity, domain, values, levels, coverage and logical requests | Proposed requirements |
| [Bindings](bindings.md) | Descriptor, native binary exchange, Zarr v3 and TileDB access | Proposed requirements and limited mapping profiles |
| [Scientific profiles](profiles.md) | Physical meaning of fields and coordinates | Candidate radiance profile |
| [Fixtures and checks](check.py) | Compare address calculations and each mapping | Executable examples |

## Claims

A claim names the edition, dataset revision, scheme, classes and any application profile. Each class below has one matching set of tests. Requirements use “shall.” A class passes only when every applicable requirement passes for the declared scope. Missing evidence is inconclusive.

| Class | Dependencies | Acceptance test |
| --- | --- | --- |
| Model M1–M5 | Selected WD01 scheme | Verify all legal root and level pairs, sample coordinates, coverage and query outcomes against the descriptor and inventory. |
| Descriptor D1–D2 | Model | Validate the JSON properties and cross-field rules. Reject an unknown level group, duplicate vector and out-of-range component. |
| Native N1 | Descriptor | Decode and re-encode addresses, masks and valid samples under B1–B5. Reject a mismatched embedded address. |
| Zarr Z1 | Descriptor | Compare array shape, data type, axis order, slices and validity with the logical field at every advertised level. |
| TileDB T1 | Descriptor | Compare dimension domains, attributes, inclusive ranges and validity with the same logical field. |
| Radiance R1–R3 | Descriptor | Check units, conventions and band locations, then reproduce the worked sample. |

A descriptor claim covers metadata only. A complete delivery claim requires the model, descriptor, scheme and at least one named delivery class. Claim each binding independently. Two bindings for one revision must pass the equivalence checks in [Bindings](bindings.md). A scientific claim also names the profile and checks its requirements.

## Migration

1. Keep WD01 documents and consumers unchanged. An upgraded provider may translate WD01 by retaining all level combinations, copying logical metadata and moving compression into the native binding. Publish a new revision for the changed descriptor.
2. Advertise the WD02 token only to readers that recognize it. If levels are restricted, stripping the list would advertise nonexistent resolutions. A downgrade requires a separately valid WD01 publication.
3. [DOTV_tensor_tiles 0.1](../../extensions/DOTV_tensor_tiles/README.md) still targets WD01. A later binding revision must negotiate WD02 explicitly. The host continues to own glTF decoding.

## Reproduce the review

From the repository root run `python3 proposals/wd02/check.py` with Python 3.9+ and jsonschema 4.18+. The examples contain metadata and query expectations. They do not download data or start a storage engine. They provide no timing or production implementation claims. See the [cost analysis](../../analysis/array-stores.md) for a separate, larger workload.
