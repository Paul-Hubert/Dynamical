# AgentFactory

`AgentFactorySys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Builds the one HumanBot walker of a world (docs/physical-agents/agent-runtime.md). It reads the scene's [`HumanBotSpawn`](../components/HumanBotSpawn.md) entity, loads the body and params files, makes the Jolt ragdoll, sets up the world's [`AgentIO`](../components/AgentIO.md) and starts the first episode. Every other walker system reads the [`HumanBot`](../components/HumanBot.md) context variable it creates.

## Behaviour

**preinit.** Calls `agentIO(reg)`, which emplaces the world's `AgentIO` context variable when it is missing. That is how the training host knows the world has an agent before `init`.

**init.**
1. Takes the first entity with `HumanBotSpawn`. With none, it logs `AgentFactory: no entity with HumanBotSpawn` and returns. No `HumanBot` is made then, and the later systems that call `reg.ctx().get<HumanBot>()` will fail.
2. Emplaces `HumanBot` and fills it from the spawn: `body = loadBody(resourceFile(spawn.body))`, `base_params = loadParams(resourceFile(spawn.params))`, and the flags `kinematic`, `recording`, `draw`, `view`, `view_speed`, `view_truncate`, `recording_ticks = max_recording_ticks`. `target_speed` starts at the params file's `target_speed`. `resourceFile` looks in `./resources/` first, then in `resources/` next to the executable. A bad file throws `AssetError`.
3. Ground: if the world has a `std::shared_ptr<GroundField>` (made by `GroundTerrain` or `GroundPlane`, which must come earlier in the fixed list), it is kept in `HumanBot::ground`. If the spawn entity has a [`WalkRoutes`](../components/WalkRoutes.md), it is copied into `HumanBot::routes`. Routes without a ground field on a dynamic walker log an error, and the routes are then ignored (both must be set).
4. Applies the environment parameters (`applyEnvParams`, below), then builds the ragdoll at the params file's `total_mass` with `buildRagdollParts` ([ragdoll.cpp](../../../src/logic/agents/ragdoll.cpp)): one body per segment at its rest pose, dynamic or kinematic, on `agent_layer`, collision group 0 with collisions between its own segments disabled, sleeping off, `Discrete` motion quality. When the world has `TerrainColliders`, dynamic segments use `LinearCast` and enhanced internal edge removal. A dynamic walker also gets one `SwingTwistConstraint` per joint (cone swing, twist limits from the body file) with swing and twist motors in `PositionAndVelocity` mode and zero gains. It stores `est0` and the indices of the six leg joints (found by the names `LeftUpLeg`, `LeftLeg`, `LeftFoot`, and the right ones).
5. With terrain colliders, writes `TerrainUsers { bodies }` so that `WorldTerrain` builds colliders around the segments.
6. `AgentIO::configure(behavior, 276, 120)`: 2 stacked frames of 138 observations, 8 actions per joint for 15 joints. `sensor_name` becomes `StackingSensor_size2_VectorSensor_size138`.
7. With `draw`, makes one entity per shape of every segment: `Transform`, [`WorldShape`](../components/WorldShape.md) (segment, type, half extents, local pose) and `ModelRef` (empty path, a colour per segment). `BodySync` poses them.
8. `resetHumanBot(reg)` starts the first episode.

**resetHumanBot** (also called by `Rewards`):
- `applyEnvParams`: `params` = the params file with these `AgentEnvParams` keys on top, when that context variable exists: `rotationSpring`, `rotationDamper`, `maxTorque`, `torqueFactor`, `maxAngularVelocity`, `maxTargetAngularVelocity`, `totalMass`, `pushing`, `pushChance`, `pushForce`, `pulling`, `pullChance`, `pullForce`, `collisionPenalty`, `rewardFactor`, `randomTarget`, `randomSpeed`, `randomInit`, `randomInitChance`, `randomize`, `rootReward`, `headSpringReward`, `headDamperReward`, `winReward`, `deathPenalty`, `dyingHeightFactor`, `lifeReward`, `dyingReward`, `dieOnFall`, `resetOnAlive`, `maxDyingFrames`, `arcFrames`, `continuousSpeed`, `targetSpeedMin`, `targetSpeedMax`, `energyBonusWeight`, `energyScale`, `energySpeedEdge`, `energyMinSpeedFloor`, `energyVelocitySmoothingTau`, `positiveEnergyMultiplier`, `negativeEnergyMultiplier`, `torqueRateWeight`, `statsSettleSeconds`. Booleans are true when the value is over 0.
- With `view`: randomisation off, `target_speed = view_speed`.
- Speed draw: in `continuousSpeed` mode (not recording), uniform in [max(targetSpeedMin, 0), targetSpeedMax], fixed for the episode (an unusable range logs an error and falls back). Otherwise, when randomising (`randomize` and not recording) with `randomSpeed`, one of the params file's `speeds`, equally likely. An env `targetSpeed` then overrides the draw.
- Not recording:
  - If `total_mass` changed since the build, each body's mass and inertia are set again (mass = total × segment percentage, inertia scaled by total / file mass).
  - With routes and a ground field, `drawStart` picks a spawn point and a first direction in the slope band (a warning when none is found after `spawn_tries`); the spawn pose is moved there.
  - The target is placed (`placeTarget`): on routes, 1000 m away along the drawn direction; else, when randomising with `randomTarget`, 20 to 30 m away in a random direction; else 1000 m along -Z.
  - `applySlope` tilts the ground (below).
  - When randomising: a random yaw (with `randomTarget`) and, with chance `randomInitChance` (when `randomInit`), a random rotation about a random axis, lifted 2 m, with the pelvis falling at 4 m/s. On routes without randomising, the walker faces its first direction.
  - On routes (and not lifted), the pose is raised so the lowest sole corner touches the ground (+2 mm).
  - Every body is set to its spawn pose with zero velocity (pelvis: the random init velocity) and the episode's max angular velocity; constraint warm starts are reset; the state is read back and the anchor history zeroed.
- Recording: the bodies are left where the track has them; only the stack starts over.
- The observation history, decision snapshot, counters, flags, window books, energy speed and formula books are cleared; `fresh = true`. `AgentIO` action, reward, done, truncated and stats are cleared.
- DeVita stats of the episode that ends are published here (if it had 4 or more stances and positive work): `DeVita/NegPos ratio`, `DeVita/Pos Work per Stance`, `DeVita/Neg Work per Stance`, `DeVita/Accepted Stances`, and added to the run totals.
- Eval legs (`view_truncate`) start over; `Parked` is set false.

**applySlope.** From `AgentEnvParams`: `slopeAngle` (amplitude, degrees), `slopeRandom` (pick +A or -A, or with `slopeIncludeLevel` also 0, at random), `slopeSign` (fixed sign when not random; 0 gives level), `slopeCompensateSpeed` (default on: target speed × cos angle), `slopeFootReach` (default 0.25 m), `slopeLiftMargin` (default 0.01 m). Every created [`Ground`](../components/Ground.md) box is turned about its top face's centre so that -Z climbs by the angle, and dropped by reach × tan|angle| + margin. Without `AgentEnvParams` the ground stays level.

**tick.** Nothing.

**finish.** If `HumanBot` exists and is built: removes the constraints, removes and destroys the bodies, `built = false`.

## Parameters

None from the scene's system entry. The walker is configured by the `HumanBotSpawn` component, the body and params files, and the `AgentEnvParams` keys listed above.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | init | the first entity of the view; files and flags |
| [WalkRoutes](../components/WalkRoutes.md) | read | init | `try_get` on the spawn entity: routes on a terrain |
| [Transform](../components/Transform.md) | create | init | draw only: one entity per segment shape |
| [WorldShape](../components/WorldShape.md) | create | init | draw only |
| [ModelRef](../components/ModelRef.md) | create | init | draw only: a colour per segment |
| [Ground](../components/Ground.md) | read | init | `applySlope` tilts the box's Jolt body |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AgentIO](../components/AgentIO.md) | create, readwrite | preinit, init | made in preinit; configured, cleared by the reset |
| [HumanBot](../components/HumanBot.md) | create, readwrite | init, finish | the walker's state; parts removed in finish |
| [GroundField](../components/GroundField.md) | read | init | `find`: heights measured from it, spawns on it |
| [TerrainColliders](../components/TerrainColliders.md) | read | init | `contains`: LinearCast segments, `TerrainUsers` |
| [TerrainUsers](../components/TerrainUsers.md) | create, write | init | `insert_or_assign` with the segment body ids |
| [AgentEnvParams](../components/AgentEnvParams.md) | read | init | overrides, `targetSpeed`, `slope*` |
| [WorldRng](../components/WorldRng.md) | readwrite | init | the first episode's draws |
| [Parked](../components/Parked.md) | write | init | set false by the reset |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | init, finish | bodies and constraints added, moved, removed |

## Side effects

- Reads the body file and the params file; throws `AssetError` on a bad one.
- Creates 16 Jolt bodies and, when dynamic, 15 swing-twist constraints added to the physics system; removes them in `finish`.
- Teleports the bodies to the spawn pose and may rewrite their mass properties.
- Tilts the `Ground` box's Jolt body (only with `AgentEnvParams` slope keys).
- Creates the drawn shape entities when `draw` is set.
- Random draws from `WorldRng`.
- Logs: no `HumanBotSpawn` (error), `WalkRoutes` without a ground field (error), no spawn point in the slope band (warning), unusable continuous speed range (error).

## Order and dependencies

Must come after `RigidBody` (the ground prefab's `Ground` body must exist for the slope) and after `WorldTerrain` / `GroundTerrain` / `GroundPlane` when used (it reads their context variables in `init`). It must come before every other walker system: `DriveTargets`, `Disturbances`, `BodySync`, `Task`, `Termination`, `Rewards`, `Observation`, `Episode`, `Energy`, `DeVitaStepStat`, `EnergyFormulas`, `TrackActions`, `GaitRoutes` and the kinematic walk systems (`GaitBase` and the others need `HumanBot::body` for `ensureRig`).

Scenes (all through templates in `resources/scenes/common/`): `humanbot_world` (walker_train, walker_view, walker_eval, devita_train, devita_view), `humanbot_terrain_world` (walker_terrain_train, walker_terrain_eval, walker_terrain_view), `rig_world` (rig_anim, rig_check, walker_demo), `ik_world` (ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain), `ik_demo_world` (walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view).

## Tests

- [tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp): T4.1 to T4.8 (body import, masses, no self collision, spawn clearance), S4.1, S4.3 (an episode runs, kills, resets), DeVita stats leave with the reset.
- [tests/unit/humanbot_joints.cpp](../../../tests/unit/humanbot_joints.cpp): S6.2, T6.1, S6.4.
- [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp): TW.4 to TW.8, TW.11 (terrain spawns, kills and resets, determinism, eval legs).
- [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp): rig_check and walker_train worlds.
