---
title: "VRBody"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:129"
registered_as: ""
---
# VRBody

Unity's VRPlayer: the body under the head, the play-area yaw, and the pose-hold state.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:129`](../../../src/logic/player/player.h#L129) |

## Description

The body follows the head's motion in the room, the view axis turns the play area (`yaw`) around it, the legs' height follows the head's height. While unfocused and for two frames after, poses are held. Needs PlayerLegs, an input component, PlayerView and VRTracking. `rotation()` = yaw about +Y.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `yaw` | `float` | 0 | rad, play area |
| `turn_speed` | `float` | 3.14159 | rad/s at full stick |
| `standing_height` | `float` | 1.8 | m legs height when the head is 1.8 m over the stage floor |
| `hands` | `entt::entity[2]` | null | the hand entities |
| `head` | `glm::vec3` | 0 (makeVRPlayer: 0, 1.8, 0) | written: last trusted head position, stage |
| `tracked` | `bool` | false | written: head read once |
| `pose_hold` | `bool` | false | written: poses held this frame |
| `was_focused` | `bool` | true | written |
| `seen_focus` | `bool` | false | written |
| `refocus_frame` | `int` | 0 | written: 0 not re-basing; 1..3 frames since the focus returned |

## Lifecycle

Emplaced by makeVRPlayer.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Grab](../systems/Grab.md), [PlayerViewpoint](../systems/PlayerViewpoint.md), [VRHands](../systems/VRHands.md), [VRPlayerInput](../systems/VRPlayerInput.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [VRBody](../systems/VRBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **R** | try_get | play-area rotation for the throw |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | VR player: yaw, head (0, 1.8, 0), hands |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | view | yaw, head |
| [VRBody](../systems/VRBody.md) | system | Host | **RW** | view | yaw, turn_speed, standing_height, head, tracked, pose_hold, was_focused, seen_focus, refocus_frame |
| [VRHands](../systems/VRHands.md) | system | Host | **R** | try_get | of the player: head, pose_hold, rotation() |
| [VRPlayerInput](../systems/VRPlayerInput.md) | system | Host | **R** | view | filter: only VR players |

## Side effects of those systems

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [VRPlayerInput](../systems/VRPlayerInput.md)

_None._

