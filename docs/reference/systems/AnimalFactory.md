---
title: "AnimalFactory"
kind: system
generated: tools/gen_reference.py
class: "AnimalFactorySys"
scope: "World"
---
# AnimalFactory
Builds the world's physical animal (`AnimalBot` context variable) from the scene's `AnimalSpawn`: loads body, params and ranges, makes the Jolt ragdoll, configures the agent's I/O and starts the first episode.
| | |
|---|---|
| Kind | system |
| Class | `AnimalFactorySys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:244`](../../../src/logic/animals/animal_agent.h#L244), [`src/logic/animals/animal_agent.cpp:635`](../../../src/logic/animals/animal_agent.cpp#L635), [`src/logic/animals/animal_agent.cpp:566`](../../../src/logic/animals/animal_agent.cpp#L566), [`src/logic/animals/animal_agent.cpp:326`](../../../src/logic/animals/animal_agent.cpp#L326), [`src/logic/animals/animal_agent.cpp:447`](../../../src/logic/animals/animal_agent.cpp#L447) |

## Functionality

`AnimalFactory` is the entry point of every physical-animal world (one animal, one agent per world registry). In `preinit` (src/logic/animals/animal_agent.cpp:635) it only calls `agentIO(reg)`, which emplaces the `AgentIO` context variable: its existence tells the training host that the world has an agent before any exists.

In `init` (src/logic/animals/animal_agent.cpp:639) it takes the first entity with an `AnimalSpawn` (logging an error and doing nothing when there is none), emplaces the `AnimalBot` context variable and fills it through `loadAnimalAssets` (src/logic/animals/animal_agent.cpp:447): the body file (`loadAnimalBody(animalBodyPath(spawn.body))`: a path, or a species id looked up in `resources/animals/bodies/<id>.body.json`), the `AnimalParams` file (`loadAnimalParams`, `format_version` 1, `kind` `animal_params`, with its SHA-256), and the `GaitRanges` file (with its SHA-256); it copies the spawn flags (`kinematic`, `recording`, `draw`, `view`, `view_truncate`). Files that cannot be opened throw `AssetError`. It then takes the world's ground field (`std::shared_ptr<GroundField>` context variable, from `GroundTerrain` / `GroundPlane`, null on the flat ground prefab) and a `WalkRoutes` component on the spawn entity (terrain worlds), and applies the environment parameters (`applyEnvParams`, src/logic/animals/animal_agent.cpp:43: `AgentEnvParams` keys `rootReward`, `deathPenalty`, `lifeReward`, `rewardFactor`, `fallHeight`, `softResistance`, `softLift`, `headReward`, `modeReward`, `dieOnFall`, `randomYaw` override the params file).

`buildAnimalRagdoll` (src/logic/animals/animal_agent.cpp:326) builds the ragdoll with the shared builder (`buildRagdollParts`, logic/agents/ragdoll.cpp): one Jolt body per segment of the body file (dynamic, or kinematic when the spawn says `motion: kinematic`; LinearCast when the world has `TerrainColliders`), and a `SwingTwistConstraint` per joint (none for a kinematic body); it sizes the bot's per-segment arrays, sets `frame_size = 7 + 9 x segments`, reads the state back and finds the head (`findHead`, src/logic/animals/animal_agent.cpp:258: the segment whose name contains `head`, else the most forward non-leg segment; its muzzle as the support point of its first shape forward and down; the neck chain up to the shoulders; the muzzle height and head direction standing). With `TerrainColliders` it writes `TerrainUsers { bodies }` so that `WorldTerrain` builds colliders under the segments.

It configures `AgentIO` with the body's `behavior` (`Animal_<id>`), observation size `2 x frame_size` and action size `8 x joints`, names the sensor `StackingSensor_size2_VectorSensor_size<frame>`, and with `orders` adds a second vector sensor `nogail_order` of 7 values (head yaw/pitch + 5-way mode one-hot) that the GAIL fork hides from the discriminator. `orders` also sets `neck_may_touch` (feeding animals may put the head on the ground). With `draw` it creates one entity per collision shape (`Transform`, `WorldShape` with its segment and local pose, `ModelRef` with a hue per segment) for `WorldView`.

Finally `resetAnimalBot` (src/logic/animals/animal_agent.cpp:566) starts the first episode: env params re-applied; for a dynamic animal, a soft-ground depth (the spawn's `soft_depth` x height, or drawn with probability `ranges.soft` between the ranges' low and high `soft_depth`), a yaw (random when `random_yaw` and not a pure view; on terrain a start point and direction from `drawStart` on the routes, a warning when none is found in the slope band), the body teleported to its standing pose (`standAnimalBot`, raised onto the ground field on routes) and a first command (`beginCommand`: the spawn's fixed `speed` x walk speed straight ahead, else `startCommand` drawn from the ranges); for a kinematic one only `demo_restart` is set (the gait player starts the walk). It clears the observation stack, snapshots, order (drawing a first order when `orders`: mode and head offsets, the speed scaled by `orderSpeed`), counters, the episode record, the `AgentIO` action/reward/done/stats, and un-parks the world.

`finish` (src/logic/animals/animal_agent.cpp:690) removes the ragdoll's bodies and constraints from the physics world (`destroyRagdollParts`).

Used by the templates `animal_world`, `animal_orders_world`, `animal_terrain_world`, `animal_demo_world`, `animal_demo_terrain_world` (resources/scenes/common/), so by the scenes `animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`) and `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`).

