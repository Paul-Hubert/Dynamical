---
title: "HerdWatch"
kind: system
generated: tools/gen_reference.py
class: "HerdWatchSys"
scope: "Host"
---
# HerdWatch
Moves the desktop camera round a herd at standing height, for videos of the herds (`tools/herd_video.py`, scene `forest_herds_watch`).
| | |
|---|---|
| Kind | system |
| Class | `HerdWatchSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/herd.h:185`](../../../src/logic/animals/herd.h#L185), [`src/logic/animals/herd.cpp:634`](../../../src/logic/animals/herd.cpp#L634), [`src/logic/animals/herd.cpp:642`](../../../src/logic/animals/herd.cpp#L642), [`src/logic/animals/herd.cpp:663`](../../../src/logic/animals/herd.cpp#L663), [`src/logic/animals/animal_lineup.cpp:191`](../../../src/logic/animals/animal_lineup.cpp#L191) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `distance` | float | 9 | metres from the herd (added to 0.7 x its extent) |
| `height` | float | 2.6 | metres above the ground under the camera (more when the ground hides the herd) |
| `orbit` | float | 5 | degrees per second around the herd |
| `kind` | string | "" | name of a herd kind to prefer; the camera jumps to the nearest one within 3 km if none is around |
| `clear` | bool | true | avoid crowns between the camera and the herd: slow or reverse the orbit rather than go through a tree |

## Functionality

**Choosing a herd** (src/logic/animals/herd.cpp:663). Needs `HerdStats` and `Camera`. With a `kind` and none of it in `HerdStats`, once, it asks `HerdSys::nearest` (through the `HerdSys*` context variable) for the closest home of that kind within 3000 m, teleports the camera 15 m from it (3 m over the ground) and waits up to 2 s for the herd to spawn. Then it takes the herd with the lowest score: distance to the camera, minus 150 if travelling, minus 5000 if of the asked kind, minus 4 per animal and 60 per other herd within 70 m; it is remembered by cell and logged. The orbit starts at the camera's current angle around it.

**Following.** Focus and radius (`0.7 extent + distance`) ease toward the herd's centre and extent at 1.5/s. Every 0.5 s (with `clear`) trees within radius + 30 m are gathered from `Plant` + `Transform` and the `VegetationLibrary` (height >= 1.5 m; crown radius, and how much of it hangs in a sight line: all of it for short trees, 20 % for tall ones). `clearance(angle)` is the margin between those crowns and the sight line from that angle (or the camera itself).

**Orbit.** Without trees the angle turns at `orbit`. With trees it scores 36 candidate offsets 10 degrees apart around a 20 degree lead and turns toward the most open one (up to 4x orbit, possibly backwards); the angular speed eases at 2/s. The eye height is the ground under the camera + `height`, raised so the line to the herd (0.8 m over its centre) clears the ground at 8 points, capped at `height + 0.6 radius`, eased at 2/s. The `Camera` position, yaw and pitch are written to look at the herd.

## Lifecycle

### `init`

Picks the ground: context `GroundField`, else `TerrainField` over the `TerrainGenerator`, else `PlaneField` (src/logic/animals/herd.cpp:657).

### `tick`

Finds or follows a herd and sets the camera on its orbit (src/logic/animals/herd.cpp:663).

## Expected behaviour

- Once a herd is chosen the camera stays with it (by cell) as long as it is in `HerdStats`; if it vanishes a new one is chosen.
- The camera always looks at the herd centre, 0.8 m up, from above the ground and over the terrain in between.
- With `clear`, the camera does not pass through tree crowns; it stops or reverses rather than go through one.

## Ordering

After `Herds` (reads its `HerdStats` of the frame) and after `PlayerControl`, whose camera it overrides. Scene: `forest_herds_watch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **R** (read) | view | positions and scale of plants |
| [`Plant`](../components/Plant.md) | **R** (read) | view | trees whose crowns may hide the herd |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HerdStats`](../components/HerdStats.md) | **R** (read) | find | the list of herds, their centres, extents and kinds |
| [`Camera`](../components/Camera.md) | **RW** (readwrite) | find | position read for choosing; position, yaw, pitch written |
| [`HerdSys`](../components/HerdSys.md) | **R** (read) | find | `HerdSys*`: `nearest()` for a kind not yet around (which in turn reads `AnimalLibrary` through `describe`) |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | heights and crown radii of plant species |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>` in init: camera height and ground occlusion |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>` in init: fallback `TerrainField` |

## Side effects

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

## Scenes

| Scene | Lane |
|---|---|
| `forest_herds_watch` | host.pre |

## See also

- [docs/animals.md#herds](../../../docs/animals.md#herds)

