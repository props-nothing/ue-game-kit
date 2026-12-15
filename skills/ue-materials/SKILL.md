---
name: ue-materials
description: Author physically based Unreal materials, parameterized instances, texture packing or wet and dry surface variants.
---

Describe the reference by physical surface, scale, viewing angle and light direction. Specify each texture channel, color space and normal orientation. Keep editable parent material logic separate from per-surface parameter choices.

Build a neutral test with a plane, sphere and representative prop. Compare base color, roughness, normal detail and metallic regions individually before introducing weather masks or blending. Check real-world tiling scale at player height. Inspect under neutral, grazing and production light with locked exposure.

Compile for the intended platform. Compare the parent and at least two instances. Inspect platform statistics and verify real GPU cost on the target scene. Record the camera, reference, frames and any artifacts in motion.
