---
name: game-architecture
description: Design or revise cross-system game architecture, ownership, state transitions and module boundaries before implementing a feature.
---

Trace one real action from input to visible response, persistence and replication. Include Blueprint subclasses, data assets and editor-authored configuration. Label any section that you could only infer from source.

Sketch two viable ownership models for the disputed state. Compare lifetime, network authority, reset behavior, designer access and test cost. Choose the simplest model with one authoritative writer for each field.

List legal transitions with events, guards, effects and cancellation. Check what happens when the owning actor disappears, a level unloads or a request is replayed. End with concrete interfaces, the first testable change and the compatibility obligations.
