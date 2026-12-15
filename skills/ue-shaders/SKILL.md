---
name: ue-shaders
description: Develop, debug or optimize HLSL, Custom material expressions or Unreal shader code.
---

Identify the target shader model, platform, render pass and integration point. Prefer a material expression graph for ordinary surface operations. For custom math, define coordinate space, handedness, units, value ranges and precision before coding.

Compare a simple reference against the candidate at representative inputs and edge cases such as zero length vectors, grazing angles and distant surfaces. Visualize intermediate values. Inspect texture filtering, discontinuities, derivative use and invalid values.

Compile the relevant shader permutations and check the target renderer. Measure the actual pass with the same coverage and camera. Include a moving view for aliasing and a fallback for unsupported platforms. Label any uncompiled implementation as a draft.
