---
title: "AnimalChecks"
kind: system
generated: tools/gen_reference.py
class: "AnimalChecksSys"
scope: "World"
---
# AnimalChecks
Measures the quality of a recorded demonstration (joint-limit excess, lowest point, would-be falls, stretch, foot slide, observation jumps, heading flips, speed error, command kinds) into the `AnimalDemoChecks` context variable.
| | |
|---|---|
| Kind | system |
| Class | `AnimalChecksSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:345`](../../../src/logic/animals/animal_agent.h#L345), [`src/logic/animals/animal_agent.h:371`](../../../src/logic/animals/animal_agent.h#L371), [`src/logic/animals/animal_agent.cpp:1098`](../../../src/logic/animals/animal_agent.cpp#L1098), [`src/logic/animals/animal_agent.cpp:1102`](../../../src/logic/animals/animal_agent.cpp#L1102) |

## Functionality

`preinit` emplaces `AnimalDemoChecks`. `tick` is skipped while not built, warming up or restarting. Per tick: the worst `limitExcess` of every joint (from `jointAngles` of the parent and child rotations; ticks with more than 0.5 degree counted), the lowest point of every segment over the hard ground (`lowest`, its segment), the fall test (`fallen`, counted in `falls` though nothing dies), and with a ready walk the stretch (distance between a segment's origin and where its parent's joint anchor puts it) and the horizontal speed of every planted foot (planted for at least 0.05 s), whose 99th percentile becomes `foot_slide` every 256 ticks once 64 samples exist.

On the last tick of each decision window (before the observe phase, so the snapshot is still the last decision's): progress along the snapshot direction and commanded distance while recording (a walk's speed error `|progress/commanded - 1|` kept as the worst over walks when not recording), the observation frame (`observeAnimal`) compared with the previous decision's: the largest jump of an axis value and of a velocity value (with their segments), decisions where an axis changed by more than 0.6 (`axis_jumps`), heading flips over 60 degrees; and the decision counted under its command kind (stand / walk / run) with the distance covered while commanded to stand.

The train host (`TrainHost::writeAnimalChecks`, src/train/animal_host.cpp:49) finalises `foot_slide` and `speed_error` and writes `json()` plus names.

Scenes: `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`).

## Lifecycle

### `preinit`

Emplaces `AnimalDemoChecks`.

### `tick`

Per-tick and per-decision measurements.

## Expected behaviour

- Over a recorded walk the limits hold, the heading never flips and the speed ratio is the commanded one (AA.6, AA.7, AA.11); the kinematic walk never triggers the fall test across its ranges (AA.5).

## Ordering

After `PhysicsStep` and `AnimalSync`, before `AnimalRewards@observe` (relies on the snapshot of the last decision).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalDemoChecks`](../components/AnimalDemoChecks.md) | **RW** (readwrite) | emplace, get | every measure |
| [`AnimalBot`](../components/AnimalBot.md) | **R** (read) | get | segment states, snapshots, command, recorded, warm_left, demo_restart, body, ranges |
| [`AnimalWalkState`](../components/AnimalWalkState.md) | **R** (read) | find | the gait's planted feet |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `tick`, `decision_period`, `dt` |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_terrain` | world |
| `animal_demo_view` | world |

## Tests

- AA.5, AA.6, AA.7, AA.11 tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

