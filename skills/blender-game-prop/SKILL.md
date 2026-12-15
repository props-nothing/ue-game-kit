---
name: blender-game-prop
description: Model or revise a Blender prop for a playable Unreal scene, including scale, topology, UVs and player-view review.
---

Start from the intended silhouette at gameplay distance and a real-world dimension. Establish scene units, origin, placement surface, forward direction and target camera. Keep the editable source and export copy separate.

Block out primary forms, inspect silhouette and negative space, then add bevels or detail only where they affect the intended shot. Review shading under grazing light. Check normals, tiny faces, UV distortion, seam visibility and texel density with a checker. Identify intentional overlaps or tiling.

Use GameKit/tools/blender_audit.py for a read-only inventory on a saved copy. Compare neutral, in-scene and close-up views after import. A clean report does not establish attractive proportions, good topology or correct tangents.
