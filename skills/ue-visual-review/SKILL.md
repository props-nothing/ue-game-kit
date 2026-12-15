---
name: ue-visual-review
description: Compare rendered game frames, art direction, material changes and temporal artifacts between builds.
---

Record build, scene state, resolution, screen percentage, anti-aliasing, exposure, lighting, camera transform, time, seed and warmup. Capture repeated reference runs to estimate natural variation. Keep approved baselines read-only.

Compare an identical path at player height, a fixed detail view and a moving shot. Use calibrated screenshot tolerances for noisy regions. Inspect shimmer, disocclusion, animation, popping and ghosting over time. Do not mask a newly failing region just to pass.

Separate unexpected regressions from intentional art changes. Deliver paired frames, timestamped issues and a short statement of the tradeoff. Ask the art owner to judge a subjective direction when the references cannot decide it.
