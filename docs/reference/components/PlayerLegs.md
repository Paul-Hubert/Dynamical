---
title: "PlayerLegs"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:60"
registered_as: ""
---
# PlayerLegs

Unity's GenericPlayer legs: the body floats at `height` over the ground, walks and jumps by forces of the form gain x speed error x mass / 10.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:60`](../../../src/logic/player/player.h#L60) |

## Description

Needs a dynamic RigidBody with lock_rotation whose Transform is the eyes, an input component and a PlayerView. The stand force asks for an upward speed `stand_speed x 2 x min(0.5, height - distance)` (+ ground speed), capped at `leg_force`; walk asks for `walk_speed` / `sprint_speed` horizontally relative to the ground; jump asks for `jump_speed` while standing. `limp` (a rider) disables all three. `group` is the player's collision group, shared by its hands and what it holds.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `height` | `float` | 1.8 | m, eyes over the ground (VRBody sets it from the head) |
| `leg_force` | `float` | 1000 | cap of the stand and jump gain x speed error |
| `stand_force` | `float` | 1000 | gain of the stand |
| `stand_speed` | `float` | 0.5 | m/s asked per half metre under the height |
| `jump_force` | `float` | 500 | gain of the jump |
| `jump_speed` | `float` | 5 | m/s |
| `walk_force` | `float` | 500 | gain of the walk |
| `walk_speed` | `float` | 2 | m/s |
| `sprint_speed` | `float` | 4 | m/s with the run button |
| `air_walk` | `float` | 0 | part of the walk force kept off the ground |
| `reach` | `float` | 0.2 | m, the ground is looked for this far under the feet |
| `limp` | `bool` | false | no stand, walk or jump (set by Mounting while riding) |
| `jump_locked` | `bool` | false | the jump press did something else; no jump until released |
| `standing` | `bool` | false | written: the ray met the ground |
| `walking` | `bool` | false | written: standing with a non-zero walk axis |
| `ground_distance` | `float` | 0 | written: m, eyes to the ground when standing |
| `ground` | `entt::entity` | null | written: the entity stood on, if any |
| `ground_velocity` | `glm::vec3` | 0 | written: m/s of the point stood on (non-static bodies) |
| `applied_force` | `glm::vec3` | 0 | written: N, this step's leg forces (passed on to the hands) |
| `group` | `uint32_t` | 0 | written: collision group of the player, 0 until given |

## Lifecycle

Emplaced by makeFPSPlayer / makeVRPlayer. `group` is assigned by PlayerLegs on the first step where the body exists.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Grab](../systems/Grab.md), [Hold](../systems/Hold.md), [VRHands](../systems/VRHands.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md), [VRBody](../systems/VRBody.md) |
| **RW** readwrite | [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **R** | try_get | the player's group (groupOf) |
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get | the player's collision group (groupOf) |
| [Mounting](../systems/Mounting.md) | system | Host | **RW** | view, get | group read; limp, jump_locked written |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **RW** | view | parameters read; standing, walking, ground_distance, ground, ground_velocity, applied_force, group, jump_locked written |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | defaults |
| [VRBody](../systems/VRBody.md) | system | Host | **W** | view | height |
| [VRHands](../systems/VRHands.md) | system | Host | **R** | try_get | of the player: group, applied_force |

## Side effects of those systems

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

