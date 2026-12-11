---
title: "BodyDrive"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:92"
registered_as: ""
---
# BodyDrive

Drives a dynamic body to a pose relative to an anchor body with force-limited velocity motors (Unity's ConfigurableJoint drive as the hand uses it).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:92`](../../../src/logic/player/player.h#L92) |

## Description

Each physics step BodyDrives asks for `feed forward x max(1 - |error|, 0) + gain x error / step` on a Jolt SixDOFConstraint, with `max_force` / `max_torque` per axis; the anchor gets the reaction. Target pose and feed-forward velocities are in the anchor's frame, relative to its origin; the target is where the body's centre of mass goes. A null anchor is the world.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `anchor` | `entt::entity` | null | body pushed against; null = the world |
| `position` | `glm::vec3` | 0 | m, target of the centre of mass, anchor frame from its origin |
| `rotation` | `glm::quat` | identity | target rotation, anchor frame |
| `velocity` | `glm::vec3` | 0 | m/s feed forward, anchor frame, relative to it |
| `angular_velocity` | `glm::vec3` | 0 | rad/s feed forward |
| `gain` | `float` | 0.607 | part of the position error closed per step (Unity exp(-50/100)) |
| `angular_gain` | `float` | 0.183 | part of the angle error closed per step |
| `max_force` | `float` | 10000 | N per axis |
| `max_torque` | `float` | 10000 | N m per axis |
| `rotate` | `bool` | true | false: only the position is driven |
| `error` | `glm::vec3` | 0 | written: m, target - centre of mass, world |
| `angular_error` | `float` | 0 | written: rad |
| `driven` | `bool` | false | written: the motor exists |

## Lifecycle

Emplaced on VR hands by makeVRPlayer, and on a picked-up body by Hold (removed on drop). Its constraint is created and removed by BodyDrives; destroying the component or the body removes it.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md), [VRHands](../systems/VRHands.md) |
| **RW** readwrite | [BodyDrives](../systems/BodyDrives.md), [Hold](../systems/Hold.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [BodyDrives](../systems/BodyDrives.md) | system | Host | **RW** | view, try_get, on_destroy | targets and limits read; error, angular_error, driven written |
| [Hold](../systems/Hold.md) | system | Host | **RW** | emplace, get, remove, all_of | made on pick; driven/error read; position/rotation written every step |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | VR hands, anchored on the player at the rest pose |
| [VRHands](../systems/VRHands.md) | system | Host | **W** | view | anchor, position, rotation, velocity, angular_velocity |

## Side effects of those systems

### [BodyDrives](../systems/BodyDrives.md)

- Adds and removes Jolt SixDOFConstraints; sets their motor targets and limits
- Activates bodies

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

