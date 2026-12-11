---
title: "AnimalDemoChecks"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/animal_agent.h:345"
registered_as: ""
---
# AnimalDemoChecks

Quality measures of a recorded demonstration, accumulated by `AnimalChecks`.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/animal_agent.h:345`](../../../src/logic/animals/animal_agent.h#L345) |

## Description

World context variable; `json()` serialises it (with `limit_excess_deg`, `speed_ratio`, `idle/walk/run_decisions`). Written to a checks file by the train host after recording.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `ticks, decisions` | `uint64_t` | 0 | ticks and decisions measured |
| `limit_excess` | `float` | 0 | radians: furthest a joint was outside its limits |
| `limit_joint` | `int` | -1 | that joint |
| `limit_ticks` | `uint64_t` | 0 | ticks with a joint more than 0.5 degree outside |
| `axis_jump` | `float` | 0 | largest change of an observed axis value between decisions |
| `velocity_jump` | `float` | 0 | largest change of an observed velocity (walk speeds) |
| `axis_jumps` | `uint64_t` | 0 | decisions where an axis value changed by more than 0.6 |
| `heading_flips` | `uint64_t` | 0 | decisions where the trunk heading turned more than 60 degrees |
| `lowest` | `float` | 1e9 | m: lowest point of a body over the hard ground |
| `falls` | `uint64_t` | 0 | ticks the fall test would have ended the episode |
| `fall_cause, fall_segment` | `int` | 0, -1 | last such fall |
| `axis_segment, velocity_segment, lowest_segment` | `int` | -1 | segments of those maxima |
| `progress, commanded` | `double` | 0 | m along the commanded heading and asked for (recorded decisions) |
| `speed_error` | `float` | 0 | worst \|progress / commanded - 1\| over a recorded walk |
| `stretch` | `float` | 0 | m: furthest a segment's origin was from its parent's joint anchor |
| `foot_slide` | `float` | 0 | m/s: 99th percentile of planted feet speeds |
| `kind_decisions` | `uint64_t[3]` | 0 | decisions whose command stands, walks, runs |
| `idle_distance` | `double` | 0 | m covered while commanded to stand |
| `slides` | `std::vector<float>` |  | planted foot speed samples |
| `walk_progress, walk_commanded` | `double` | 0 | current walk's progress and commanded |
| `previous` | `std::vector<float>` |  | last decision's observation frame |

## Lifecycle

Emplaced by `AnimalChecks::preinit`; accumulates over the whole run (not reset per episode).

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AnimalChecks](../systems/AnimalChecks.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalChecks](../systems/AnimalChecks.md) | system | World | **RW** | emplace, get | every measure |

## Side effects of those systems

### [AnimalChecks](../systems/AnimalChecks.md)

_None._

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/animal_host.cpp:51`](../../../src/train/animal_host.cpp#L51) | **RW** | `writeAnimalChecks`: finalises foot_slide and speed_error, serialises with names |

