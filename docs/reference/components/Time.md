---
title: "Time"
kind: context
generated: tools/gen_reference.py
header: "src/view/components/time.h:52"
registered_as: ""
---
# Time

In-game calendar clock (integer seconds) advanced by the Time system with a speed factor.

| | |
|---|---|
| Kind | context |
| Header | [`src/view/components/time.h:52`](../../../src/view/components/time.h#L52) |

## Description

Context variable of the host registry. `time_t` here is `dy::time_t` = `uint64_t`. The same header defines `Date` (`time.h:10`), a helper (not a component) that splits seconds into minutes, hours, days (28 a month), months (4 a year, named Spring, Summer, Automn, Winter) and years. Constants: `Time::minute` 60, `hour` 3600, `day` 86400, `month` 28 days, `year` 4 months. One real second at modifier 1 advances `speed * 10` = 600 game seconds. Nothing reads it besides the Time system (the sky has its own clock).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `current` | `time_t` | 0 | Game seconds since the start. |
| `speed` | `time_t` | 60 | Game seconds per real second (before the x10 of the Time system and the modifier). |
| `speed_modifier` | `time_t` | 1 | 0 (paused), 1, 3, 10 or 50 from the panel. |
| `last_speed_modifier` | `time_t` | 1 | Last non-zero modifier, restored by P. |
| `dt` | `time_t` | 0 | Game seconds added on the last frame. |

## Lifecycle

Emplaced by `TimeSys::preinit`; updated every frame by `TimeSys::tick`.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [Time](../systems/Time.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Time](../systems/Time.md) | system | Host | **RW** | emplace, get | Emplaced in preinit; `speed_modifier`, `last_speed_modifier`, `dt`, `current` updated each tick. |

## Side effects of those systems

### [Time](../systems/Time.md)

- ImGui windows `Time` and `Frame time`.

