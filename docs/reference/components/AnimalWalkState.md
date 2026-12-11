---
title: "AnimalWalkState"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/animal_agent.h:321"
registered_as: ""
---
# AnimalWalkState

The procedural walk (and run) played on a kinematic animal for the demonstrations.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/animal_agent.h:321`](../../../src/logic/animals/animal_agent.h#L321) |

## Description

World context variable emplaced by `AnimalGaitPlayer::init`. When `ready` is false, `problem` says why (no animal, not kinematic, no such clip, gait not readable). With ranges that run, a recorded walk is a run end to end or has none (the gaits are not blended); with ranges that stand, a walk blends to the standing pose as its command halts.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `walk` | `GaitWalk` |  | the walk (or trot / run) clip's procedural walk: species, gait model, transform, Animal, AnimalGait, pose, walker |
| `run` | `GaitWalk` |  | the run clip's walk when `has_run` |
| `has_run` | `bool` | false | the run is set up (gait walk, ranges run, body has a run speed and clip) |
| `running` | `bool` | false | the current recorded walk is a run |
| `blended` | `std::vector<glm::mat4>` |  | scratch: model-space joints blended toward standing |
| `plane` | `std::shared_ptr<GroundField>` | null | a PlaneField given to the bot when the world has no ground field |
| `ready` | `bool` | false | the walk is playable |
| `problem` | `std::string` |  | why not |
| `bind` | `AnimalBodyBind` |  | bind and standing pose of the skeleton for the body |

## Lifecycle

Emplaced in `AnimalGaitPlayer::init`, lives with the world.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalChecks](../systems/AnimalChecks.md) |
| **RW** readwrite | [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalChecks](../systems/AnimalChecks.md) | system | World | **R** | find | the gait's planted feet |
| [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) | system | World | **RW** | emplace, get | the walk, the run, blended pose, bind, plane, ready/problem |

## Side effects of those systems

### [AnimalChecks](../systems/AnimalChecks.md)

_None._

### [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md)

- Reads the species files (`resources/animals/species/<id>.json` / `.bin`) from disk at init.
- Moves Jolt kinematic bodies.
- Logs errors when the walk cannot be set up.
- Consumes `WorldRng`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/animal_host.cpp:31`](../../../src/train/animal_host.cpp#L31) | **R** | `animalDemoProblem`: reports `problem` when not ready |

