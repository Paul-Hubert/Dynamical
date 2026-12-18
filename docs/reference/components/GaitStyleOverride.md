---
title: "GaitStyleOverride"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/gait.h:117"
registered_as: ""
---
# GaitStyleOverride

Context variable: when `on`, every animal with an `AnimalGait` walks with this style (the debug menu's "One walk for all").

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/gait.h:117`](../../../src/logic/animals/gait.h#L117) |

## Description

`AnimalGait` copies `style` into each animal's `AnimalGait::style` every tick while `on` (the animals keep that style after it is turned off).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `on` | `bool` | false | override active |
| `style` | `GaitStyle` | GaitStyle{} | the style applied to all (17 parameters, see AnimalGait) |

## Lifecycle

Emplaced by the debug menu when it shows the Animals section (src/view/systems/debug_menu.cpp:222); never removed.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalGait](../systems/AnimalGait.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **R** | find | when `on`, its style replaces every animal's (debug menu) |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | find, emplace, get | Emplaced on first display of the Animals section; `on` and `style` edited. |

## Side effects of those systems

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/debug_menu.cpp:222`](../../../src/view/systems/debug_menu.cpp#L222) | **RW** | checkbox and sliders |

