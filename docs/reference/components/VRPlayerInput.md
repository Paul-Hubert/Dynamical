---
title: "VRPlayerInput"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/generic_input.h:92"
registered_as: ""
---
# VRPlayerInput

Unity's VRPlayerInput: the headset controllers' sticks, buttons and triggers; a GenericPlayerInput.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/generic_input.h:92`](../../../src/logic/player/generic_input.h#L92) |

## Description

Left stick walks and right stick turns, both only past half their travel (movement normalized); left stick click jumps, right A runs, left trigger primary, right trigger secondary (> 0.5), control = right stick y; no interact. Active only while focused.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `focused` | `bool` | false | a running, focused session |
| `left_stick` | `glm::vec2` | 0 |  |
| `right_stick` | `glm::vec2` | 0 |  |
| `left_stick_click` | `bool` | false |  |
| `right_primary` | `bool` | false | A on the right controller |
| `left_trigger` | `float` | 0 |  |
| `right_trigger` | `float` | 0 |  |
| `last_action` | `double` | -1 | seconds of play at which the device was last used (GenericPlayerInput base): the most recent active device speaks for the player |

## Lifecycle

Emplaced by makeVRPlayer; written each frame by VRPlayerInput.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md), [LookTurn](../systems/LookTurn.md), [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [VRBody](../systems/VRBody.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md), [VRPlayerInput](../systems/VRPlayerInput.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get | interact, primary, control axis (via `playerInput`) |
| [LookTurn](../systems/LookTurn.md) | system | Host | **R** | try_get | view axis, viewIsDelta (via `playerInput`) |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | movement axis, run (via `playerInput`) |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | jump (via `playerInput`) |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | try_get | movement axis, jump, run (via `playerInput`) |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | VR player |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | try_get | view axis (turn) (via `playerInput`) |
| [VRPlayerInput](../systems/VRPlayerInput.md) | system | Host | **W** | view | focused, sticks, left_stick_click, right_primary, triggers, last_action |

## Side effects of those systems

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [LookTurn](../systems/LookTurn.md)

_None._

### [MountSteering](../systems/MountSteering.md)

_None._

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

### [VRPlayerInput](../systems/VRPlayerInput.md)

_None._

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/generic_input.cpp:48`](../../../src/logic/player/generic_input.cpp#L48) | **R** | `playerInput(reg, entity)`: picks the ScriptedInput, else the active device with the latest last_action |

