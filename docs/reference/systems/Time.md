---
title: "Time"
kind: system
generated: tools/gen_reference.py
class: "TimeSys"
scope: "Host"
---
# Time

Keeps an in-game calendar clock (`Time` context variable) advanced by a speed factor, with a pause key and a speed panel, and shows the frame time window.

| | |
|---|---|
| Kind | system |
| Class | `TimeSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:21`](../../../src/view/systems/system_list.h#L21), [`src/view/systems/time.cpp:10`](../../../src/view/systems/time.cpp#L10), [`src/view/systems/time.cpp:18`](../../../src/view/systems/time.cpp#L18) |

## Functionality

A remnant of the tile-map simulation: an integer game clock in seconds.

`preinit` emplaces `Time` (`time.cpp:10`). Every `tick` (`time.cpp:18`):

- if the `Input::PAUSE` bit (P key) is set, toggles `speed_modifier` between 0 and `last_speed_modifier`, and clears the bit (an edge, not a level);
- draws a borderless ImGui window `Time` pinned to the top-right corner (`input.screenSize.x - width`), showing the date decoded by `Date` (28-day months, 4 seasons named Spring/Summer/Automn/Winter) and radio buttons for the speed modifier (0, 1, 3, 10, 50); remembers the last non-zero modifier;
- advances `time.dt = speed * speed_modifier * dt * 10` (integer seconds, truncated; with the default `speed` 60 that is 600 game seconds per real second at modifier 1) and adds it to `time.current`;
- draws a `Frame time` window with the frame `dt` in ms and fps.

Nothing else in the engine reads `Time` today (the sky has its own clock, `Sky`).

## Lifecycle

### `preinit`

Emplaces the `Time` context variable.

### `tick`

Pause toggle, speed panel, advances `Time::current`, frame time window.

## Expected behaviour

- Pressing P toggles the clock between stopped and the last speed.
- `Time::current` never decreases.

## Ordering

After `Input` and `UI` (reads `Input`, draws ImGui). Used in `base`, `forest`, `forest_walk`, `forest_torch`, `forest_herds`, `forest_herds_watch`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `animals_test`, `animals_gait`, `player_fps`, `player_vr`, `player_horse`, `ik_walk_terrain`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_terrain_view`, `vr_roller`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Time`](../components/Time.md) | **RW** (readwrite) | emplace, get | Emplaced in preinit; `speed_modifier`, `last_speed_modifier`, `dt`, `current` updated each tick. |
| [`Input`](../components/Input.md) | **RW** (readwrite) | get | Reads and clears the `PAUSE` bit; reads `screenSize` to place its window. |

## Side effects

- ImGui windows `Time` and `Frame time`.

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |

## Tests

- Listed in the base system list test `T2.4` (`tests/unit/base_scene.cpp`)

