---
title: "AnimalGait"
kind: system
generated: tools/gen_reference.py
class: "AnimalGaitSys"
scope: "Host"
---
# AnimalGait
The procedural walk: animals with an `AnimalGait` that play a walk, trot or run clip get their pose bent along the curve of their path and their feet planted on the ground by leg IK; it also sets the clip's playback rate so the steps match the speed over the ground.
| | |
|---|---|
| Kind | system |
| Class | `AnimalGaitSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/gait.h:136`](../../../src/logic/animals/gait.h#L136), [`src/logic/animals/gait.cpp:102`](../../../src/logic/animals/gait.cpp#L102), [`src/logic/animals/gait.cpp:348`](../../../src/logic/animals/gait.cpp#L348), [`src/logic/animals/gait.cpp:412`](../../../src/logic/animals/gait.cpp#L412), [`src/logic/animals/gait.cpp:610`](../../../src/logic/animals/gait.cpp#L610), [`src/logic/animals/animal_lineup.cpp:186`](../../../src/logic/animals/animal_lineup.cpp#L186) |

## Functionality

For every entity with `Transform`, `Animal`, `AnimalGait` and `AnimalPose` (src/logic/animals/gait.cpp:631), after `AnimalAnimation` has written the clip's pose:

1. **Style.** When the `GaitStyleOverride` context variable exists and is `on` (the debug menu's "One walk for all"), its `style` is copied into the component's `style`.
2. **Gait model.** If the current clip's kind is `walk`, `trot` or `run`, the `GaitModels` cache returns its `GaitModel`, analysed once per species and clip by `analyseGait` (src/logic/animals/gait.cpp:102) and logged. `analyseGait` samples 64 poses of the cycle in place and, with no knowledge of the animal, finds the feet (joints that move skin, come within 14 % of the height of the ground, lift and sweep back and forth; toes merged into the joint they hang from), builds each leg's chain up to where another leg branches (3 to 6 joints, at least 30 % of the height long), finds the stance (the longest stretch where the foot goes back under the body below 60 % of its lift; duty 15 to 92 %), its touch / lift phases, sole height, apex, travel, 16-sample swing rise profile; labels fore / hind and left / right; computes the speed the planted feet imply; and maps every joint to the hip of the leg it belongs to (`anchor`). Two legs at one end of the body, an odd count or fewer than two make the model invalid.
3. **No gait.** Without a valid model: `gait.model = -1`, `weight = 0`, `started = false` and the clip pose is left as it is.
4. **Change of gait clip.** `model` takes the clip index, `started = false` (the feet are re-placed where the body is), `weight = 0`. The weight then ramps to 1 over 0.3 s.
5. **Pace.** The stride is `max(model.speed, 0.05 height) * period * scale * style.stride`; the cycle period is that stride over the measured ground speed, clamped to 0.55 to 1.8 times the clip's period; `animal.rate = model.period / gait.period`, used by `AnimalAnimation` the next frame.
6. **`proceduralWalk`** (src/logic/animals/gait.cpp:412), pure but for the `AnimalGait` state: measures speed along the heading and yaw rate from how the `Transform` moved (eased at 12/s); computes the path curvature (turn / speed x `bend` x weight, limited by `max_bend` over the hind-to-fore span) and the bank (`bank * v * w / g`, at most 0.35 rad); carries every body joint onto that arc (the neck and head further in by `head_lead`), leans and lowers it (`crouch`, `body_sink * soft_depth`); for each leg keeps the foot planted where it landed during the stance (sinking by `soft_depth` over `sink_time`), and during the swing predicts where it lands (under its hip, half a stance ahead of where the body will be after the remaining swing time, along the curve, `spread` to the side, on the ground) and moves it there with the clip's rise profile scaled by `step_height` / `clearance`, first out of soft ground (`exit_part`, `exit_vertical`) and settling in (`entry_vertical`); lowers the whole body (`drop`, at once down, eased up, at most 12 % of the height) when a leg could not reach; solves each leg by cyclic coordinate descent (32 iterations, at most 0.5 rad a joint a step, the foot keeping its attitude); recomputes the skinning matrices. `AnimalPose::local` stays the clip's.

The ground is the `GroundField` context variable when a system made one, else a `TerrainField` over the context's `TerrainGenerator` (marching cubes surface of the density), else a level `PlaneField`, chosen in `init`. Feet are placed with `ground->below` from above the foot, falling back to `ground->top`.

## Lifecycle

### `preinit`

Creates the `AnimalGait`, `Animal`, `AnimalPose`, `Transform` storages and emplaces the `GaitModels` context variable when missing (src/logic/animals/gait.cpp:610).

### `init`

Picks the ground: `std::shared_ptr<GroundField>` from the context, else a new `TerrainField` over `std::shared_ptr<TerrainGenerator>`, else a `PlaneField` (src/logic/animals/gait.cpp:618).

### `tick`

Per walking animal: style override, gait model, pace (`Animal::rate`), `proceduralWalk` into `AnimalPose::world`/`skin`; dt clamped to 0.1 s (src/logic/animals/gait.cpp:624).

## Expected behaviour

- Through a turn planted feet stay where they are (under 0.15 m/s 99 frames in 100 on a circle of two lengths) and the body bends into the curve (AGAIT.2).
- Quadrupeds are read as four legs, birds and men as two (AGAIT.1); 39 of the 51 walkers of the library are read, the others play their clip unchanged.
- In soft ground feet sink, are pulled out and lifted over the surface, straight up when `exit_vertical` is 1 (AGAIT.3).
- Longer strides at the same speed give a slower cadence (`Animal::rate` lower) (AGAIT.4).
- An animal playing a non-gait clip (idle, eat) is left exactly as `AnimalAnimation` posed it, with `AnimalGait::model == -1`.
- The blend from clip to procedural takes 0.3 s after each change of gait clip.

## Ordering

After `AnimalAnimation` (it modifies the pose that system wrote and sets the rate it uses next frame) and after whatever moves the `Transform` (`Herds`, `AnimalWalkers`, `SteeredWalk`), before the renderer reads `AnimalPose`. In `player_horse`, before `RiderSeat`, which reads the saddle joint of this frame's pose. Scenes: `animals_gait`, `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **R** (read) | view | position, rotation (heading, speed and turn measured from its change) and `scale.y` (animal size) |
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | view | reads `species`, `clip`, `time`; writes `rate` so the steps match the ground speed |
| [`AnimalGait`](../components/AnimalGait.md) | **RW** (readwrite) | view | `style` (overwritten by the override when on), feet and every state field written by the system |
| [`AnimalPose`](../components/AnimalPose.md) | **RW** (readwrite) | view | reads the clip pose `world`; rewrites `world` (bent, lowered, legs solved) and `skin`; `local` unchanged |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`GaitModels`](../components/GaitModels.md) | **RW** (readwrite) | find, emplace, get | per species pointer and clip, analysed on first use |
| [`GaitStyleOverride`](../components/GaitStyleOverride.md) | **R** (read) | find | when `on`, its style replaces every animal's (debug menu) |
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>` in `init`: the ground the feet are planted on |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>` in `init`: a `TerrainField` is built over it when there is no `GroundField` |

## Side effects

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

## Scenes

| Scene | Lane |
|---|---|
| `animals_gait` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `player_horse` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- AGAIT.1 to AGAIT.4 in tests/unit/animal_gait.cpp

## See also

- [docs/animals.md#the-procedural-walk](../../../docs/animals.md#the-procedural-walk)

