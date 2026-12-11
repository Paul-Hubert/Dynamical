---
title: "VRPlayerInput"
kind: system
generated: tools/gen_reference.py
class: "VRPlayerInputSys"
scope: "Host"
---
# VRPlayerInput
Copies the headset state of the `VRInput` context variable into the `VRTracking` and `VRPlayerInput` components of every VR player.
| | |
|---|---|
| Kind | system |
| Class | `VRPlayerInputSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:57`](../../../src/logic/player/player_systems.h#L57), [`src/logic/player/vr_player.cpp:14`](../../../src/logic/player/vr_player.cpp#L14) |

## Functionality

Each frame (src/logic/player/vr_player.cpp:14), if the `VRInput` context variable exists (it is written by the renderer's `VRActions`; nothing happens without it) the system advances its own clock by `dt` and, for every entity with `VRBody`, `VRTracking` and `VRPlayerInput`:

- `VRTracking::focused` = `session_running && focused`; the head pose and both hands' pose, linear and angular velocity, grip and trigger are copied (stage space).
- `VRPlayerInput` gets the raw controller state: `focused`, both thumbsticks, the left thumbstick click, the right hand's primary button (A), both triggers. The component's getters apply Unity's thresholds (sticks past half their travel, triggers past 0.5).
- `last_action` is set to the system's clock when, focused, a stick is past 0.5, the left click or right A is down, or a trigger is past 0.5: this is what `playerInput()` uses to pick the device used last.

## Lifecycle

### `tick`

VRInput -> VRTracking and VRPlayerInput of each VR player; stamps last_action on use.

## Expected behaviour

- Without a VRInput context variable it does nothing (the components keep their previous values).
- Only entities that have all of VRBody, VRTracking and VRPlayerInput are written.
- VRTracking.focused is false unless the session is running and focused; VRPlayerInput.focused mirrors it.

## Ordering

After the renderer has written VRInput for the frame (start of the frame), before `VRBody`, `VRHands` and anything calling `playerInput`. Used by scene `player_vr`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRBody`](../components/VRBody.md) | **R** (read) | view | filter: only VR players |
| [`VRTracking`](../components/VRTracking.md) | **W** (write) | view | focused, head, hands[i].pose / velocity / angular_velocity / grip / trigger |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **W** (write) | view | focused, sticks, left_stick_click, right_primary, triggers, last_action |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRInput`](../components/VRInput.md) | **R** (read) | try_get | `find<VRInput>()`: session_running, focused, head, hands (pose, velocities, grip, trigger, thumbstick, thumbstick_click, primary) |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `player_vr` | host.pre |

## Tests

- PLAYER.* tests/unit/player.cpp

## See also

- [docs/players.md](../../../docs/players.md)

