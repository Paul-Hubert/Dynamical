# AnimalGait

| | |
|---|---|
| Class | `dy::AnimalGaitSys` (`src/logic/animals/gait.h`, `src/logic/animals/gait.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, right after `AnimalAnimation` (it modifies the pose that system wrote) |

## Purpose

The procedural walk of animals with an `AnimalGait` component: whenever such an animal plays a walk, trot or run clip,
its pose is the clip played in place, with the body bent along the curve of its path, banked into turns, lowered in
soft ground, and its feet planted on the ground through the inverse kinematics of the legs. It also sets the clip's
playback rate so that the steps match the speed over the ground.

## Behaviour

- **preinit**: storages of `AnimalGait`, `Animal`, `AnimalPose`, `Transform`; emplaces `GaitModels` when missing.
- **init**: the ground is the `std::shared_ptr<GroundField>` context variable, else a `TerrainField` over the
  `std::shared_ptr<TerrainGenerator>` with its own `MarchingCubes`, else a `PlaneField` (y = 0).
- **tick(dt)** (`dt` clamped to 0.1 s), for every entity with `Transform`, `Animal`, `AnimalGait`, `AnimalPose`:
  1. Skips entities whose species is not loaded.
  2. With a `GaitStyleOverride` context variable that is `on`, its style replaces the component's.
  3. When the current clip is of kind walk, trot or run, its `GaitModel` comes from `GaitModels::get` (analysed once
     per species and clip by `analyseGait`: legs, stance phases, sole heights, swing curve, the clip's speed and
     period). Otherwise, or when the model is not valid, the component is reset (`model = -1`, `weight = 0`,
     `started = false`) and the clip's pose is left as is.
  4. A change of gait clip restarts the walk (feet placed again where the body is) with `weight` 0; `weight` then
     rises to 1 over 0.3 s, blending the clip into the procedural pose.
  5. Rate: the stride is `max(model.speed, 0.05 * height) * period * scale * style.stride`; the period is the
     stride over the measured speed, clamped to 0.55 to 1.8 of the clip's period, and `Animal::rate = model.period /
     gait.period` (applied by `AnimalAnimation` on the next frame).
  6. `proceduralWalk()`: measures speed and turn from how the `Transform` moved (filtered, 12 per second); carries every
     joint of the body to an arc of the measured curvature (limited by `style.max_bend`, the neck and head further by
     `head_lead`), banks by `bank`, lowers by `crouch + body_sink * soft_depth`; per leg, a planted foot stays where it
     landed (sinking `soft_depth` over `sink_time`), a swinging foot goes to a target under its hip half a stance ahead
     of where the body will be, lifted by the clip's swing curve times `step_height` (at least `clearance`), pulled
     out of soft ground first (`exit_part`, `exit_vertical`, `entry_vertical`); the body comes down (at once, rises
     slowly) when a leg cannot reach its target; legs are solved by CCD; skin matrices recomputed. `pose.local` stays
     the clip's.
- Everything is per entity and deterministic given the inputs; no entity is created or destroyed.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | R | view (const): position and heading |
| `Animal` | component | RW | view: clip, time read; rate written |
| `AnimalGait` | component | RW | view: style, feet and walk state |
| `AnimalPose` | component | RW | view: world bent and planted, skin recomputed |
| `AnimalLibrary` | context | RW | ctx; species() may load |
| `GaitModels` | context | RW | ctx / emplace in preinit; cache filled |
| `GaitStyleOverride` | context | R | ctx find, optional |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |

## Side effects

None besides the components: gait analysis of a clip on first use (CPU).

## Interactions

- After `AnimalAnimation` (which writes the clip's pose). The systems moving the `Transform` (`Herds`,
  `AnimalWalkers`, `SteeredWalk`) run before both; they leave `Animal::rate` alone when an `AnimalGait` is present.
- `GaitWalk::step` (`gait_walk.cpp`) does the same work without a registry for the demonstrations.

## Tests and scenes

`AGAIT.1` to `AGAIT.4` (`tests/unit/animal_gait.cpp`), `HERD.*` with procedural herds.
