# RigidBody

| | |
|---|---|
| Class | `dy::RigidBodySys` (`src/physics/physics_sys.h`, `src/physics/physics_sys.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope Both, needs renderer no |
| Params | none |
| Runs | host pre (before `TerrainColliders` and `Physics`) or world fixed lane, Every phase (before `WorldTerrain` and `PhysicsStep`, after the systems that emplace bodies) |

## Purpose

Turns `RigidBody`, `Ground` and `HeightField` components into Jolt bodies of the registry's `PhysicsWorld`, and
removes those bodies when the component is removed or the entity destroyed. It is the only place where component
bodies are created.

## Behaviour

**preinit**: gets the registry's `PhysicsWorld` through `physicsWorld(reg)` (a world already has one from its template;
on the host the first physics system emplaces one with the default config), ensures `PhysicsStats` exists, and connects
`on_destroy` hooks for `RigidBody`, `Ground` and `HeightField` (EnTT emits them on component removal and on entity
destruction).

**init**: `createGrounds()`, so that static ground exists before the other systems' `init` place bodies on it (agent
spawns query `groundBelow`).

`createGrounds()`:

- Each `Ground` without a body: a static `BoxShape` of half extents `max(size / 2, 0.001)` at `(0, top_y - half.y, 0)`,
  static layer, friction / restitution from the component, added without activation. Out of bodies: a warning, the
  ground stays without a body and is tried again on the next tick.
- Each `HeightField` without a body: if `wave_list` is empty its waves are drawn (`drawWaves`, `src/physics/height_field.cpp`)
  from `seed`, or from one draw of the world's `WorldRng` when `seed` is 0 (the RNG is only read when it exists);
  `sampleHeights` gives the `samples²` heights, centred on the origin; a Jolt `HeightFieldShape` is created (an error
  logs a warning) and added as a static body.
- When anything was added, `PhysicsSystem::OptimizeBroadPhase()` once.

**tick**:

1. `createGrounds()` (grounds emplaced after init).
2. For every `Transform` + `RigidBody` whose body is not created:
   - Shape: `Sphere` radius `half_extent.x`; `Capsule` half height `half_extent.y`, radius `half_extent.x`; `Box` half
     extents `half_extent` with a convex radius of at most half the smallest extent. Every size is clamped to at least
     0.001. A non-zero `offset` wraps it in a `RotatedTranslatedShape`.
   - Motion and layer: `Static` on the static layer, `Dynamic` and `Kinematic` on the moving layer.
   - Settings: position and normalised rotation from the `Transform`, friction, restitution, angular damping,
     `mAllowSleeping` from the world's `PhysicsConfig::allow_sleeping`, user data = entity integral + 1 (`bodyEntity`
     reads it back). Dynamic bodies also get: translation only DOFs when `lock_rotation`, a mass override with
     calculated inertia when `mass > 0`, the initial linear and angular velocities, `LinearCast` motion quality and
     enhanced internal edge removal.
   - Created and added (activated unless static); the id goes in `RigidBody::body`. A dynamic body gets a
     `PhysicsPose` with both poses at the `Transform` (`emplace_or_replace`).
   - A shape error or Jolt running out of bodies logs a warning, and the `RigidBody` is removed from the entity so that
     it is not retried every frame.

**on_destroy hooks**: remove and destroy the Jolt body of the component when it was created, and reset its id.

**finish**: disconnects the hooks, then removes and destroys the bodies of every `HeightField`, `Ground` and
`RigidBody` still present and resets their ids. The destructor disconnects the hooks again.

Invariants: a created body always belongs to exactly one live component; `RigidBody::body` is valid only while the body
is in the `PhysicsWorld`. Static geometry does not move after creation; changing a component's fields after its body is
made has no effect (remove and emplace it again).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | `physicsWorld()` (find or emplace), body creation and removal |
| `PhysicsStats` | context | W | emplaced when absent |
| `WorldRng` | context | RW | find, one draw for a height field of seed 0 |
| `Transform` | component | R | view |
| `RigidBody` | component | RW | view, body id written, remove on failure, on_destroy hook |
| `Ground` | component | RW | view, body id written, on_destroy hook (get) |
| `HeightField` | component | RW | view, waves and body id written, on_destroy hook (get) |
| `PhysicsPose` | component | W | emplace_or_replace on dynamic bodies |

## Side effects

- Jolt bodies created, added, removed and destroyed; broad phase optimised after static geometry is added.
- Warnings: `Physics : invalid shape`, `Physics : invalid height field`, `Physics : out of bodies` (for the ground, the
  height field, or a body).

## Interactions

- Host: before `TerrainColliders` (which only builds around created dynamic bodies) and `Physics` (which steps them).
- Worlds: before `WorldTerrain` and `PhysicsStep`; a body emplaced by a system in the same tick after `RigidBody` gets
  its Jolt body on the next tick.
- `BoxDrop`, the player and agent factories emplace `RigidBody`; scenes emplace `Ground` / `HeightField` through
  prefabs.

## Tests and scenes

`S2.1`, `S2.2`, `S2.3` (`tests/unit/test_boxes.cpp`), `S2.4` (`tests/unit/friction_combine.cpp`), the world tests of
`tests/unit/world.cpp`, `T2.1`/`T2.2` (`tests/unit/jolt_runtime.cpp`), and every physics test built on it
(`PLAYER.*`, `MOUNT.*`, `SR.*`, `TW.*`, `AA.*`).
