# AnimalFactory

`AnimalFactorySys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Makes the physical animal of a world (docs/physical-agents/reports/animal-agents.md): reads the scene's [`AnimalSpawn`](../components/AnimalSpawn.md), loads the body, params and ranges it names, builds the ragdoll on Jolt, sets up the agent's observation and action sizes, and starts the first episode. Every other `Animal*` world system works on the [`AnimalBot`](../components/AnimalBot.md) context variable it creates.

## Behaviour

**preinit**: `agentIO(reg)` emplaces the [`AgentIO`](../components/AgentIO.md) context variable.

**init**:
1. Takes the first entity with `AnimalSpawn`; with none, logs an error and returns (the other systems then fail on `ctx().get<AnimalBot>()`).
2. Emplaces `AnimalBot` and `loadAnimalAssets()`: body file (`animalBodyPath(body)`: the path as given, else `resources/animals/bodies/<id>.body.json`, else the executable's resources), params file and ranges file (via `libraryResourceFile`, SHA-256 kept). Missing or malformed files throw (`AssetError`). Copies `kinematic`, `recording`, `draw`, `view`, `view_truncate` from the spawn.
3. Keeps the world's `std::shared_ptr<GroundField>` and the spawn entity's [`WalkRoutes`](../components/WalkRoutes.md) when present. Applies `AgentEnvParams` over the file params (`rootReward`, `deathPenalty`, `lifeReward`, `rewardFactor`, `fallHeight`, `softResistance`, `softLift`, `headReward`, `modeReward`, `dieOnFall`, `randomYaw`).
4. `buildAnimalRagdoll()`: Jolt bodies and constraints of the body's segments (`buildRagdollParts`; kinematic when the spawn says so, `LinearCast` when the world has terrain colliders), state arrays, frame size `7 + 9 x segments`, the head segment, its muzzle and its neck. With terrain colliders, sets `TerrainUsers` to the ragdoll's bodies.
5. `AgentIO`: `configure(behavior, 2 x frame, 8 x joints)`, sensor name `StackingSensor_size2_VectorSensor_size<frame>`; with `orders`, a second sensor `nogail_order` of 7 values, and the neck may touch the ground.
6. With `draw`: one entity per shape of every segment, with `Transform`, [`WorldShape`](../components/WorldShape.md) and a coloured [`ModelRef`](../components/ModelRef.md), for WorldView.
7. `resetAnimalBot()`: params again, soft depth of the episode (the spawn's, or drawn from the ranges' `soft`), yaw (random unless `random_yaw` is off or a view), on routes a start in the slope band (warning if none found), stands the ragdoll there (`standAnimalBot`: teleport to the standing pose, raised onto the ground field when routed), first command; with orders, the first order and the speed it allows; counters and flags cleared, `AgentIO` action, reward, done, truncated and stats cleared, `Parked` false. A kinematic bot only gets `demo_restart = true` (the [AnimalGaitPlayer](AnimalGaitPlayer.md) starts the walk).

**tick**: nothing.

**finish**: removes the ragdoll from Jolt.

## Parameters
None. Everything comes from the `AnimalSpawn` component (scene keys `body`, `params`, `ranges`, `gait`, `motion`, `recording`, `draw`, `view`, `view_truncate`, `speed`, `recording_decisions`, `warmup`, `soft_depth`, `heading`, `orders`) and the environment parameters above.

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [AnimalSpawn](../components/AnimalSpawn.md) | read | init | what to build |
| [WalkRoutes](../components/WalkRoutes.md) | read | init | terrain routes, on the spawn entity |
| [WorldShape](../components/WorldShape.md) | create | init | drawn shapes (`draw`) |
| [Transform](../components/Transform.md) | create | init | on the shape entities |
| [ModelRef](../components/ModelRef.md) | create | init | colour of the shapes |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | create, readwrite | init, finish | the animal |
| [AgentIO](../components/AgentIO.md) | create, readwrite | preinit, init | sizes, sensors; cleared by the reset |
| [GroundField](../components/GroundField.md) | read | init | `std::shared_ptr<GroundField>`, terrain worlds |
| [AgentEnvParams](../components/AgentEnvParams.md) | read | init | parameter overrides |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | init, finish | ragdoll added, placed, removed |
| [TerrainColliders](../components/TerrainColliders.md) | read | init | presence only |
| [TerrainUsers](../components/TerrainUsers.md) | create | init | the ragdoll's bodies need terrain colliders |
| [WorldRng](../components/WorldRng.md) | readwrite | init | reset draws |
| [Parked](../components/Parked.md) | write | init | unparked by the reset |

## Side effects
- Reads the body, params and ranges files; an exception escapes when one is missing.
- Adds Jolt bodies and constraints; removes them at finish.
- Creates shape entities with `draw`.
- Logs: error without `AnimalSpawn`, warning when no route start is found.

## Order and dependencies
First of the animal systems in a world's fixed lane, after `RigidBody` and the terrain systems (`WorldTerrain`, `GroundTerrain`, `GroundPlane`) that put the ground field in the context. Templates `animal_world`, `animal_orders_world`, `animal_terrain_world`, `animal_demo_world`, `animal_demo_terrain_world` (scenes `animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer`, `animal_orders_train`, `animal_orders_eval`, `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view`, `animal_demo`, `animal_demo_view`, `animal_demo_terrain`).

## Tests
`AA.2`..`AA.11` in `tests/unit/animal_agents.cpp` load those scenes (skipped without the generated bodies); `animalStandTest` (scene `animal_stand`) is `AA.2`.
