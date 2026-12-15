---
name: ue-replication
description: Design or test multiplayer authority, prediction, late joins, disconnections and replicated gameplay state.
---

Write the expected state on server, owning client and observing client after each action. Distinguish persistent replicated information from transient feedback. Choose a stable action identity for retried requests with side effects.

Trace the real ownership chain and the order in which inputs, server validation and corrections occur. Test a remote client as well as a local host. Add delayed input, a late join and a reconnect during the transition. Verify that a repeated request does not grant duplicate rewards.

Keep logs per process and align by event ID. Report divergent state, first wrong transition and visible recovery. A one-process simulation alone leaves dedicated server behavior unverified.
