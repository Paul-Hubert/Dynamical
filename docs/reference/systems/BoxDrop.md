---
title: "BoxDrop"
kind: system
generated: tools/gen_reference.py
class: "BoxDropSys"
scope: "World"
---
# BoxDrop
World init system of the test scenes: drops a grid of random boxes (and optionally capsules) above the ground with the world RNG.
| | |
|---|---|
| Kind | system |
| Class | `BoxDropSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/systems/box_drop.h:14`](../../../src/logic/systems/box_drop.h#L14), [`src/logic/systems/box_drop.cpp:12`](../../../src/logic/systems/box_drop.cpp#L12), [`src/logic/systems/box_drop.cpp:20`](../../../src/logic/systems/box_drop.cpp#L20) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `count` | int | 50 | bodies dropped |
| `spacing` | float | 1.4 | metres between grid columns/rows (jitter of +-0.2 spacing) |
| `height` | [float, float] | [0.5, 2] | range of the drop height of a body's bottom above y = 0 |
| `half_extent` | [float, float] | [0.15, 0.3] | range of the box half size |
| `capsule_every` | int | 0 | every n-th body is a capsule (0: boxes only) |

## Functionality

Only `init` does anything (tick is empty). It lays `count` bodies on a centred grid of `ceil(sqrt(count))` columns, `spacing` apart, and draws from the world's `WorldRng`, in this order per body: the half size (uniform in `half_extent`), an X and Z jitter of up to `0.2 * spacing`, the height (uniform in `height`, plus the half size), and a random orientation (angle uniform in [0, 2pi) about `unitSphere()`). Each body is an entity with `Transform`, a dynamic `RigidBody` (friction 1, restitution 0) and a `ModelRef`:
- every `capsule_every`-th body (index `i % n == n - 1`) is a capsule of radius `0.6 * half` and half height `1.5 * half`, angular damping 1 (Jolt has no rolling resistance), drawn with `models/primitives/capsule` in yellow;
- the others are cubes of `half` with `models/primitives/box.gltf`, a blue tinted by one more RNG draw.
Bodies are created by `RigidBody` on its next tick and simulated by `PhysicsStep`.

## Lifecycle

### `init`

Creates `count` entities with `Transform`, `RigidBody` and `ModelRef`, drawing sizes, positions and orientations from `WorldRng`.

## Expected behaviour

- Same world seed -> same bodies (positions, sizes, orientations, colours); different world seeds differ (S2.3).
- After about 600 ticks every box rests on the template's ground (S2.1).
- With `capsule_every` = n, bodies n-1, 2n-1, ... are capsules.

## Ordering

World fixed lane, listed before `RigidBody` and `PhysicsStep` in `common/box_world.json` (its init runs after the template entities, e.g. the `ground_flat` Ground, exist). Used by `worlds`/box scenes and the `worlds_boxes` capture.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | drop position and random orientation |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | dynamic box or capsule, friction 1, restitution 0 |
| [`ModelRef`](../components/ModelRef.md) | **W** (write) | emplace | primitive model and colour for the viewer (`WorldView`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | every random draw (sizes, jitter, heights, orientations, colours) |

## Side effects

- Creates `count` entities at init
- Consumes the world RNG stream

## Scenes

| Scene | Lane |
|---|---|
| `test_boxes` | world |
| `test_boxes_view` | world |

## Tests

- S2.1-S2.3 tests/unit/test_boxes.cpp
- tests/capture/worlds_boxes.capture.json
- tests/capture/worlds_stepper.capture.json

## See also

- [docs/physical-agents/scenes.md](../../../docs/physical-agents/scenes.md)

