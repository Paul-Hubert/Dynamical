---
title: "Sky"
kind: context
generated: tools/gen_reference.py
header: "src/logic/sky/sky.h:16"
registered_as: ""
---
# Sky

The time of day and the place on Earth; the sun, the moon and the sky light follow from it.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/sky/sky.h:16`](../../../src/logic/sky/sky.h#L16) |

## Description

East +X, north -Z. `sunDirection`, `moonDirection`, `skyLight` (directional light, sky colours, ambient), `skyColor`, `skyRadiance` are computed from it and mirrored in `shaders/include/view.glsl`. Without a Sky system the renderer's `Lights` emplaces a default one whose sun is where the shaders had it before (default time 10.3349 h, stopped).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `time` | `float` | 10.3349 | hours, 0 to 24 |
| `day_length` | `float` | 0 | seconds of play for a day; 0: the sun is stopped (the Sky system defaults to 1440) |
| `latitude` | `float` | 42.8 | degrees (Tautavel) |
| `declination` | `float` | 14.787 | degrees: the season |

## Lifecycle

Set by the `Sky` system's constructor (`insert_or_assign`), advanced by its tick; else emplaced by `Lights`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:TreeShade](../systems/renderer_TreeShade.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md), [Sky](../systems/Sky.md), [renderer:Lights](../systems/renderer_Lights.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | find | `time`, `day_length`, `declination` sliders; `skyLight` read. |
| [Sky](../systems/Sky.md) | system | Host | **RW** | insert_or_assign, get | set in the constructor from the params; `time` advanced every tick |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **RW** | find, emplace, get | emplaced when absent (constructor); read every frame through skyLight() |
| [renderer:TreeShade](../systems/renderer_TreeShade.md) | renderer |  | **R** | find | light direction (sun or moon) through skyLight() |

## Side effects of those systems

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [Sky](../systems/Sky.md)

- Replaces any existing `Sky` context variable at construction

### [renderer:Lights](../systems/renderer_Lights.md)

- Writes a host-visible uniform buffer each frame

### [renderer:TreeShade](../systems/renderer_TreeShade.md)

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/lighting/lights.cpp:41`](../../../src/renderer/lighting/lights.cpp#L41) | **R** | skyLight of the frame (and default emplace at :21) |
| [`src/renderer/tree_shade.cpp:75`](../../../src/renderer/tree_shade.cpp#L75) | **R** | sun direction of the crown shadows |
| [`src/view/systems/debug_menu.cpp:96`](../../../src/view/systems/debug_menu.cpp#L96) | **RW** | time of day slider |

