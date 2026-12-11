---
title: "DesktopView"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/player/player.h:49"
registered_as: ""
---
# DesktopView

The desktop camera sits at this player's eyes.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/player/player.h:49`](../../../src/logic/player/player.h#L49) |

## Description

Empty tag. `PlayerViewpoint` copies the entity's Transform and PlayerView into the Camera context variable. Its presence also silences the free-flying `PlayerControl`, and the viewer's device systems (`MouseKeyboardInput`, `ControllersInput`) only write the input components of entities with it.

## Lifecycle

Emplaced by makeFPSPlayer.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ControllersInput](../systems/ControllersInput.md), [MouseKeyboardInput](../systems/MouseKeyboardInput.md), [PlayerControl](../systems/PlayerControl.md), [PlayerViewpoint](../systems/PlayerViewpoint.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ControllersInput](../systems/ControllersInput.md) | system | Host | **R** | view | Filter. |
| [MouseKeyboardInput](../systems/MouseKeyboardInput.md) | system | Host | **R** | view | Filter: the player that the window's devices drive. |
| [PlayerControl](../systems/PlayerControl.md) | system | Host | **R** | view | Presence check: a physical player owns the camera. |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | view | filter |

## Side effects of those systems

### [ControllersInput](../systems/ControllersInput.md)

- SDL game controller subsystem init/quit; opens the device.

### [MouseKeyboardInput](../systems/MouseKeyboardInput.md)

- Toggles SDL relative mouse mode and ImGui's `NoMouse` flag (global).

### [PlayerControl](../systems/PlayerControl.md)

- Toggles SDL relative mouse mode (global).

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/player_control.cpp:40`](../../../src/view/systems/player_control.cpp#L40) | **R** | PlayerControl returns early while any DesktopView exists |
| [`src/view/player_input.cpp:34`](../../../src/view/player_input.cpp#L34) | **R** | MouseKeyboardInputSys / ControllersInputSys view filter |

