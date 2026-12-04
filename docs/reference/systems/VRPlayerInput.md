# VRPlayerInput

`VRPlayerInputSys` · [`src/logic/player/vr_player.cpp`](../../../src/logic/player/vr_player.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

The headset's side of a VR player: copies the renderer's raw `VRInput` context variable into the `VRTracking` (poses) and `VRPlayerInput` (buttons and sticks) components of every VR player. Everything downstream reads those components, so a test can write them in place of a headset.

## Behaviour

**tick.**
1. Finds the `VRInput` context variable; without it, returns (the components keep their last values). Adds `dt` to its own play clock.
2. For each entity with `VRBody`, `VRTracking` and `VRPlayerInput`:
   - `VRTracking.focused = session_running && focused`; `head` = the headset's head pose; for both hands: pose, `linear_velocity` to `velocity`, `angular_velocity`, `grip`, `trigger`.
   - `VRPlayerInput`: `focused` as above, `left_stick` / `right_stick` from the thumbsticks, `left_stick_click`, `right_primary` (A on the right hand), `left_trigger`, `right_trigger`.
   - `last_action` is set to the clock when focused and a stick is past half its travel, the stick is clicked, A is held or a trigger is past 0.5. `playerInput()` picks the active device used last.

The component answers the `GenericPlayerInput` questions itself: walk is the normalised left stick past 0.5, view is the right stick past 0.5 (a rate), jump the left stick click, run A, primary the left trigger, secondary the right trigger, control axis the right stick's y, never interact; all zero when not focused.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [VRBody](../components/VRBody.md) | read | tick | view filter only |
| [VRTracking](../components/VRTracking.md) | write | tick | head and controller poses, grip, trigger, focus |
| [VRPlayerInput](../components/VRPlayerInput.md) | write | tick | sticks, buttons, triggers, focus, `last_action` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VRInput](../components/VRInput.md) | read | tick | the headset state written by the renderer's `VRActions` |

## Side effects

None.

## Order and dependencies

- Reads `VRInput`, written by the renderer before the systems tick.
- Before `VRBody`, `PlayerLegs`, `VRHands` (they read what it writes).
- Scenes: `player_vr`.

## Tests

`PLAYER.*` in `tests/unit/player.cpp` do not run it: they write `VRTracking` and `ScriptedInput` directly. Capture `tests/capture/player_vr.capture.json` runs the scene without a headset.
