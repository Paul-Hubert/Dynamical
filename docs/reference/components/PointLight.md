---
title: "PointLight"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/point_light.h:9"
registered_as: "PointLight"
---
# PointLight

A torch or a fire next to a Transform; the few nearest to the viewers light the scene.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/point_light.h:9`](../../../src/logic/components/point_light.h#L9) |
| Scene name | `PointLight` |

## Description

The renderer's `Lights` gathers every `Transform` + `PointLight`, keeps the nearest to the viewers as the frame's lights (set 0 binding 3); ray traced lighting traces shadows for `shadowed_torches` of them; probes see them. Scene JSON: `color`, `intensity`, `radius` (> 0).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `color` | `glm::vec3` | (1, 0.62, 0.3) | linear RGB |
| `intensity` | `float` | 12 | light on a surface facing it one metre away |
| `radius` | `float` | 18 | metres: nothing is lit beyond |

## Lifecycle

Created by the `Torch` system (destroyed at its finish), by scene entities, or added from the debug menu.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:Lights](../systems/renderer_Lights.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) |
| **W** write | [Torch](../systems/Torch.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | view, emplace, destroy_entity | Counted; a torch is created by the button; all torch entities destroyed by the other. |
| [Torch](../systems/Torch.md) | system | Host | **W** | emplace, destroy_entity | colour, intensity and radius from the params; the torch entity is destroyed in finish |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | view | colour, intensity, radius |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view | probes within the radius are traced every frame |

## Side effects of those systems

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [Torch](../systems/Torch.md)

- Creates one entity at init, destroys it at finish

### [renderer:Lights](../systems/renderer_Lights.md)

- Writes a host-visible uniform buffer each frame

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:135`](../../../src/scene/system_registry.cpp#L135) | **RW** | JSON emplace and save |
| [`src/renderer/lighting/lights.cpp:78`](../../../src/renderer/lighting/lights.cpp#L78) | **R** | the frame's lights |
| [`src/renderer/lighting/probe_volume.cpp:454`](../../../src/renderer/lighting/probe_volume.cpp#L454) | **R** | lights seen by the probes |

