---
title: "SphereView"
kind: system
generated: tools/gen_reference.py
class: "SphereViewSys"
scope: "Host"
---
# SphereView

Follows one world's rolling sphere agent with the desktop camera, draws target/velocity bars and rotation dots as host model entities, and shows a `Sphere roller` panel.

| | |
|---|---|
| Kind | system |
| Class | `SphereViewSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/sphere_view.h:17`](../../../src/view/sphere_view.h#L17), [`src/view/sphere_view.cpp:43`](../../../src/view/sphere_view.cpp#L43), [`src/view/sphere_view.cpp:76`](../../../src/view/sphere_view.cpp#L76), [`src/view/sphere_view.cpp:178`](../../../src/view/sphere_view.cpp#L178) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | Index of the world to follow (clamped). |
| `distance` | float | 5.0 | Camera distance behind the sphere (m). |
| `height` | float | 2.6 | Camera height above the sphere (m). |
| `side` | float | 0.5 | Radians the camera swings to the side of the motion. |
| `smoothing` | float | 1.5 | Rate (1/s) at which the viewing direction follows the motion. |
| `arrow_scale` | float | 0.6 | Metres of bar per m/s. |
| `camera` | bool | true | false: leaves the desktop camera alone (no Follow checkbox). |
| `bars` | bool | true | Draw the target and velocity bars. |

## Functionality

Host viewer of the sphere roller scenes (docs/physical-agents/sphere-roller.md). The constructor reads its params; `follow` starts equal to `camera`.

`tick` (`sphere_view.cpp:76`): clamps `world` to the existing worlds and takes the first entity of that world with `SphereAgent`, `Transform`, `RigidBody`. Its drawn pose is interpolated between the last two ticks with `WorldStepperState::alpha` when it has a `PhysicsPose`. The horizontal velocity comes from the Jolt body (`PhysicsWorld::bodies().GetLinearVelocity`) when the body is created; the target velocity from `SphereAgent::targetVelocity()`.

- **Follow camera** (when `follow`): the viewing direction eases (`1 - exp(-smoothing dt)`) toward the horizontal velocity (or the agent's heading below 0.5 m/s); the eye sits `distance` m behind (turned `side` rad about Y) and `height` m above; it is pulled in front of static geometry in the way (`castStatic` from the look point) and kept 0.5 m above the ground (`groundBelow`); the `Camera` aims 0.3 m above the sphere.
- **Markers**: up to five host entities (created lazily with `Transform` + `ModelRenderable` of `resources/models/primitives/box.gltf`, only when `ModelManager` exists): a green bar for the target velocity and an orange one for the horizontal velocity, from just above the sphere, `arrow_scale` m per m/s (scale 0 when `bars` is off or the vector is tiny); three white dots on the sphere's surface that turn with it, hidden when the camera is inside the sphere.
- **Panel** `Sphere roller`: policy file and step or error (`PolicySources`, ONNX builds), world index, target speed, speed, error, reward (`AgentIO` of the world), decisions (steered or out of the maximum), Follow and Bars checkboxes, a world slider. It also collapses the `Dynamical`, `Worlds` and `Frame time` windows on first use.

`finish` destroys the marker entities.

## Lifecycle

### `tick`

Reads the sphere in the chosen world, moves the camera, updates the marker entities, draws the panel.

### `finish`

Destroys the marker entities.

## Expected behaviour

- Does nothing without worlds or without a sphere agent in the world.
- With `camera` false it never writes `Camera` (another system owns it).
- Marker entities are reused across frames and removed at finish.

## Ordering

After `WorldStepper` (poses of this frame's ticks, `alpha`) and `PlayerControl`. In `vr_roller` it runs with `camera` false after DesktopRoller. Scenes: `sphere_view`, `sphere_view_heuristic`, `wheel_view`, `vr_roller`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **R** (read) | view, get | World registry: `targetVelocity()`, `heading`, `speed`, `decisions`, `max_decisions`, `steered`. |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, get, emplace, create_entity, destroy_entity | World: sphere pose (read). Host: marker entities created and positioned. |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | World: `half_extent.x` (radius), `created()`, `body` id. |
| [`PhysicsPose`](../components/PhysicsPose.md) | **R** (read) | try_get | World: previous/current pose for interpolation. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **RW** (readwrite) | emplace, get, create_entity, destroy_entity | Host marker entities: model and per-frame tint. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | The followed world. |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | get | World context: body velocity, `castStatic`, `groundBelow`. |
| [`WorldStepperState`](../components/WorldStepperState.md) | **R** (read) | find | `alpha`. |
| [`Camera`](../components/Camera.md) | **RW** (readwrite) | get, find | Written when following; read to hide the dots from inside. |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | find | World context: `reward`. |
| [`PolicySources`](../components/PolicySources.md) | **R** (read) | find | Host context (ONNX builds): the policy loaded for this world. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | find | Loads the box primitive; `load` adds the model to its cache (and creates its model entity) on first use. |

## Side effects

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

## Scenes

| Scene | Lane |
|---|---|
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `vr_roller` | host.pre |
| `wheel_view` | host.pre |

## Tests

- SR.18 (`tests/onnx/vr_roller.cpp`)

## See also

- [docs/physical-agents/sphere-roller.md](../../physical-agents/sphere-roller.md)

