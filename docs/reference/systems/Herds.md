# Herds

| | |
|---|---|
| Class | `dy::HerdSys` (`src/logic/animals/herd.h`, `src/logic/animals/herd.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | `definition` (string path under `./resources/`, default `herds/tautavel.herds.json`, or the definition object itself); overrides of the definition's `seed` (uint, 1), `cell` (180 m, at least 10), `density` (0.7), `radius` (420 m), `range` (140 m), `max_slope` (18 degrees), `graze` ([20, 60] s); `centre` ([x, z]: herds are kept around this point instead of the desktop camera); `procedural` (bool, true: members get an `AnimalGait`); `style` (GaitStyle for them) |
| Runs | host pre, after the systems that make the ground and forests (`ChunkManager`, `ChunkGenerator`, `Forest`) and before `SteeredWalk`, `AnimalAnimation`, `AnimalGait` |

## Purpose

Herds of library animals anchored to the world: the world is cut in square cells, each with a herd or none, and a cell
always has the same herd, starting from its home, whenever the viewer comes back. Herds graze, then move on to another
place around their home; members walk at the speed of their walk clip, turn at a limited rate, keep off each other and
off tree trunks, stand on the ground and lean with its slope.

## Behaviour

- **Definition** (`HerdDefinition::parse`): the params above, then `herds`: kinds with `name`, `weight`, `count`
  ([min, max], default [4, 10]), `spacing` (4 m), `scale` ([0.92, 1.08]), `where` (`any`, `open`, `edge`, `forest`)
  and `members` (`{ id: weight }` or `{ id: { weight, scale } }`). Members unknown to the library or without a walk
  clip are left out with a warning; kinds without members, weight or count are dropped. Malformed JSON throws.
- **preinit**: storages of `Animal`, `AnimalPose`, `HerdAnimal`, `AnimalSteer`, `SteeredWalk`, `AnimalGait`,
  `Transform`, `Plant`; emplaces `HerdStats`; puts `HerdSys*` (this) in the context.
- **init**: reads the definition (file or object), applies the overrides, parses. Any error is logged and leaves an
  empty definition: the system then does nothing. Ground: `GroundField` context, else a `TerrainField` over the
  `TerrainGenerator`, else a `PlaneField`. `ForestField` when present.
- **describe(cell)** (pure but for the library): an RNG seeded from the seed and the cell; every draw is made whether
  the herd is kept or not. A herd exists when the first draw is under `density`; its kind by weight; its home is the
  first of 10 random points in the middle 70% of the cell that suits the kind (land slope under `max_slope`, measured
  over 12 m on the generator's heightfield; forest cover under 0.25 for open, 0.1 to 0.8 for edge, over 0.6 for
  forest). Members: species by weight, scale, a slot within `extent = spacing * sqrt(count) * 0.55` kept 0.7 spacing
  from the others when possible, a random yaw and timer. Herd speed = 0.85 times the slowest member's walk speed.
- **tick(dt)** (`dt` clamped to 0.1 s):
  1. Viewer = `centre`, else the desktop `Camera`'s x, z.
  2. Herds whose centre is further than `radius + 0.4 cell` are despawned; members are destroyed, except a member with
     `AnimalSteer` or `SteeredWalk` (a rider took it), which loses its `HerdAnimal` and stays.
  3. Every 0.5 s, cells within `radius` are scanned; a cell without a herd whose described home is within `radius`
     gets one: an entity per member with `Transform` (scaled), `Animal` (idle clip, else walk; time = its timer),
     `HerdAnimal` and, when procedural, `AnimalGait` with the style. Logged at debug level.
  4. Trunks are rebuilt (plants taller than 2.5 m, radius `0.15 + 0.015 h` up to 0.6 m, in 8 m cells) when the `Plant`
     storage size changed, at most twice a second.
  5. Each herd: grazing, its timer runs down, then a destination within `range` of home, at least `3 extent + 10` m
     away, on suitable land with no steep slope on the way (12 tries); travelling, the centre moves at the herd speed
     (a quarter of it while the members lag), and on arrival it grazes for `graze` seconds.
  6. Each member: a steered member (`AnimalSteer` or `SteeredWalk`) is only followed (its position and heading taken
     from its `Transform`, `HerdAnimal` set still). Otherwise: standing, its timer picks the next idle or eat clip (eat
     twice as likely, only while not travelling; clips with root motion or under 8 frames are not used) and sometimes
     a new spot near its slot; it starts walking when further than `reach` from its spot (1.5 reach while travelling)
     and stops within 0.3 reach. It steers to its spot plus a push away from the others (closer than 0.45 of the two
     lengths) and around trunks (never inside one); standing too close it steps aside. It turns at most
     `clamp(2.2 / length, 0.9, 4)` rad/s, its speed eases toward the walk speed times alignment, arrival and catch-up
     factors, and it stands on the ground (three samples, pitch eased). Over a tenth of the walk speed it plays its
     walk (rate from the speed unless it has an `AnimalGait`). `Transform` and `HerdAnimal` are written.
  7. `HerdStats` is rebuilt: counts and a `HerdInfo` per herd (centre on the ground, extent, travelling).
- **finish**: despawns every herd (same rule for steered members).
- Public helpers: `describe`, `nearest(kind, from, reach)` (home of the nearest herd of a kind), `all()`, `def()`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | RW | emplace; get; written every tick; const view of plants |
| `Animal` | component | RW | emplace; get; play(), rate |
| `HerdAnimal` | component | RW | emplace; get; remove (steered member left behind) |
| `AnimalGait` | component | RW | emplace when procedural; all_of |
| `AnimalSteer` | component | R | any_of |
| `SteeredWalk` | component | R | any_of |
| `Plant` | component | R | storage size, const view |
| `HerdStats` | context | W | emplace in preinit, rebuilt each tick |
| `HerdSys` | context | W | `HerdSys*`, insert_or_assign in preinit |
| `AnimalLibrary` | context | RW | ctx; find, species, entries |
| `Camera` | context | R | ctx find: the viewer |
| `VegetationLibrary` | context | R | ctx find: plant heights |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |
| `ForestField` | context | R | `std::shared_ptr<ForestField>`, init, optional |

## Side effects

- Reads the herd definition file in init.
- Creates and destroys member entities as herds come and go (and in finish).
- Logs the definition, herds spawned (debug), errors.

## Interactions

- `AnimalAnimation` (and `AnimalGait` when procedural) must run after it.
- `SteeredWalk` takes over members that get an `AnimalSteer`; the herd takes them back once `SteeredWalk` is removed.
- `HerdWatch` and `CameraWalk` read `HerdStats` and call `nearest` through `HerdSys*`.

## Tests and scenes

`HERD.1` (same herds for a seed, on the ground, no faster than their walk, kept apart) and `HERD.2` (a steered animal
let go, taken back, left behind) in `tests/unit/animals.cpp`.
