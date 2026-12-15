---
name: ue-performance
description: Profile frame time, shader and GPU cost, streaming stalls or runtime performance regressions in Unreal.
---

Define the target hardware, build, scene route, frame budget and quality floor. Fix screen percentage, scalability, sync settings and workload. Measure cold loading separately from warmed steady state.

Use a diagnostic trace to distinguish game thread, render thread, GPU and I/O limits. Change one variable. For a comparison alternate baseline and candidate at least five times per side without the heavy profiler. Record per-run frame-time medians and tail behavior. GameKit/tools/compare_runs.py summarizes equal-length comparisons of per-run values.

Verify content, visibility and visual quality remain equivalent. Report timing distributions, dropped or failed runs, limiter and visible differences. If the effect is within noise or the workload changed, mark the result inconclusive.
