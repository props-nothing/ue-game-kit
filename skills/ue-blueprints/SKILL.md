---
name: ue-blueprints
description: Inspect or edit Blueprint graphs, exposed C++ properties, interface events and designer-facing Blueprint assets.
---

Confirm the connected editor project and available graph tools before acting. Record the package, parent, interfaces, exposed defaults, references and compile state. Treat .uasset as binary and work through editor-aware tools.

Trace execution and data pins for the affected path. Check when construction, initialization, input and events fire. For multiple instances, verify per-instance state and make sure bindings are removed at the correct lifetime boundary.

Use a scratch copy for risky graph rewrites. Compile, inspect warnings, save only owned packages and reopen. Exercise a placed instance and a spawned instance where applicable. If editor access is unavailable, provide an exact graph change plan and label it unexecuted.
