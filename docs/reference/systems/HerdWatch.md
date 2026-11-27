# HerdWatch

| | |
|---|---|
| Class | `dy::HerdWatchSys` (`src/logic/animals/herd.h`, `src/logic/animals/herd.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | `distance` (float, 9 m from the herd's edge), `height` (float, 2.6 m over the ground, more when the ground hides the herd), `orbit` (float, 5 degrees a second), `kind` (string, empty: a kind of herd to prefer), `clear` (bool, true: stay where no crown is between the camera and the herd) |
| Runs | host pre, after `Herds` and after `PlayerControl`, whose camera it overrides (scene `forest_herds_watch`, `tools/herd_video.py`) |

## Purpose

The desktop camera goes round a herd at the height of someone standing, for videos of the herds.

## Behaviour

- **init**: ground = `GroundField` context, else a `TerrainField` over the `TerrainGenerator`, else a `PlaneField`.
- **tick(dt)**: nothing without `HerdStats` or `Camera`.
  1. Once, with a `kind` and no herd of it in `HerdStats`, `HerdSys::nearest(kind, camera, 3000 m)` finds one; the
     camera jumps 15 m south of its home, 3 m over the ground, and waits up to 2 s for it to stream in (`Herds` follows
     the camera).
  2. No herds listed: nothing. While waiting, nothing until a herd of the kind shows up.
  3. Picks a herd once (and again when its herd's cell leaves the list): lowest score of distance to the camera, minus
     150 when travelling, minus 5000 for the kind asked, minus 4 per animal and 60 per other herd within 70 m. Logged.
     The orbit radius is `0.7 extent + distance`; the starting angle is where the camera is.
  4. Focus and radius follow the herd at 1.5 per second.
  5. With `clear`, every 0.5 s the crowns of plants over 1.5 m within `radius + 30` m are gathered from `Plant`s and the
     `VegetationLibrary`; the turn rate is then steered toward the most open angle among 36 candidates 10 degrees
     apart ahead (clearance = distance from the sight line to crowns, capped at 4 m), up to 4 times `orbit`. The spin is
     eased at 2 per second.
  6. Camera height: `height` over the ground under it, raised so that the line to the herd (aim 0.8 m over its
     centre) clears the ground by 0.7 m at 8 points, capped at `height + 0.6 radius`, eased at 2 per second. Yaw and
     pitch look at the aim.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HerdStats` | context | R | ctx find |
| `HerdSys` | context | R | `HerdSys*`, ctx find: `nearest()` |
| `Camera` | context | RW | ctx find; overwritten |
| `AnimalLibrary` | context | RW | through `HerdSys::nearest` -> `describe` |
| `VegetationLibrary` | context | R | ctx find |
| `Transform` | component | R | const view, with `Plant` |
| `Plant` | component | R | const view |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |

## Side effects

Moves the desktop camera (a teleport for a far kind). Logs the herd it follows.

## Interactions

After `Herds` (its `HerdStats`) and `PlayerControl` (overrides its camera).

## Tests and scenes

No unit test; scene `forest_herds_watch`.
