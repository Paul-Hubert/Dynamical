# Time

| | |
|---|---|
| Class | `dy::TimeSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/time.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `Input` and `UI` |

## Purpose

A game calendar left from the tile map simulation: the `Time` context variable advances at `speed * speed_modifier`
game seconds per real second (times 10, see below), with a pause key and a small speed panel, plus a frame time
window. Nothing else in the current engine reads `Time` (the sun uses `Sky`).

## Behaviour

- **preinit**: `reg.ctx().emplace<Time>()`.
- **init**, **finish**: empty.
- **tick**:
  1. If `Input::on[PAUSE]` (P key): toggles `speed_modifier` between 0 and `last_speed_modifier`, then clears the bit.
  2. ImGui window "Time" (no title bar, pinned to the top right corner by `Input::screenSize`): the date from
     `Date(time.current)` (28-day months, 4 seasons "Spring", "Summer", "Automn", "Winter"), and radio buttons
     0, 1, 3, 10, 50 for `speed_modifier`. A non-zero value is remembered in `last_speed_modifier`.
  3. `time.dt = speed * speed_modifier * dt * 10` (integer `time_t`, so the product of the double is truncated),
     `time.current += time.dt`. With the default speed 60 a real second is 600 game seconds.
  4. ImGui window "Frame time": `dt` in ms and fps.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Time` | context | RW | `ctx().emplace` in preinit, `ctx().get` |
| `Input` | context | RW | `ctx().get`: reads PAUSE and `screenSize`, clears PAUSE |

## Side effects

- Two ImGui windows ("Time", "Frame time"). `SphereView` collapses "Frame time" on first use.

## Interactions

- After `Input` and `UI`. `DebugMenu` shows the frame time too.

## Tests and scenes

No test.
