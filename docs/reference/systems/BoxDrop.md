# BoxDrop

`BoxDropSys` · [`src/logic/systems/box_drop.cpp`](../../../src/logic/systems/box_drop.cpp) · scope World · renderer no · folder [src/logic/systems](../folders/src/logic/systems/README.md)

A world system of the test scenes: in its init it drops `count` bodies on a jittered grid above the ground, every size, height, orientation and colour drawn from the world's random stream. Every `capsule_every`-th body is a capsule. It is the content of the `box_world` template used to test physics determinism and world isolation.

## Behaviour

**Constructor**: reads the params (`height` and `half_extent` as two-element arrays).

**init**

1. `cols = ceil(sqrt(count))`, `rows = ceil(count / cols)`: a grid centred on the origin with `spacing` metres between cells.
2. For body `i`, drawn in this order from [WorldRng](../components/WorldRng.md): `half` uniform in `half_extent`; x and z jitter uniform in `±0.2 x spacing`; height uniform in `height`, plus `half`; rotation a uniform angle about a uniform unit axis.
3. Creates an entity with a [Transform](../components/Transform.md) and a dynamic [RigidBody](../components/RigidBody.md) with friction 1 and restitution 0:
   - when `capsule_every > 0` and `i % capsule_every == capsule_every - 1`: a capsule of radius `0.6 x half` and half height `1.5 x half`, `angular_damping` 1 (Jolt has no rolling resistance), and a [ModelRef](../components/ModelRef.md) `models/primitives/capsule` in amber;
   - otherwise: a cube of half extent `half` and a [ModelRef](../components/ModelRef.md) `models/primitives/box.gltf` with a red channel drawn from the RNG.

**tick** does nothing. The bodies are built by [RigidBody](RigidBody.md) on its next tick.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `count` | 50 | bodies dropped |
| `spacing` | 1.4 | metres between grid cells |
| `height` | [0.5, 2] | range of the drop height above 0, metres (plus the half size) |
| `half_extent` | [0.15, 0.3] | range of the half size, metres |
| `capsule_every` | 0 | every n-th body is a capsule; 0 none |

`box_world` passes `count: ${boxes}` (50), `spacing: 2`, `height: [0.3, 1]`, `half_extent: [0.15, 0.3]`, `capsule_every: ${capsule_every}` (5).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | drop pose |
| [RigidBody](../components/RigidBody.md) | create | init | dynamic box or capsule |
| [ModelRef](../components/ModelRef.md) | create | init | primitive model and colour (the viewer reads the colour) |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [WorldRng](../components/WorldRng.md) | readwrite | init | every random draw (required) |

## Side effects

- Creates `count` entities in init. Draws from the world RNG, so the same world seed gives the same drop.

## Order and dependencies

- First in the `box_world` fixed lane, before [RigidBody](RigidBody.md) and [PhysicsStep](PhysicsStep.md); the world's `ground_flat` prefab (a [Ground](../components/Ground.md) of 24 x 1 x 24 m) catches the bodies.
- Scenes: `test_boxes`, `test_boxes_view`.

## Tests

- `S2.1 test_boxes: after 600 ticks every box rests on the ground of its world`, `S2.2 test_boxes is deterministic with 1 and 8 threads`, `S2.3 world isolation` (`tests/unit/test_boxes.cpp`).
- Captures `worlds_boxes` and `worlds_stepper` (scene `test_boxes_view`).
