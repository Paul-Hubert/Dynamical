---
title: "Torch"
kind: system
generated: tools/gen_reference.py
class: "TorchSys"
scope: "Host"
---
# Torch
A point light of the scene: one Transform + PointLight entity, optionally carried in front of the desktop camera.
| | |
|---|---|
| Kind | system |
| Class | `TorchSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/sky/sky.h:76`](../../../src/logic/sky/sky.h#L76), [`src/logic/sky/sky.cpp:153`](../../../src/logic/sky/sky.cpp#L153), [`src/logic/sky/sky.cpp:157`](../../../src/logic/sky/sky.cpp#L157), [`src/logic/sky/sky.cpp:181`](../../../src/logic/sky/sky.cpp#L181), [`src/logic/sky/sky.cpp:189`](../../../src/logic/sky/sky.cpp#L189) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `color` | [float, float, float] | [1, 0.62, 0.3] | colour of the light (`PointLight::color`); only read when an array of 3 |
| `intensity` | float | 12 | light on a surface facing it one metre away |
| `radius` | float | 18 | metres: nothing is lit beyond |
| `carried` | bool | true | true: the torch follows the desktop camera at `offset`; false: it stays at `position` |
| `offset` | [float, float, float] | [0.35, -0.25, 0.8] | metres from the camera: x to its right, y up, z ahead (carried torch) |
| `position` | [float, float, float] | [0, 0, 0] | world position of the torch (also its initial position when carried) |

## Functionality

**init** creates one entity with a `Transform` at `position` and a `PointLight` from the params. **tick**: when `carried` and the entity is still valid and there is a `Camera`, the torch's `Transform::position` becomes `camera.position + right * offset.x + cross(right, forward) * offset.y + forward * offset.z` (the camera's right, up and forward axes). **finish** destroys the entity.

The renderer's `Lights` (`src/renderer/lighting/lights.cpp`) gathers every `Transform` + `PointLight`, keeps the few nearest to the viewers as the frame's lights (set 0 binding 3), and the probes and shadowed torches of the ray traced lighting use them too.

## Lifecycle

### `init`

Creates the torch entity (`Transform`, `PointLight`).

### `tick`

Moves a carried torch to the camera offset.

### `finish`

Destroys the torch entity.

## Expected behaviour

- Exactly one `PointLight` entity per Torch system while the scene runs.
- A carried torch is at the same place relative to the view every frame (after the camera moved in an earlier system).
- Parameters with a wrong shape (e.g. `color` not 3 numbers) are ignored and the defaults kept.

## Ordering

Host pre tick, after the system that moves the camera (`CameraWalk` in `forest_torch`, `tautavel_walk_torch`), so the torch follows the camera of this frame. Scenes: `forest_torch`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | create_entity, emplace, get, destroy_entity | the torch's position, rewritten each tick when carried |
| [`PointLight`](../components/PointLight.md) | **W** (write) | emplace, destroy_entity | colour, intensity and radius from the params; the torch entity is destroyed in finish |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Camera`](../components/Camera.md) | **R** (read) | find | `position`, `forward()`, `right()` of the desktop camera |

## Side effects

- Creates one entity at init, destroys it at finish

## Scenes

| Scene | Lane |
|---|---|
| `forest_torch` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- tests/capture/lighting_torch.capture.json

## See also

- [docs/lighting.md](../../../docs/lighting.md)

