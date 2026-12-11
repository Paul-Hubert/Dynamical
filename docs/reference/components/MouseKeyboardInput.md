---
title: "MouseKeyboardInput"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/generic_input.h:42"
registered_as: ""
---
# MouseKeyboardInput

Unity's KeyboardPlayerInput: state of W, A, S, D, space, left shift, E (physical keys), the mouse motion, buttons and wheel; a GenericPlayerInput.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/generic_input.h:42`](../../../src/logic/player/generic_input.h#L42) |

## Description

Movement = normalized WASD; view = mouse counts x sensitivity (y inverted), a delta; jump = space, run = left shift, interact = E, primary/secondary = mouse buttons, control = wheel (mouse ones only while `captured`). Always active.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `keys` | `std::bitset<7>` | none | W, A, S, D, Space, LeftShift, E down |
| `mouse` | `glm::vec2` | 0 | counts moved this frame, x right, y down |
| `left` | `bool` | false | left button |
| `right` | `bool` | false | right button |
| `wheel` | `float` | 0 | notches this frame |
| `captured` | `bool` | true | the mouse is the player's, not the menus' |
| `sensitivity` | `float` | 0.0025 | radians per count |
| `last_action` | `double` | -1 | seconds of play at which the device was last used (GenericPlayerInput base): the most recent active device speaks for the player |

## Lifecycle

Emplaced by makeFPSPlayer; written each frame by the viewer's MouseKeyboardInput system (DesktopView players).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md), [LookTurn](../systems/LookTurn.md), [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [VRBody](../systems/VRBody.md) |
| **W** write | [MouseKeyboardInput](../systems/MouseKeyboardInput.md), [PlayerSpawn](../systems/PlayerSpawn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get | interact, primary, control axis (via `playerInput`) |
| [LookTurn](../systems/LookTurn.md) | system | Host | **R** | try_get | view axis, viewIsDelta (via `playerInput`) |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | movement axis, run (via `playerInput`) |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | jump (via `playerInput`) |
| [MouseKeyboardInput](../systems/MouseKeyboardInput.md) | system | Host | **W** | view | `keys`, `captured`, `mouse`, `left`, `right`, `wheel`, `last_action`. |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | try_get | movement axis, jump, run (via `playerInput`) |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | try_get | view axis (turn) (via `playerInput`) |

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

### [MouseKeyboardInput](../systems/MouseKeyboardInput.md)

- Toggles SDL relative mouse mode and ImGui's `NoMouse` flag (global).

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/generic_input.cpp:48`](../../../src/logic/player/generic_input.cpp#L48) | **R** | `playerInput(reg, entity)`: picks the ScriptedInput, else the active device with the latest last_action |
| [`src/view/player_input.cpp:34`](../../../src/view/player_input.cpp#L34) | **W** | MouseKeyboardInputSys (viewer) writes it from the Input context variable |

