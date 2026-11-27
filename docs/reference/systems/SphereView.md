# SphereView

| | |
|---|---|
| Class | `dy::SphereViewSys` (`src/view/sphere_view.h`, `src/view/sphere_view.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `world` (int, 0): the world shown (clamped to the worlds, also a panel slider); `distance` (5 m) and `height` (2.6 m): camera behind and above the sphere; `side` (0.5 rad): swing of the camera to the side of the motion; `smoothing` (1.5 /s): how fast the camera direction follows; `arrow_scale` (0.6 m per m/s); `camera` (true; false leaves the desktop camera to another system, no Follow checkbox); `bars` (true) |
| Runs | host pre, after `WorldStepper`; scenes `sphere_view`, `sphere_view_heuristic`, `wheel_view`, `vr_roller` (world 1, `camera: false`, `bars: false`) |

## Purpose

The viewer of the sphere roller (docs/physical-agents/sphere-roller.md): a follow camera behind one world's sphere,
a green bar for the target velocity and an orange one for the horizontal velocity, three dots that turn with the
sphere, and a "Sphere roller" panel (policy, target, speed, error, reward, decisions).

## Behaviour

- **tick** (returns without worlds, or when the world has no entity with `SphereAgent` + `Transform` + `RigidBody`;
  the first such entity is used):
  1. Position and rotation where `WorldView` draws it: `PhysicsPose` mixed with `WorldStepperState::alpha` (1
     without the stepper), else the world `Transform`. Velocity from Jolt (`PhysicsWorld::bodies().GetLinearVelocity`)
     when the body exists. Target velocity `SphereAgent::targetVelocity()`; radius `RigidBody::half_extent.x`.
  2. With Follow: wanted direction = the horizontal velocity above 0.5 m/s, else `headingDirection(agent.heading)`;
     smoothed exponentially at `smoothing`. Eye = sphere + `-direction` turned by `side` x `distance` + `height` up,
     pulled in front of static geometry (`PhysicsWorld::castStatic` from the look point, 0.3 m off the hit) and kept
     0.5 m over the ground (`groundBelow`). Writes `Camera` position, yaw, pitch looking 0.3 m above the centre.
  3. Bars: host entities (`part(i)`: created on demand with `Transform` and `ModelRenderable` of
     `resources/models/primitives/box.gltf`) from 0.15 m above the sphere, length `v * arrow_scale`, 0.09 m thick, scale
     0 when hidden or too short.
  4. Dots: three spheres-as-boxes at `rotation * (r, 0, 0)` etc., scale 0.1, hidden (0) while the camera is inside the
     sphere.
  5. Panel: collapses "Dynamical", "Worlds", "Frame time" on first use; "Sphere roller" window with, under
     `DYNAMICAL_ONNX`, the policy file and step or error of `PolicySources` for this world; the agent's speed, measured
     speed, error, `AgentIO::reward` of the world, decisions (steered or out of `max_decisions`); checkboxes Follow,
     Bars; a world slider with more than one world.
- **finish**: destroys its five part entities.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `SphereAgent` | component | R | world `view`, `get` |
| `RigidBody` | component | R | world `view`, `get`: half extent, body id |
| `PhysicsPose` | component | R | world `try_get` |
| `PhysicsWorld` | context | R | world `ctx().get`: velocity, static cast, ground |
| `AgentIO` | context | R | world `ctx().find`: reward |
| `WorldStepperState` | context | R | `ctx().find`: alpha |
| `PolicySources` | context | R | `ctx().find` (ONNX builds only) |
| `Camera` | context | RW | `ctx().find` (inside test), `ctx().get` (written with Follow) |
| `ModelManager` | context | RW | `ctx().find`: `load` of the box primitive |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `Transform` | component | RW | world: `view` / `get` (read); host: `emplace`, `get`, written (parts) |
| `ModelRenderable` | component | W | host `emplace`, `get` (tint) |

## Side effects

- Up to five host entities (bars and dots), destroyed in finish; re-created if destroyed meanwhile.
- One ImGui window; collapses three others on first use.

## Interactions

- After `WorldStepper` (this frame's ticks). `WorldView` draws the sphere itself; this system adds the markers.
- In `vr_roller` `DesktopRoller` owns the camera (`camera: false`).

## Tests and scenes

SR.18 (`tests/onnx/vr_roller.cpp`) checks its params in `vr_roller`. No test of its drawing.
