---
title: "AnimalSpawn"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/animal_agent.h:74"
registered_as: "AnimalSpawn"
---
# AnimalSpawn

Scene entity asking the world for its physical animal: which body, params and ranges, and how it moves.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/animal_agent.h:74`](../../../src/logic/animals/animal_agent.h#L74) |
| Scene name | `AnimalSpawn` |

## Description

Read once by `AnimalFactory` (the first entity with one). Scene JSON (src/logic/animals/animal_agent.cpp:1260) reads the field names below, plus `motion` (`dynamic` | `kinematic`, sets `kinematic`); `body` is required, `gait` must be walk, trot or run; unknown keys are errors (`JsonFields::finish`). Paths are under resources/ (`libraryResourceFile`); `body` may be a species id (resolved to `animals/bodies/<id>.body.json`).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `body` | `std::string` | "" (required) | body file or species id |
| `params` | `std::string` | "agents/params/animal.params.json" | AnimalParams file |
| `ranges` | `std::string` | "agents/ranges/walk_basic.json" | GaitRanges: commands, and styles of the demonstrations |
| `gait` | `std::string` | "walk" | clip the kinematic walk is made from: walk, trot or run |
| `kinematic` | `bool` | false | scene key `motion: kinematic`: the procedural walk is played on the body (demonstrations) |
| `recording` | `bool` | false | decisions are recordable (GAIL demonstrations) |
| `draw` | `bool` | false | WorldShape entities for WorldView |
| `view` | `bool` | false | no end of episode by time |
| `view_truncate` | `bool` | false | with view: episodes truncated as in training, records kept (eval) |
| `speed` | `float` | 0 | > 0: this command straight ahead, in speeds of the walk clip, instead of draws |
| `recording_decisions` | `int` | 300 | decisions per recorded walk |
| `warmup` | `float` | 2 | seconds walked before a walk is recorded (plus up to a cycle, drawn) |
| `heading` | `float` | -1 | >= 0: recorded walks start with this heading, degrees (0 looks down -z); else drawn |
| `soft_depth` | `float` | -1 | >= 0: this soft ground depth in animal heights instead of the ranges' draw |
| `orders` | `bool` | false | modes and head offsets are drawn with the commands; the `nogail_order` sensor is on; the neck may touch the ground |

## Lifecycle

Created by the scene loader in the world templates `animal_world`, `animal_orders_world`, `animal_terrain_world` (with `WalkRoutes`), `animal_demo_world`, `animal_demo_terrain_world`. Never removed; a copy is kept in `AnimalBot::spawn`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalFactory](../systems/AnimalFactory.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **R** | view, get | the first entity with one gives the body, params, ranges and flags |

## Side effects of those systems

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

