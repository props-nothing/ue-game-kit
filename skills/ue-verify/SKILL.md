---
name: ue-verify
description: Create a repeatable test route or verify an Unreal feature through actual editor or packaged gameplay.
---

Find the project’s launch command, input path, test map, start state, target and available automation. Use project-owned test fixtures. Record the engine version and game revision. Keep separate logs, scratch saves and editor instances per run.

Define a visible pass condition and one failure case. Perform the action through the real entry point, verify its effect and inspect relevant logs. Run GameKit/tools/validate_assets.py if content changed and a compatible editor commandlet is installed.

For release claims, run the packaged build on the intended platform. Store evidence under Saved/GameKit with the tested build and steps. Report which surface actually ran, failures, skipped checks and an exact reproduction. Never substitute a compile or asset scan for a playthrough.