## Lifecycle

### `preinit`

Emplaces `AgentIO` (via `agentIO(reg)`).

### `init`

Loads assets, builds the ragdoll, configures `AgentIO`, optionally creates the drawn shape entities, resets the first episode.

### `tick`

Nothing (empty override).

### `finish`

Destroys the ragdoll's Jolt bodies and constraints if built.

## Expected behaviour

- After init the world has an `AnimalBot` context variable with `built == true`, `observationSize() == 2 * (7 + 9 * segments)` and `actionSize() == 8 * joints` (AA.3).
- Without an `AnimalSpawn` entity it logs `AnimalFactory: no entity with AnimalSpawn` and the other animal systems will fail on `ctx().get<AnimalBot>()`.
- A missing body/params/ranges file throws `AssetError` at init.
- The behaviour name sent to the trainer is the body file's `behavior` (one per species).

## Ordering

First of the animal systems in the fixed list, after `RigidBody` and after `WorldTerrain` / `GroundTerrain` / `GroundPlane` (their init must have emplaced `TerrainColliders` and the `GroundField` it reads). `AnimalGaitPlayer`'s init runs after it and needs the built bot. Fixed lists: `RigidBody`, `AnimalFactory`, `TrainerActions@act`, `AnimalDrive@act`, `AnimalSoftGround` (only in `animal_world`), `PhysicsStep`, `AnimalSync`, `AnimalTask`, `AnimalTermination`, `AnimalRewards@observe`, `AnimalObservation@observe`, `AnimalEpisode@observe` (terrain worlds add `WorldTerrain` and `GroundTerrain` before `AnimalFactory`; `player_deer` replaces `TrainerActions@act` with `Policy@act`); demonstrations: `RigidBody`, `GroundPlane` (flat demo world only) or `GroundTerrain`, `AnimalFactory`, `AnimalGaitPlayer`, `PhysicsStep`, `AnimalSync`, `AnimalChecks`, `AnimalRewards@observe`, `AnimalObservation@observe`, `AnimalEpisode@observe`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalSpawn`](../components/AnimalSpawn.md) | **R** (read) | view, get | the first entity with one gives the body, params, ranges and flags |
| [`WalkRoutes`](../components/WalkRoutes.md) | **R** (read) | try_get | on the spawn entity (terrain worlds): copied into the bot for start points and headings |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | only with `draw`: one entity per collision shape |
| [`WorldShape`](../components/WorldShape.md) | **W** (write) | emplace | only with `draw`: segment index, local pose, type and half extents of each shape |
| [`ModelRef`](../components/ModelRef.md) | **W** (write) | emplace | only with `draw`: empty model, a colour per segment |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **W** (write) | emplace | created and filled; reset for the first episode |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | emplace, get | emplaced in preinit; `configure`, `sensor_name`, `sensors` (`nogail_order`), action/reward/done/stats cleared by the reset |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | environment parameters over the params file |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`: the ground the trunk height and falls are measured against |
| [`TerrainColliders`](../components/TerrainColliders.md) | **R** (read) | find | `contains<std::shared_ptr<TerrainColliders>>`: LinearCast bodies and TerrainUsers |
| [`TerrainUsers`](../components/TerrainUsers.md) | **W** (write) | emplace_or_replace | `insert_or_assign` with the ragdoll's body ids |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get, emplace | `physicsWorld(reg)`: bodies and constraints added, teleported to the standing pose |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | draws of the reset: yaw, soft depth, start point, command, order |
| [`Parked`](../components/Parked.md) | **W** (write) | find | set to false by the reset |

## Side effects

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_terrain` | world |
| `animal_demo_view` | world |
| `animal_eval` | world |
| `animal_orders_eval` | world |
| `animal_orders_train` | world |
| `animal_stand` | world |
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `animal_train` | world |
| `animal_view` | world |
| `player_deer` | world |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

