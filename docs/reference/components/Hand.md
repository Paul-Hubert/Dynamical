---
title: "Hand"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:148"
registered_as: ""
---
# Hand

Unity's Hand: a rigid body following a controller through a BodyDrive anchored on its player; teleported when more than `failsafe` away.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:148`](../../../src/logic/player/player.h#L148) |

## Description

Holds the last trusted controller state in stage axes, its position relative to the head (so a head re-based after a menu does not move the hands). Needs a dynamic RigidBody and a BodyDrive.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `player` | `entt::entity` | null | the player entity |
| `side` | `int` | VRInput::left | 0 left, 1 right |
| `failsafe` | `float` | 1 | m |
| `rest` | `glm::vec3` | 0 | m from the head in the body's frame, before tracking (makeVRPlayer: +-0.22, -0.45, -0.3) |
| `tracked` | `bool` | false | written: a trusted controller pose was seen |
| `position` | `glm::vec3` | 0 | written: from the head, stage axes |
| `rotation` | `glm::quat` | identity | written: stage |
| `velocity` | `glm::vec3` | 0 | written: m/s stage |
| `angular_velocity` | `glm::vec3` | 0 | written: rad/s stage |
| `grip` | `float` | 0 | written: 0..1 |
| `trigger` | `float` | 0 | written: 0..1 |
| `teleports` | `int` | 0 | written: times the failsafe moved it |

## Lifecycle

Two hand entities are created by makeVRPlayer (with Transform, RigidBody, BodyDrive, Grabber).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Grab](../systems/Grab.md), [PlayerModels](../systems/PlayerModels.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [VRHands](../systems/VRHands.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **R** | view, try_get, all_of, get | grip, teleports, side, player, velocity |
| [PlayerModels](../systems/PlayerModels.md) | system | Host | **R** | view | `side` for the colour; exclude `ModelRenderable`. |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | create_entity, emplace | VR hands: player, side, rest |
| [VRHands](../systems/VRHands.md) | system | Host | **RW** | view | player, side, rest, failsafe read; tracked, position, rotation, velocity, angular_velocity, grip, trigger, teleports written |

## Side effects of those systems

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [PlayerModels](../systems/PlayerModels.md)

_None._

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/player_input.cpp:133`](../../../src/view/player_input.cpp#L133) | **R** | PlayerModels gives hands without a model a coloured box (side) |

