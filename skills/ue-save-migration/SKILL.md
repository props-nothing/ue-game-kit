---
name: ue-save-migration
description: Change persistent game data, migrate old saves or investigate checkpoint regressions.
---

Work on disposable copies of known-version saves. Record the old schema, stable identifiers and semantics for missing or retired content. Separate transient world references from data that survives travel.

Plan versioned conversion with a tested default for each new field. Simulate an interrupted write and rerun. Preserve the last recoverable copy until the migrated game has loaded successfully.

Test a fresh save, the oldest supported fixture and a current round trip. Reload a second time and exercise an actual restored ability, quest or inventory item. Record intentionally unsupported versions and recovery behavior.
