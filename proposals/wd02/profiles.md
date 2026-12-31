# Part 3. Application profiles

A profile defines what a sample means. Storage layouts and scene extensions evolve separately. An unknown profile leaves the field numerically readable but its scientific interpretation unverified. [Annex B](../../annexes/B-families.md) remains the family catalog.

## Candidate TT-RT radiance slice 0.1

This narrow candidate makes a single comparison reproducible. It covers one azimuth slice of a spectral radiance table in a horizontally homogeneous atmosphere. It makes no claim about the correctness of a transport solver.

**R1. Domain.** Use identifier `tt:profile:rt-radiance-slice:0.1` in profiles and the metadata key shown in the [example](examples/radiance.json). Axes shall be height in meters, muStar and muView in that order. Height is positive upward from the model's declared zero surface. The two cosines use the local outward normal and directions from the sample toward the star and the viewer. Both axes span [−1,1]. Relative azimuth is a fixed angle in radians between the projected directions, folded into [0,π] for an azimuthally symmetric medium.

**R2. Quantity.** Field 1 shall be FLOAT spectral radiance traveling toward the viewer in W m⁻² sr⁻¹ nm⁻¹. Components are point samples in ascending vacuum wavelength, in nanometers. The single component dimension equals the number of positive wavelengths. No implicit conversion to RGB is permitted.

**R3. Check.** For the example address, local [0,0,0] gives global [8,32,16]. The centers are height 10,625 m, muStar 0.015625 and muView −0.484375. Component 1 denotes 550 nm. A reader shall obtain these coordinates through every advertised binding. This fixture specifies coordinates and synthetic test values only.

## Adding another profile

Publish an identifier, required coordinates and units, field definitions and a cross-binding example. Include a negative case that the base model accepts. For example, swapping the wavelength labels while keeping the same shape violates R2. A new profile can narrow the model's options. It cannot change address arithmetic or reinterpret coverage outcomes.
