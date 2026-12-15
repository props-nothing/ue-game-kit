---
name: ue-cpp
description: Implement or review Unreal C++ gameplay classes, modules, reflection and object lifetime changes.
---

Locate the actual engine association, target, module rules and a working sibling class. Confirm API signatures against that engine’s headers. Match project module boundaries and avoid leaking editor dependencies into runtime modules.

Identify the owner of every stored UObject reference and any non-owning handle. Inspect teardown for timers, delegates and async callbacks. Check the game thread boundary and revalidate a weak reference after a delay.

Build the affected editor target with the project’s documented command. For reflected API changes, inspect Blueprint children and load affected packages in a fresh editor session. Check the game target separately if runtime dependencies changed. Report target, build configuration, test and remaining gaps.
