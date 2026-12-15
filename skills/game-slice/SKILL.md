---
name: game-slice
description: Plan the first playable vertical slice of a UE game or decide which feature to prototype next.
---

Read GameKit/brief.md from the game root. Name the player action, readable feedback and consequence that make the loop interesting. Pick one short route with a start state and an unambiguous end, plus one failure or cancellation path. Record which details are assumptions.

Separate the cheapest playable greybox test from the production art pass. Define the camera height, input device, target hardware, display resolution and frame budget before comparing final visuals. Leave unknowns open rather than guessing platform requirements.

Order the work by what a playtest can disprove. End each phase with one observable check and a decision to continue, change direction or stop. Keep the next slice out of scope until the current loop has been played.
