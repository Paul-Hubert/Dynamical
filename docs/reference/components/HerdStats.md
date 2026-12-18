---
title: "HerdStats"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/herd.h:79"
registered_as: ""
---
# HerdStats

Context variable written by `Herds` every tick: counts of herds and animals and a `HerdInfo` per herd.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/herd.h:79`](../../../src/logic/animals/herd.h#L79) |

## Description

`HerdInfo` (src/logic/animals/herd.h:69): `cell` (the world cell of the herd), `kind` (name of its kind), `centre` (mean of its animals' positions on the ground, world m), `extent` (radius around the centre holding them, m), `animals`, `travelling`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `herds` | `uint32_t` | 0 | herds alive |
| `animals` | `uint32_t` | 0 | members |
| `moving` | `uint32_t` | 0 | members walking |
| `travelling` | `uint32_t` | 0 | herds on their way to another place |
| `list` | `std::vector<HerdInfo>` | empty | one per herd |

## Lifecycle

Emplaced by `Herds` in preinit, reset and filled every tick.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md), [HerdWatch](../systems/HerdWatch.md) |
| **W** write | [Herds](../systems/Herds.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | Live herds (`list`: centre, cell, kind, animals) to look at. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Herd statistics. |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | find | the list of herds, their centres, extents and kinds |
| [Herds](../systems/Herds.md) | system | Host | **W** | emplace, get | rebuilt every tick |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/debug_menu.cpp:217`](../../../src/view/systems/debug_menu.cpp#L217) | **R** | herd counts in the Animals section |
| [`src/view/camera_walk.cpp:275`](../../../src/view/camera_walk.cpp#L275) | **R** | `CameraWalk` turns toward the nearest herd |

