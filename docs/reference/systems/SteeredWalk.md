# SteeredWalk

`SteeredWalkSys` · [`src/logic/animals/steer.cpp`](../../../src/logic/animals/steer.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Walks kinematic animals where they are steered (a rider, docs/players.md). An entity with an [`AnimalSteer`](../components/AnimalSteer.md) and a `Transform` (and no [`AnimalBotProxy`](../components/AnimalBotProxy.md)) goes toward the heading at the speed asked, over the ground, with a speed eased like a damped spring and a turn rate limited by its size. With an `Animal` it plays its idle, walk or run by its speed.

## Behaviour

**preinit**: creates the storages of `AnimalSteer`, `SteeredWalk`, `HerdAnimal`, `AnimalBotProxy`, `Animal`, `AnimalGait`, `Transform`.

**init**: ground = `std::shared_ptr<GroundField>`, else a `TerrainField` over `std::shared_ptr<TerrainGenerator>`, else a level plane.

**tick(dt)** (dt capped at 0.1 s; nothing when dt <= 0):
1. Newly steered: every entity with `AnimalSteer` and `Transform` but no `SteeredWalk` or `AnimalBotProxy` gets a [`SteeredWalk`](../components/SteeredWalk.md): Free path, speed = its `HerdAnimal::speed` if it has one (else 0), yaw from its rotation, height from its position.
2. For every entity with `SteeredWalk` and `Transform`:
   - length and sole height from its species (via the `AnimalLibrary` context variable, when present and the entity has an `Animal`), scaled by `Transform.scale.y`;
   - speed: `acceleration += (response^2 (wanted - speed) - 2 response acceleration) dt`, `speed += acceleration dt` (never negative); wanted = `AnimalSteer::speed`, 0 when the steer is gone;
   - turn: when moving, a yaw rate toward the asked heading of `2.5 x angle error`, clamped to `turn / max(length, 0.3)` (0.6..4 rad/s), eased at 6/s; `walker.turn` = yaw rate / speed;
   - `stepWalker()` moves the `Transform` over the ground, leaning with the slope;
   - clip: idle; walk once speed > 10% of the walk clip's speed; run (else trot) when `run` was asked and the speed passed half the asked speed, back to walk under 1.25 x the last walk speed asked. `play(clip, 0.35)`; `rate = 1` for the idle, else speed / clip speed (0.5..1.8) unless the entity has an `AnimalGait`, which sets it.
3. Entities whose `AnimalSteer` is gone and whose speed fell under 0.02 m/s lose their `SteeredWalk` (and Herds takes them back).

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `response` | 2.5 | 1/s, how fast the speed follows the one asked |
| `turn` | 2.2 | rad/s for an animal a metre long |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [AnimalSteer](../components/AnimalSteer.md) | read | tick | heading, speed, run asked |
| [SteeredWalk](../components/SteeredWalk.md) | create, readwrite, remove | tick | walk state |
| [Transform](../components/Transform.md) | readwrite | tick | start pose; moved over the ground |
| [HerdAnimal](../components/HerdAnimal.md) | read | tick | starting speed |
| [AnimalBotProxy](../components/AnimalBotProxy.md) | read | tick | excluded |
| [Animal](../components/Animal.md) | readwrite | tick | `play()`, `rate` |
| [AnimalGait](../components/AnimalGait.md) | read | tick | presence test |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | readwrite | tick | `find` only (not created); species loaded on first use |
| [GroundField](../components/GroundField.md) | read | init | ground |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | fallback ground |

## Side effects
None beyond the components.

## Order and dependencies
After `MountSteering` (which writes `AnimalSteer`) and [Herds](Herds.md); before [AnimalAnimation](AnimalAnimation.md) and [AnimalGait](AnimalGait.md). Scene: `player_horse`.

## Tests
`HERD.2` (`tests/unit/animals.cpp`); `MOUNT.2`..`MOUNT.5` (`tests/unit/mount.cpp`) run it in the order of `player_horse`.
