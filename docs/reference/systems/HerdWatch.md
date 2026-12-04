# HerdWatch

`HerdWatchSys` · [`src/logic/animals/herd.cpp`](../../../src/logic/animals/herd.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Moves the desktop camera round a herd at the height of someone standing, for videos of the herds (`tools/herd_video.py`). It picks a herd and stays with it, smoothing its moves, and turns round it only as far as the view stays clear of tree crowns.

## Behaviour

**init**: ground = `std::shared_ptr<GroundField>`, else a `TerrainField` over `std::shared_ptr<TerrainGenerator>`, else a level plane.

**tick(dt)**: does nothing without [`HerdStats`](../components/HerdStats.md) or the [`Camera`](../components/Camera.md) context variable.
1. Once, when `kind` is set and no herd of that kind is in `HerdStats`: asks the `HerdSys*` ([HerdSys](../components/HerdSys.md)) for the nearest herd of the kind within 3000 m, moves the camera 15 m south of its home (3 m over the ground) and waits up to 2 s for it to spawn (Herds follows the camera).
2. No herd listed: returns.
3. Choice (first time, or when the followed cell is gone): the herd with the lowest score = distance to the camera - 150 if travelling - 5000 if of the asked kind - 4 x animals - 60 x herds within 70 m. Logged (info). The orbit radius is `0.7 x extent + distance`; the angle starts from where the camera is.
4. Focus and radius follow the herd's centre and extent with a rate of 1.5 per second (dt capped at 0.1).
5. With `clear`: every 0.5 s gathers plants 1.5 m and taller within radius + 30 m (`Transform`, `Plant`, `VegetationLibrary` radius and height); then scores 36 angle offsets for clearance between the sight line and the crowns and turns toward the best one (up to 4 x orbit). The turn rate is eased.
6. Camera height: `height` over the ground under the camera, raised so the line to the herd's centre (+0.8 m) clears the ground in between, capped at `height + 0.6 x radius`, eased. Writes the camera position, yaw and pitch toward the herd.

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `distance` | 9 | metres from the herd's edge |
| `height` | 2.6 | metres over the ground |
| `orbit` | 5 | degrees a second |
| `kind` | `""` | name of a herd kind to prefer |
| `clear` | true | avoid crowns in the line of sight |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | read | tick | positions and scales of plants |
| [Plant](../components/Plant.md) | read | tick | crowns around the herd |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [HerdStats](../components/HerdStats.md) | read | tick | herds to choose and follow |
| [Camera](../components/Camera.md) | readwrite | tick | moved round the herd |
| [HerdSys](../components/HerdSys.md) | read | tick | `nearest()` for the asked kind |
| [VegetationLibrary](../components/VegetationLibrary.md) | read | tick | crown radius and height |
| [GroundField](../components/GroundField.md) | read | init | ground |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | fallback ground |

## Side effects
- Logs the herd it picks.
- May teleport the camera far away once to find a herd of `kind`.

## Order and dependencies
After [Herds](Herds.md) (reads its `HerdStats` of the frame) and after `PlayerControl`, whose camera it overrides. Scene: `forest_herds_watch`.

## Tests
None.
