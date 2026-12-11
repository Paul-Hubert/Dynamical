---
title: "AnimalSync"
kind: system
generated: tools/gen_reference.py
class: "AnimalSyncSys"
scope: "World"
---
# AnimalSync
After `PhysicsStep`: reads every segment's position, rotation and velocities from Jolt into the `AnimalBot`, computes finite-difference origin velocities, and moves the drawn shape entities.
| | |
|---|---|
| Kind | system |
| Class | `AnimalSyncSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:263`](../../../src/logic/animals/animal_agent.h#L263), [`src/logic/animals/animal_agent.cpp:708`](../../../src/logic/animals/animal_agent.cpp#L708), [`src/logic/animals/animal_agent.cpp:435`](../../../src/logic/animals/animal_agent.cpp#L435), [`src/logic/animals/animal_agent.cpp:313`](../../../src/logic/animals/animal_agent.cpp#L313) |

## Functionality

`syncAnimalBot` (src/logic/animals/animal_agent.cpp:435) calls `readAnimalState` (src/logic/animals/animal_agent.cpp:313: `GetPositionAndRotation`, `GetLinearVelocity`, `GetAngularVelocity` per segment body), then sets `origin_velocity[i] = (position - origin_previous) / h` when the history is valid (zero otherwise, e.g. after a teleport by the gait player), stores `origin_previous`, marks the history valid and increments `tick` and `window_ticks`.

With `draw`, every entity with `WorldShape` + `Transform` gets the world pose of its shape (segment pose times the shape's local pose) written to its `Transform` and to a `PhysicsPose` (emplaced the first time; previous pose shifted, so the viewer can interpolate).

The finite-difference velocities, not Jolt's body velocities, are what the observation, the reward (attack, rest) and the checks use: for the kinematic demonstrations they are the velocities of the procedural walk.

Scenes: every animal world, dynamic and demonstration (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`); `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`)).

## Lifecycle

### `tick`

Reads the physics state, finite differences, moves drawn shapes.

## Expected behaviour

- `bot.tick` counts physics ticks of the episode (reset to 0 by the reset).
- `origin_velocity` is zero on the tick after a teleport (`history_valid` false).

## Ordering

Directly after `PhysicsStep`; before `AnimalTask`, `AnimalTermination`, `AnimalChecks` and the observe systems, which all read the state it writes.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`WorldShape`](../components/WorldShape.md) | **R** (read) | view | with `draw`: segment and local pose |
| [`Transform`](../components/Transform.md) | **W** (write) | view | with `draw`: the shape's world pose |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | try_get, emplace | with `draw`: current and previous pose for interpolation |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | position, rotation, linear, angular, origin_previous, origin_velocity, history_valid, tick, window_ticks |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | get | body positions, rotations and velocities |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_terrain` | world |
| `animal_demo_view` | world |
| `animal_eval` | world |
| `animal_orders_eval` | world |
| `animal_orders_train` | world |
| `animal_stand` | world |
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `animal_train` | world |
| `animal_view` | world |
| `player_deer` | world |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

