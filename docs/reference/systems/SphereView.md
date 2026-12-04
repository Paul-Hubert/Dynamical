# SphereView

`SphereViewSys` · [`src/view/sphere_view.cpp`](../../../src/view/sphere_view.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The view of the sphere roller scenes (docs/physical-agents/sphere-roller.md): a follow camera behind the sphere of one world, a green bar for the target velocity and an orange one for the sphere's horizontal velocity, three white dots that turn with the sphere, and a panel with the policy, target, speed, error, reward and decisions.

## Behaviour

**Constructor**: reads the parameters; the "Follow" toggle starts as `camera`.

**tick** (nothing without `Worlds`, with no world, or without an entity with `SphereAgent`, `Transform` and `RigidBody` in the world):
1. `world` is clamped to the worlds there are; the first such entity of that world is the sphere.
2. Position and rotation: between the last two ticks with `WorldStepperState::alpha` when the entity has a `PhysicsPose`, else its `Transform`. Velocity from the Jolt body when created. Radius = `half_extent.x`.
3. Follow camera (when `camera` and Follow): the wanted direction is the horizontal velocity above 0.5 m/s, else the agent's heading; eased by `smoothing`; the eye is `distance` behind (swung `side` radians about the vertical) and `height` up, looking 0.3 m above the centre. `PhysicsWorld::castStatic` from the look point pulls the eye in front of static geometry; `groundBelow` keeps it 0.5 m over the ground.
4. Bars from `r + 0.15` m above the centre: target velocity (`targetVelocity()`), and horizontal velocity 8 cm higher, `arrow_scale` metres per m/s, 9 cm thick; scale 0 when `bars` is off or the bar is under 1 mm.
5. Three dots of 10 cm at `rotation x (r, 0, 0)`, `(0, r, 0)`, `(0, 0, r)` from the centre; scale 0 when the camera is inside the sphere (a player standing on a big one).
6. Panel: collapses "Dynamical", "Worlds" and "Frame time" on their first use, then window "Sphere roller" at (10, 10), 55 % opaque: policy file and step (ONNX builds, from `PolicySources`) or its error, world index, target speed, speed, error, reward (when the world has an `AgentIO`), decision count (or "steered"), Follow (only with `camera`), Bars, and a World slider with more than one world.

The five marker entities (box primitive) are created on first use and recreated if destroyed.

**finish**: destroys the five marker entities.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world whose sphere is shown |
| `distance` | 5 | metres behind |
| `height` | 2.6 | metres up |
| `side` | 0.5 | radians the camera swings to the side of the motion |
| `smoothing` | 1.5 | 1/s, how fast the camera direction follows |
| `arrow_scale` | 0.6 | metres of bar per m/s |
| `camera` | true | false: leave the desktop camera alone (another system owns it) |
| `bars` | true | draw the bars |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, write | tick | host markers |
| [ModelRenderable](../components/ModelRenderable.md) | create, write | tick | host markers: box, tint |
| [SphereAgent](../components/SphereAgent.md) | read | tick | world: target, heading, decisions |
| [Transform](../components/Transform.md) | read | tick | world: sphere pose |
| [RigidBody](../components/RigidBody.md) | read | tick | world: radius, body id |
| [PhysicsPose](../components/PhysicsPose.md) | read | tick | world: interpolation |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | |
| [WorldStepperState](../components/WorldStepperState.md) | read | tick | optional: alpha |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | world: velocity, casts for the camera |
| [AgentIO](../components/AgentIO.md) | read | tick | world, optional: reward |
| [PolicySources](../components/PolicySources.md) | read | tick | ONNX builds, optional |
| [Camera](../components/Camera.md) | read, write | tick | written while following; read to hide the dots |
| [ModelManager](../components/ModelManager.md) | readwrite | tick | box primitive |

## Side effects

ImGui window "Sphere roller"; collapses three engine windows the first time. Five host entities, destroyed at finish.

## Order and dependencies

After `WorldStepper` and `PlayerControl` (overrides the camera), `ModelWatcher` before them. `WorldView` (post) draws the sphere itself. Scenes: sphere_view, sphere_view_heuristic, wheel_view, vr_roller (world 1, `camera: false`, `bars: false`: DesktopRoller owns the camera there).

## Tests

`tests/onnx/vr_roller.cpp` (SR.18: its params in vr_roller). Videos: `tools/sphere_video.py`.
