# RigidBody

`RigidBodySys` · [`src/physics/physics_sys.cpp`](../../../src/physics/physics_sys.cpp) · scope Both · renderer no · folder [src/physics](../folders/src/physics/README.md)

Turns components into Jolt bodies: every [RigidBody](../components/RigidBody.md) next to a [Transform](../components/Transform.md) gets a body the first tick it is seen, every [Ground](../components/Ground.md) and [HeightField](../components/HeightField.md) a static body, and each body is removed when its component or entity goes away. It runs on the host (with [Physics](Physics.md)) and in simulation worlds (with [PhysicsStep](PhysicsStep.md)).

## Behaviour

**preinit**: takes the registry's [PhysicsWorld](../components/PhysicsWorld.md) (`physicsWorld()` emplaces one with the default config when there is none; worlds already have theirs from the template), makes sure [PhysicsStats](../components/PhysicsStats.md) exists, and connects to `on_destroy<RigidBody>`, `on_destroy<Ground>` and `on_destroy<HeightField>`.

**init**: creates the static geometry (`createGrounds`) before the first tick, so world systems can place bodies on the ground in their own init.

**createGrounds** (init and every tick, for components not created yet):

- `Ground`: a static `BoxShape` of half extents `max(size / 2, 0.001)`, centred at `(0, top_y - half.y, 0)`, with the ground's friction and restitution, on the STATIC layer, not activated.
- `HeightField`: when `wave_list` is empty, draws the waves (`drawWaves`): `waves` plane waves with wavelengths log-uniform in `wavelength`, uniform direction and phase, amplitude `wave_slope / k`. The seed is `seed`, or one draw of the world's [WorldRng](../components/WorldRng.md) engine when it is 0 (and the context has one). It samples the heights on a `samples x samples` grid of `spacing` metres centred on the origin and builds a static `HeightFieldShape`.
- Each body id is written back into the component. When a body was added, `OptimizeBroadPhase()` runs once. A failure (Jolt out of bodies, invalid height field) logs a warning and leaves the component uncreated, so it is retried next tick.

**tick**: `createGrounds()`, then for each `(Transform, RigidBody)` whose body is not created:

- Shape: `Sphere` of radius `half_extent.x`; `Capsule` of half height `half_extent.y` and radius `half_extent.x` (along local Y); `Box` of `half_extent` (each at least 0.001) with a convex radius of `min(0.05, half the smallest half extent)`. A non-zero `offset` wraps it in a `RotatedTranslatedShape`.
- Motion and layer: `Static` on the STATIC layer, `Dynamic` and `Kinematic` on the MOVING layer.
- Settings: position and normalised rotation from the Transform; friction, restitution, angular damping from the component; sleeping as the world's `PhysicsConfig::allow_sleeping`; user data `entity + 1` (0 means no entity). Dynamic only: `lock_rotation` allows translation only; `mass > 0` overrides the mass (inertia scaled to it); `initial_velocity` and `initial_angular_velocity`; `LinearCast` motion quality (thrown objects do not tunnel through thin terrain triangles); enhanced internal edge removal (smooth sliding over terrain triangle edges).
- The body is created and added (activated unless static) and its id stored in `RigidBody::body`. Dynamic bodies get a [PhysicsPose](../components/PhysicsPose.md) with both poses equal to the Transform.
- When the shape is invalid or Jolt is out of bodies, a warning is logged and the `RigidBody` component is removed, so it is not retried every frame.

Fields changed after creation are not applied; remove and re-add the component to rebuild a body.

**on_destroy** (signal) of `RigidBody`, `Ground`, `HeightField`: removes and destroys the Jolt body and resets the id. This covers both `remove<RigidBody>` and destroying the entity.

**finish**: disconnects the signals, then removes and destroys every height field, ground and rigid body body, resetting their ids. The destructor disconnects too.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [RigidBody](../components/RigidBody.md) | readwrite | tick, finish | builds the body from its fields, writes `body` |
| [RigidBody](../components/RigidBody.md) | remove | tick | invalid shape or Jolt out of bodies |
| [RigidBody](../components/RigidBody.md) | observe | signal | `on_destroy`: body removed |
| [Transform](../components/Transform.md) | read | tick | initial pose |
| [PhysicsPose](../components/PhysicsPose.md) | create | tick | dynamic bodies |
| [Ground](../components/Ground.md) | readwrite, observe | init, tick, signal | static box, body id |
| [HeightField](../components/HeightField.md) | readwrite, observe | init, tick, signal | waves, static height field, body id |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | create, readwrite | preinit | the body interface every body goes through |
| [PhysicsStats](../components/PhysicsStats.md) | create | preinit | emplaced when missing |
| [WorldRng](../components/WorldRng.md) | readwrite | init, tick | seeds a height field whose `seed` is 0 (optional) |

## Side effects

- Creates, adds, removes and destroys Jolt bodies; rebuilds the broad phase after static geometry is added.
- Removes `RigidBody` components it cannot build.
- Warnings in the log: `Physics : invalid shape`, `out of bodies`, `invalid height field`.

## Order and dependencies

- Host: in the pre list after the systems that create bodies or write Transforms of kinematic bodies (players, `BoxThrower`, `VRControl`), and before [TerrainColliders](TerrainColliders.md) and [Physics](Physics.md), so a new body exists before the step that needs its terrain.
- Worlds: first or near the first of the `fixed` lane (`RigidBody`, then the factories, then [PhysicsStep](PhysicsStep.md)). In `box_world` it comes after [BoxDrop](BoxDrop.md), whose bodies it builds on the first tick.
- Scenes (host): `base`, `forest`, `forest_herds`, `player_deer`, `player_fps`, `player_horse`, `player_vr`, `vegetation_test`, `vr_roller`. World templates: `animal_demo_terrain_world`, `animal_demo_world`, `animal_orders_world`, `animal_terrain_world`, `animal_world`, `box_world`, `humanbot_terrain_world`, `humanbot_world`, `ik_demo_world`, `ik_world`, `rig_world`, `sandbox_world`, `sphere_world`, `sphere_world_hills`.

## Tests

- `S2.1`, `S2.2`, `S2.3` (`tests/unit/test_boxes.cpp`): boxes rest on the ground, determinism across thread counts, world isolation.
- `S2.4` (`tests/unit/friction_combine.cpp`): friction combine on an incline.
- `Worlds: clock and phases and physics and seeds from the template` (`tests/unit/world.cpp`).
- `T2.4 base system list` (`tests/unit/base_scene.cpp`), `PLAYER.*` (`tests/unit/player.cpp`), `MOUNT.*` (`tests/unit/mount.cpp`), `SR.*` (`tests/unit/sphere_roller.cpp`), scene loader tests (`tests/unit/scene_loader.cpp`, `tests/unit/run_args.cpp`).
- Captures `worlds_boxes`, `worlds_stepper` (`test_boxes_view`), `player_*`.
