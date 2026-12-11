---
title: "CameraWalk"
kind: context
generated: tools/gen_reference.py
header: "src/view/camera_walk.h:23"
registered_as: ""
---
# CameraWalk

Where the CameraWalk system's walk is: its line, progress and whether it has started or finished.

| | |
|---|---|
| Kind | context |
| Header | [`src/view/camera_walk.h:23`](../../../src/view/camera_walk.h#L23) |

## Description

Host context variable. The line starts at `start` (x, z) and goes in `heading` (radians, the `Camera::yaw` convention: 0 toward -Z) for `distance` metres.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `start` | `glm::vec2` | (0, 0) | Start of the line (x, z, m). |
| `heading` | `float` | 0 | Direction of the line, radians as `Camera::yaw`. |
| `distance` | `float` | 0 | Length of the line (m). |
| `progress` | `float` | 0 | Metres along the line (projection of the camera position). |
| `started` | `bool` | false | False while the terrain, plants, animals and lighting load; true once routed. |
| `finished` | `bool` | false | The walk reached its end. |

## Lifecycle

Emplaced by `CameraWalkSys::preinit`; start/heading/distance set at init, the rest each tick. Nothing outside the system reads it today (tools watch the log and the profiler messages).

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [CameraWalk](../systems/CameraWalk.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **RW** | emplace, get | start, heading, distance (init); started, progress, finished (tick). |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

