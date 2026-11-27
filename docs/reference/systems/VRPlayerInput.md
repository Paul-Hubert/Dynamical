# VRPlayerInput

| | |
|---|---|
| Class | `dy::VRPlayerInputSys` (`src/logic/player/player_systems.h`, `src/logic/player/vr_player.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, before `VRBody`, `PlayerLegs`, `VRHands` and `Grab` (they read what it writes) |

## Purpose

Turns the renderer's raw headset state (`VRInput` context variable, written by `VRActions`) into the per-player components:
`VRTracking` (poses) and `VRPlayerInput` (the controllers as a `GenericPlayerInput` device).

## Behaviour

`tick(dt)`:

1. Returns when there is no `VRInput` context variable (desktop runs, headless tests). Otherwise `time += dt`.
2. For every entity with `VRBody`, `VRTracking` and `VRPlayerInput`:
   - `tracking.focused = session_running && focused`; `tracking.head = vr.head`; for both hands: pose, linear and angular
     velocity, grip, trigger.
   - `input.focused` = the same flag; left / right thumbsticks, left thumbstick click (jump), right primary button (run),
     both triggers.
   - When focused and any of: a stick past half its travel, the click, the primary, a trigger over 0.5, `input.last_action =
     time`. `playerInput()` picks the active device with the latest `last_action`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VRInput` | context | R | ctx find |
| `VRBody` | component | R | view (filter) |
| `VRTracking` | component | W | view |
| `VRPlayerInput` | component | W | view |

## Side effects

None.

## Interactions

Before `VRBody` (focus, head), `VRHands` (controller poses), `Grab` (grip via `Hand`), `PlayerLegs` / `LookTurn` (input).
Tests write `VRTracking` themselves and do not run it.

## Tests and scenes

Scene `player_vr`; capture `tests/capture/player_vr.capture.json`. Not run in a headset (CLAUDE.md).
