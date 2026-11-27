# AnimalFactory

| | |
|---|---|
| Class | `dy::AnimalFactorySys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (the `AnimalSpawn` component of the world carries them) |
| Runs | world fixed lane, Every (its tick is empty). After `RigidBody` and the ground systems (`GroundPlane`, `GroundTerrain`, `WorldTerrain`), whose init must have made the ground field and colliders; before every other `Animal*` system, which all need the `AnimalBot` it makes |

## Purpose

Makes the world's physical animal: an animal of the library as a ragdoll on Jolt, one agent per world.

## Behaviour

- **preinit**: `agentIO(reg)` emplaces the `AgentIO` context variable (this tells the host the world has an agent).
- **init**:
  1. The first entity with an `AnimalSpawn`; none: an error is logged and nothing else happens (the other systems
     will then fail on the missing `AnimalBot`).
  2. Emplaces `AnimalBot` and `loadAnimalAssets`: the body (`animalBodyPath`: the path as given, else
     `resources/animals/bodies/<id>.body.json`, else the executable's resources), the params
     (`AnimalParams`, format 1, file hash kept), the ranges (`GaitRanges`, hash kept); the spawn's flags. Missing
     files throw `AssetError`.
  3. `bot.ground` = the `std::shared_ptr<GroundField>` context; `bot.routes` = the spawn entity's `WalkRoutes`.
  4. `applyEnvParams`: the params with `AgentEnvParams` over them (`rootReward`, `deathPenalty`, `lifeReward`,
     `rewardFactor`, `fallHeight`, `softResistance`, `softLift`, `headReward`, `modeReward`, `dieOnFall`,
     `randomYaw`).
  5. `buildAnimalRagdoll`: `buildRagdollParts` on the `PhysicsWorld` (bodies and swing-twist constraints, total mass,
     max angular velocity, kinematic bodies for a kinematic spawn, `LinearCast` when there are terrain colliders),
     the state arrays, `frame_size = 7 + 9 x segments`, the first read of the state, and `findHead` (the segment named
     head, else the one furthest forward that is not a leg; the neck up to the shoulders; the muzzle point; the head's
     standing direction and height).
  6. With `TerrainColliders`, `TerrainUsers` is set to the ragdoll's bodies so that `WorldTerrain` builds colliders
     under them.
  7. `AgentIO::configure(behavior, 2 x frame_size, 8 x joints)`, sensor name
     `StackingSensor_size2_VectorSensor_size<frame>`; with `orders`, a second sensor `nogail_order` of 7 values and
     the neck may touch the ground.
  8. With `draw`, one entity per shape of every segment: `Transform`, `WorldShape` (segment, local offset, type and
     extents), `ModelRef` (a colour per segment).
  9. `resetAnimalBot`: params again; for a kinematic body only `demo_restart`; otherwise the episode's soft depth
     (the spawn's, or drawn with `ranges.soft`), the yaw (random when `random_yaw` and not viewing), on a terrain a
     start point and direction from the routes (warning when none is found in the slope band), `standAnimalBot` (the
     standing pose over the origin, raised onto the ground field on a terrain, at rest, warm starts reset) and a first
     command (`speed` of the spawn, or `startCommand` from the ranges); with orders a first order and the speed it
     allows; counters, flags, episode cleared; `AgentIO` action zeroed, reward, done, truncated, stats cleared; the
     world un-parked.
- **finish**: `destroyAnimalRagdoll` removes the Jolt bodies and constraints.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalSpawn` | component | R | view, get |
| `WalkRoutes` | component | R | try_get on the spawn entity |
| `AnimalBot` | context | RW | emplace, filled, reset |
| `AgentIO` | context | RW | emplace (preinit), configure, sensors, reset |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, optional |
| `AgentEnvParams` | context | R | ctx find |
| `PhysicsWorld` | context | RW | bodies and constraints built and placed |
| `TerrainColliders` | context | R | `std::shared_ptr<TerrainColliders>`, contains |
| `TerrainUsers` | context | W | insert_or_assign |
| `WorldRng` | context | RW | reset draws |
| `Parked` | context | W | reset: false |
| `Transform` | component | W | emplace on shape entities |
| `WorldShape` | component | W | emplace, when draw |
| `ModelRef` | component | W | emplace, when draw |

## Side effects

- Reads the body, params and ranges files (and hashes them).
- Creates Jolt bodies and constraints (removed in finish), and shape entities when drawing.
- Logs an error without a spawn, a warning when no route start is found.

## Interactions

The other animal systems (`AnimalDrive`, `AnimalSoftGround`, `AnimalSync`, `AnimalTask`, `AnimalTermination`,
`AnimalRewards`, `AnimalObservation`, `AnimalEpisode`, `AnimalGaitPlayer`, `AnimalChecks`) use its `AnimalBot`.
`AnimalBotSteer` (host) and `AnimalAgentView` read it through `Worlds`.

## Tests and scenes

`AA.1` to `AA.11` (`tests/unit/animal_agents.cpp`, skipped without the generated bodies), `animalStandTest`
(`AA.2`).
