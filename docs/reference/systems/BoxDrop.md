# BoxDrop

| | |
|---|---|
| Class | `dy::BoxDropSys` (`src/logic/systems/box_drop.h`, `src/logic/systems/box_drop.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope World, needs renderer no |
| Params | `count` (int, 50): bodies; `spacing` (float, 1.4): metres between grid cells; `height` ([float, float], [0.5, 2]): range of the drop height of the bottom; `half_extent` ([float, float], [0.15, 0.3]): range of the half size; `capsule_every` (int, 0): every n-th body is a capsule, 0 none |
| Runs | world fixed lane (template `box_world`: first, before `RigidBody` and `PhysicsStep`); only its `init` does anything |

## Purpose

The physics test scene's content: a grid of boxes and capsules dropped onto the world's ground, all drawn from the
world RNG so that each world of `test_boxes` differs and a seed repeats.

## Behaviour

**Constructor**: reads the params (`height` and `half_extent` as two-element arrays when present).

**init**: `cols = max(1, ceil(sqrt(count)))`, `rows = ceil(count / cols)`. For body i, in order, from the `WorldRng`:

1. `half` uniform in `half_extent`.
2. Position: grid cell `(i % cols, i / cols)` centred on the origin times `spacing`, jittered by up to ±20 % of
   `spacing` in x and z; y = uniform in `height` + `half`.
3. Rotation: an angle uniform in [0, 2π) about a uniform direction on the sphere.
4. A new entity with `Transform` and a dynamic `RigidBody` (friction 1, restitution 0).
   - Every `capsule_every`-th body (when > 0): a capsule of radius `0.6 half` and half height `1.5 half`, angular
     damping 1 (Jolt has no rolling resistance), `ModelRef { "models/primitives/capsule", orange }`.
   - Otherwise a cube of half size `half`, `ModelRef { "models/primitives/box.gltf", blue with a random red }`.

The draws happen in a fixed order, so the bodies depend only on the world seed and the params.

**tick**: nothing.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `WorldRng` | context | RW | get, draws |
| `Transform` | component | W | create_entity, emplace |
| `RigidBody` | component | W | emplace |
| `ModelRef` | component | W | emplace |

## Side effects

- Creates `count` entities in init. Their Jolt bodies are made by `RigidBody` on the first tick.

## Interactions

- Needs a ground (`Ground` from the `ground_flat` prefab in `box_world`) and `RigidBody` + `PhysicsStep` in the lane.
- `WorldView` draws the bodies in `test_boxes_view` through their `ModelRef`.

## Tests and scenes

`S2.1`, `S2.2`, `S2.3` (`tests/unit/test_boxes.cpp`); captures `tests/capture/worlds_boxes.capture.json` and
`worlds_stepper.capture.json`.
