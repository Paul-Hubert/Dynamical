# Time

`TimeSys` · [`src/view/systems/time.cpp`](../../../src/view/systems/time.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

A game calendar clock kept from the old tile map game: the [Time](../components/Time.md) context variable, a small panel at the top right with the date and a speed choice, P to pause, and a "Frame time" window. Nothing else reads `Time`; the sun follows the `Sky` system's own clock.

## Behaviour

**preinit**: emplaces `Time` (current 0, speed 60, modifier 1).

**init**, **finish**: nothing.

**tick**:
1. `Input::PAUSE` (P) toggles `speed_modifier` between 0 and the last non-zero modifier, and is cleared.
2. ImGui window "Time" (no title bar, no resize, no move) placed at the top right (`screenSize.x - width, 0`): the date (`Date`: day of month, season name among Spring, Summer, Automn, Winter, year, h:m:s) and five radio buttons "0" to "4" setting the modifier to 0, 1, 3, 10, 50. A non-zero modifier is remembered in `last_speed_modifier`.
3. `dt = speed * speed_modifier * dt * 10` (stored as an unsigned integer: fractions of a second are dropped every frame), `current += dt`.
4. ImGui window "Frame time": frame time in ms and fps.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Time](../components/Time.md) | create | preinit | |
| [Time](../components/Time.md) | readwrite | tick | speed and date |
| [Input](../components/Input.md) | readwrite | tick | consumes `PAUSE`; `screenSize` places the panel |

## Side effects

Two ImGui windows, "Time" and "Frame time". Uses a function-static `open` flag.

## Order and dependencies

After `UI` (ImGui frame) and `Input`. Scenes: base, forest, forest_walk, forest_torch, forest_herds, forest_herds_watch, tautavel_walk, tautavel_walk_torch, vegetation_test, animals_test, animals_gait, player_fps, player_vr, player_horse, vr_roller, ik_walk_terrain, walker_terrain_view, walker_demo_terrain_view, animal_terrain_view.

## Tests

Only its place in the base list (`tests/unit/base_scene.cpp`, T2.4, with a stub).
