---
title: "GroundPlane"
kind: system
generated: tools/gen_reference.py
class: "GroundPlaneSys"
scope: "World"
---
# GroundPlane
Makes a tilted plane through the origin the world's ground field (`std::shared_ptr<GroundField>` context variable) in preinit.
| | |
|---|---|
| Kind | system |
| Class | `GroundPlaneSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/ground_field.h:105`](../../../src/logic/agents/ground_field.h#L105), [`src/logic/agents/ground_field.cpp:120`](../../../src/logic/agents/ground_field.cpp#L120), [`src/logic/agents/ground_field.cpp:125`](../../../src/logic/agents/ground_field.cpp#L125), [`src/logic/agents/ground_field.cpp:20`](../../../src/logic/agents/ground_field.cpp#L20) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `pitch` | float | 0 | degrees about +x; positive rises toward -z (uphill for a walker heading 0) |
| `roll` | float | 0 | degrees about +z; positive rises toward +x (the walker's right) |

## Functionality

In `preinit` it `insert_or_assign`s a `PlaneField(pitch, roll)` (ground_field.h:53) as the world's `std::shared_ptr<GroundField>`. The plane's normal is `(-cos p sin r, cos p cos r, sin p)`; `density` is the signed distance under the plane, `below` returns the plane point straight under the query within the distance, `top` the plane point at (x, z). It is purely a mathematical ground for the kinematic walk (`GaitBase`, `GaitFootIK`, ...) and for heights measured by the walker; no collider is made (the IK worlds have no ground body at all, the bodies are kinematic).

`tick` is empty. In `walker_demo_terrain`, `walker_demo_terrain_view` and `ik_walk_terrain` / `ik_check_terrain` the scene replaces it with `GroundTerrain`.

## Lifecycle

### `preinit`

Sets the ground field to the tilted plane.

### `tick`

Empty.

## Expected behaviour

- `groundField(reg)` returns this plane afterwards.
- Pitch 0 and roll 0 give the level plane y = 0 (the default when no system makes a field).

## Ordering

Its work is in preinit, so it is ready before any init (AgentFactory copies the field in init). Templates `ik_world`, `ik_demo_world` (params from scene variables `pitch`, `roll`), and `common/animal_demo_world.json`: ik_walk_slope, ik_check, walker_demo_gait, animal demo scenes.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`GroundField`](../components/GroundField.md) | **W** (write) | insert_or_assign | `std::shared_ptr<GroundField>` = PlaneField |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_view` | world |
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |

## Tests

- IK.*, GAIT.* tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

