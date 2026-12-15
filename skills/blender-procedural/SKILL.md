---
name: blender-procedural
description: Create reusable Blender Geometry Nodes or bpy generators for modular environment assets and controlled variations.
---

Define dimensions, pivot, seed, material slots and allowed parameter ranges. Author one reference module and verify two neighboring modules join at the intended grid spacing. Keep source geometry separate from generated output.

Use stable identities for generated objects. Reconcile only the generator’s owned collection on subsequent runs. Evaluate minimum, typical and maximum settings with a fixed seed, then vary the seed. Compare evaluated geometry, silhouette, UV continuity, seams and instance count.

Decide which instances must be realized for the export format and which should remain placements in Unreal. Run twice and compare output counts, paths and transforms. Preserve artist overrides and flag ambiguous ownership.
