---
title: "PlayerCollision"
kind: context
generated: tools/gen_reference.py
header: "src/logic/player/player_systems.h:31"
registered_as: ""
---
# PlayerCollision

Context variable: the Jolt group filter shared by every player's bodies and the next free group id.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/player/player_systems.h:31`](../../../src/logic/player/player_systems.h#L31) |

## Description

One collision group per player (`PlayerLegs::group`), a sub group per role (`PlayerGroups::Sub`, src/logic/player/player_systems.h:26: body, left_hand, right_hand, held_left, held_right, held_both, held_body, mount). The table disables body-hands, each hand with what it holds (and held_both), body-held_body, and body/hands-mount. Bodies of a player are recognised by having this filter and that group id.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `filter` | `JPH::Ref<JPH::GroupFilterTable>` | made with 8 sub groups | the table |
| `next_group` | `uint32_t` | 1 | next group handed out by PlayerLegs |

## Lifecycle

Emplaced lazily by `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) on first use by any player system; lives with the registry.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [Grab](../systems/Grab.md), [Hold](../systems/Hold.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [VRHands](../systems/VRHands.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **RW** | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |
| [Hold](../systems/Hold.md) | system | Host | **RW** | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |
| [Mounting](../systems/Mounting.md) | system | Host | **RW** | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **RW** | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; `next_group` taken for a new player, the filter goes into the body's CollisionGroup and the ray's body filter |
| [VRHands](../systems/VRHands.md) | system | Host | **RW** | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |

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

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/body_drive.cpp:61`](../../../src/logic/player/body_drive.cpp#L61) | **R** | setPlayerGroup puts the filter in a body's CollisionGroup |

