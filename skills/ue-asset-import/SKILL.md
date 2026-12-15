---
name: ue-asset-import
description: Build or verify a repeatable Blender-to-Unreal export and reimport pipeline for meshes and materials.
---

Record Blender and UE versions, file format, importer, unit conversion, axis mapping, modifier policy, normals, lightmap policy and expected material slot order. Use a meter reference and an asymmetric mesh to expose scale or handedness errors.

Import into a scratch package. Compare bounds to source measurements, place the mesh on the intended grid, inspect pivots, collision, normal response and material assignments. Check source texture color-space settings against the channels actually sampled.

Reimport unchanged, then change one recognizable detail and reimport again. Confirm the same asset identity, count, references and overrides survive. Run project validators on affected packages. Only batch after the pilot is repeatable.
