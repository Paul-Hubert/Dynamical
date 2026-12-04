# AnimalGait

`AnimalGaitSys` · [`src/logic/animals/gait.cpp`](../../../src/logic/animals/gait.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

The procedural walk. For animals that carry an [`AnimalGait`](../components/AnimalGait.md) and play a walk, trot or run clip, it replaces the clip's pose with one bent along the animal's path and with the feet planted on the ground by leg IK. It also sets the clip's playback rate so the steps match the speed over the ground. It knows nothing about the species: the legs are read out of the clip (`analyseGait`).

## Behaviour

**preinit**: creates the `AnimalGait`, `Animal`, `AnimalPose`, `Transform` storages and emplaces [`GaitModels`](../components/GaitModels.md) if missing.

**init**: picks the ground: the `std::shared_ptr<GroundField>` context variable if there is one, else a `TerrainField` over the `std::shared_ptr<TerrainGenerator>` context variable (with its own `MarchingCubes`), else a level `PlaneField`.

**tick(dt)**: `dt` is capped at 0.1 s. For each entity with `Transform`, `Animal`, `AnimalGait`, `AnimalPose`:
1. Skips it when its species is not loaded.
2. If [`GaitStyleOverride`](../components/GaitStyleOverride.md) exists and is `on`, copies its style into the component.
3. If the clip's kind is `walk`, `trot` or `run`, gets its `GaitModel` from `GaitModels` (analysed on first use and logged). If there is none or it is not valid: `model = -1`, `weight = 0`, `started = false`, and the clip pose is left as AnimalAnimation made it.
4. A change of gait clip restarts the feet (`started = false`, `weight = 0`). `weight` then rises to 1 over 0.3 s (blend from clip to procedural).
5. Rate: the stride is the clip's (`model.speed x model.period x scale x style.stride`); the cycle period is stride / current ground speed, clamped to 0.55..1.8 of the clip's period; `animal.rate = model.period / period`.
6. `proceduralWalk()`: measures speed and turn rate from how the `Transform` moved since last frame, bends the body between hind and fore legs along the curve (`bend`, `max_bend`, `head_lead`, `bank`), plants feet in the world during stance and swings them to targets ahead (with clearance, step height, soft ground sinking and pulling out), lowers the body when a leg cannot reach (at most 12% of the animal's height, down at once, up slowly), solves each leg, and rewrites `pose.world` and `pose.skin`. `pose.local` stays the clip's.

## Parameters
None. The walk's own parameters are the `GaitStyle` in each `AnimalGait` (set by whoever emplaces it: `style` param of Herds and AnimalWalkers).

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | read | tick | motion of the entity gives speed and turn |
| [Animal](../components/Animal.md) | readwrite | tick | species, clip, time read; `rate` written |
| [AnimalGait](../components/AnimalGait.md) | readwrite | tick | foot state, phase, period, speed, turn, drop; style may be overridden |
| [AnimalPose](../components/AnimalPose.md) | readwrite | tick | `world` and `skin` bent and planted |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [GaitModels](../components/GaitModels.md) | create, readwrite | preinit, tick | cache of gait analyses |
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | tick | species (via `animalLibrary()`) |
| [GaitStyleOverride](../components/GaitStyleOverride.md) | read | tick | debug menu style for every animal |
| [GroundField](../components/GroundField.md) | read | init | `std::shared_ptr<GroundField>`, preferred ground |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | `std::shared_ptr<TerrainGenerator>`, fallback ground |

## Side effects
- One info log line per species and clip, the first time it is analysed (legs, period, speed, or the reason there is no procedural walk).

## Order and dependencies
After [AnimalAnimation](AnimalAnimation.md) (needs the clip pose in `AnimalPose`) and after the systems that move the `Transform` (Herds, AnimalWalkers, SteeredWalk). Scenes: `animals_gait`, `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Tests
`AGAIT.2` (feet stay planted through a turn, body bends), `AGAIT.3` (soft ground), `AGAIT.4` (steps follow speed and style) in `tests/unit/animal_gait.cpp` run the system; `AGAIT.1` covers `analyseGait`.
