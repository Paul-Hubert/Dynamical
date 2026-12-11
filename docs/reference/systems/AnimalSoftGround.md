---
title: "AnimalSoftGround"
kind: system
generated: tools/gen_reference.py
class: "AnimalSoftGroundSys"
scope: "World"
---
# AnimalSoftGround
Soft ground: adds a drag force to every segment inside the soft layer over the hard ground, full sideways, a part upwards, none downwards.
| | |
|---|---|
| Kind | system |
| Class | `AnimalSoftGroundSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:312`](../../../src/logic/animals/animal_agent.h#L312), [`src/logic/animals/animal_agent.cpp:933`](../../../src/logic/animals/animal_agent.cpp#L933), [`src/logic/animals/animal_agent.cpp:920`](../../../src/logic/animals/animal_agent.cpp#L920) |

## Functionality

Skipped when not built, kinematic or `soft_depth <= 0` (the depth is drawn per episode by the reset). The hard ground (the physics ground) lies `soft_depth` under the surface the animal is meant to walk on. For each segment, `depth = soft_depth - (lowest point - ground under it)`; when positive the segment is inside the layer. `softGroundForce` (src/logic/animals/animal_agent.cpp:920) gives `-k v` with `k = soft_resistance (3) x segment mass x g x inside / walk_speed` (`inside` = depth / soft_depth in [0, 1]: scaled to the animal, the same in walk speeds for a cat and a horse) on x and z, `soft_lift` (0.25) of it upward on y only when the body moves up, nothing downward; each axis never more than what stops the body within the step (`mass / h x |v|`). The force is added to the segment's Jolt body (`AddForce`). Velocities are Jolt's (`bot.linear`) from the last sync.

Scenes: only the template `animal_world` (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer`).

## Lifecycle

### `tick`

Adds the drag forces before the physics step.

## Expected behaviour

- The layer drags more sideways than upwards and nothing downwards; the depth is in the observation and the animal can stand in it (AA.9).

## Ordering

Before `PhysicsStep` (forces apply to that step), after `AnimalDrive@act`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **R** (read) | get | soft_depth, segment states, params, body, ground |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get | `AddForce` on segment bodies |

## Side effects

- Adds forces to Jolt bodies.

## Scenes

| Scene | Lane |
|---|---|
| `animal_eval` | world |
| `animal_stand` | world |
| `animal_train` | world |
| `animal_view` | world |
| `player_deer` | world |

## Tests

- AA.9 tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

