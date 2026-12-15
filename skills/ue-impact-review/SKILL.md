---
name: ue-impact-review
description: Check the production impact of changing or retiring Unreal APIs, classes, packages or shared assets.
---

Find code callers and serialized consumers separately. Inspect Asset Registry or Reference Viewer results, Blueprint defaults, redirectors, data tables, soft references, config paths and strings used for dynamic loading. Include editor-only and cooked use where relevant.

Name the one assumption that makes the change safe. Choose a counterexample such as an old save, rarely used child Blueprint or streamed level. Run that check before recommending deletion.

Record affected packages, evidence and unresolved dynamic uses. Keep compatibility steps until the migration is verified. For a renderer change, check another material instance and a different lighting condition.
