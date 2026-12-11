---
title: "AnimalObservation"
kind: system
generated: tools/gen_reference.py
class: "AnimalObservationSys"
scope: "World"
---
# AnimalObservation
Observe phase: snapshots the command and order for the next window and writes the stacked observation (previous frame + current frame) and the order sensor.
| | |
|---|---|
| Kind | system |
| Class | `AnimalObservationSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:292`](../../../src/logic/animals/animal_agent.h#L292), [`src/logic/animals/animal_agent.cpp:858`](../../../src/logic/animals/animal_agent.cpp#L858), [`src/logic/animals/animal_agent.cpp:539`](../../../src/logic/animals/animal_agent.cpp#L539), [`src/logic/animals/animal_agent.cpp:185`](../../../src/logic/animals/animal_agent.cpp#L185) |

## Functionality

Snapshots the trunk position, command direction and speed, mode and head offsets: the reward of the next window is measured against them. With orders, `observeOrder` (src/logic/animals/animal_agent.cpp:185) fills the `nogail_order` sensor: head yaw / 1, head pitch / 1.1, then the mode one-hot.

When recording (demonstrations), `io.recordable` is true once the warm-up is over and the walk is not restarting; the first recordable decision of a walk starts on an empty stack (previous frame zeroed) and `recorded` counts recorded decisions.

`observeAnimal` (src/logic/animals/animal_agent.cpp:539) builds the frame (7 + 9 x segments values, in the trunk's heading frame, velocities in walk speeds): header = command velocity forward and sideways, command turn x length, the difference between the commanded and the trunk's horizontal velocity (forward, sideways), `1 - trunk height / standing height` clamped to [-1, 1], soft depth / height; then per segment its forward axis (-Z), up axis (+Y) and finite-difference origin velocity. Non-finite values become 0. The observation is the previous frame followed by the current one (stack of 2); the current frame becomes the previous.

Scenes: every animal world (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`); `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`)).

## Lifecycle

### `tick`

Snapshot, order sensor, recordable flag, stacked observation.

## Expected behaviour

- The observation layout is the body's: a 7-value header, 9 values for the trunk and for each joint's child, stacked twice (AA.3).
- The order sensor is only filled when the animal has orders and the sensor exists.

## Ordering

After `AnimalRewards@observe` (which needs the previous snapshot), before `AnimalEpisode@observe`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | writes snapshots, `previous_frame`, `recorded`; reads state and command |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | get, emplace | writes `observation`, `sensors[0].data`, `recordable`; reads `sensors` |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world@observe |
| `animal_demo_terrain` | world@observe |
| `animal_demo_view` | world@observe |
| `animal_eval` | world@observe |
| `animal_orders_eval` | world@observe |
| `animal_orders_train` | world@observe |
| `animal_stand` | world@observe |
| `animal_terrain_eval` | world@observe |
| `animal_terrain_train` | world@observe |
| `animal_terrain_view` | world@observe |
| `animal_train` | world@observe |
| `animal_view` | world@observe |
| `player_deer` | world@observe |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

