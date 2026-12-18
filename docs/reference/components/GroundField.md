---
title: "GroundField"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/ground_field.h:25"
registered_as: ""
---
# GroundField

The ground as a density function and ray-down queries (`std::shared_ptr<GroundField>` world context variable): what the kinematic walk plants its feet on and what walker heights are measured from, with no collider.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/ground_field.h:25`](../../../src/logic/agents/ground_field.h#L25) |

## Description

Abstract: `density(p)` (> 0 inside), `below(from, distance)` (first surface straight down, point + normal), `top(x, z)` (highest surface), `height(x, z, from_y, fallback)`, and `version` (counts changes: planted feet are refitted). Implementations: `PlaneField` (pitch about +x, roll about +z, through `origin`; `setTilt` bumps the version) and `TerrainField` (marching cubes of the TerrainGenerator's densities in cached 4^3-cube blocks, the same surface the renderer and colliders build). `groundField(reg)` (ground_field.cpp:114) returns it, emplacing a level PlaneField when none exists.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `version` | `uint64_t` | 0 | changes of the ground |

## Lifecycle

Set in preinit by GroundPlane / GroundTerrain (insert_or_assign), or emplaced lazily by `groundField(reg)`; copied by AgentFactory and the animal systems.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalGait](../systems/AnimalGait.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [HerdWatch](../systems/HerdWatch.md), [Herds](../systems/Herds.md), [MountSpawn](../systems/MountSpawn.md), [SteeredWalk](../systems/SteeredWalk.md), [WalkerView](../systems/WalkerView.md) |
| **W** write | [GroundPlane](../systems/GroundPlane.md), [GroundTerrain](../systems/GroundTerrain.md) |
| **RW** readwrite | [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [GaitRoutes](../systems/GaitRoutes.md), [GaitView](../systems/GaitView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | find | `std::shared_ptr<GroundField>`, copied into `bot.ground` |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **R** | find | `std::shared_ptr<GroundField>`: the ground the trunk height and falls are measured against |
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>` in `init`: the ground the feet are planted on |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>`: heights of the animals |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>`: the ground walkers stand on |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **RW** | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [GaitBase](../systems/GaitBase.md) | system | World | **RW** | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **RW** | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **RW** | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **RW** | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | find, emplace | `groundField(reg)` for drawStart |
| [GaitView](../systems/GaitView.md) | system | Host | **RW** | find, emplace | World context `std::shared_ptr<GroundField>` via `groundField()` (a `PlaneField` emplaced if missing); `below`, `height`; `PlaneField::setTilt` from the panel. |
| [GroundPlane](../systems/GroundPlane.md) | system | World | **W** | insert_or_assign | `std::shared_ptr<GroundField>` = PlaneField |
| [GroundTerrain](../systems/GroundTerrain.md) | system | World | **W** | insert_or_assign | `std::shared_ptr<GroundField>` = TerrainField |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>` in init: camera height and ground occlusion |
| [Herds](../systems/Herds.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>`: ground heights |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **R** | find | `find<std::shared_ptr<GroundField>>()`: top(x, z) |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | find | `std::shared_ptr<GroundField>`, the ground walked on |
| [WalkerView](../systems/WalkerView.md) | system | Host | **R** | get | Through `HumanBot::ground`: `below` for visibility and slope. |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [GaitBalance](../systems/GaitBalance.md)

_None._

### [GaitBase](../systems/GaitBase.md)

- Throws AssetError when the body has no UpLeg/Leg/Foot joints or a foot without a box.

### [GaitChecks](../systems/GaitChecks.md)

_None._

### [GaitFootIK](../systems/GaitFootIK.md)

- Creates 2 chain and 2 target entities.
- Mutates the shared RigModel's ankle limits.

### [GaitHandIK](../systems/GaitHandIK.md)

- Creates 2 chain and 2 target entities on first use.
- Throws AssetError when the body has no Arm/ForeArm/Hand joints or a hand without a box.

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [GroundPlane](../systems/GroundPlane.md)

_None._

### [GroundTerrain](../systems/GroundTerrain.md)

- Lazily meshes and caches terrain blocks on the CPU when the field is queried.

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [MountSpawn](../systems/MountSpawn.md)

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

### [WalkerView](../systems/WalkerView.md)

- ImGui window `Walker`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/animals/animal_agent.cpp:650`](../../../src/logic/animals/animal_agent.cpp#L650) | **R** | animal walkers' heights |
| [`src/logic/animals/gait.cpp:619`](../../../src/logic/animals/gait.cpp#L619) | **R** | animal procedural walk |
| [`src/logic/animals/herd.cpp:188`](../../../src/logic/animals/herd.cpp#L188) | **R** | herds on the ground |
| [`src/logic/animals/steer.cpp:57`](../../../src/logic/animals/steer.cpp#L57) | **R** |  |
| [`src/logic/player/mount.cpp:511`](../../../src/logic/player/mount.cpp#L511) | **R** |  |
| [`src/view/gait_view.cpp:98`](../../../src/view/gait_view.cpp#L98) | **RW** | groundField(w) |

