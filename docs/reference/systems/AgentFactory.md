# AgentFactory

| | |
|---|---|
| Class | `dy::AgentFactorySys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` (`registerHumanBot`) — scope World, needs renderer no |
| Params | none (everything comes from the `HumanBotSpawn` component and the files it names) |
| Runs | world fixed lane, every tick (its `tick` is empty: the work is in preinit, init and finish). In the walker templates it comes after `RigidBody` and, on terrain, after `WorldTerrain` and `GroundTerrain` / `GroundPlane`, before every other HumanBot system |

## Purpose

Creates the one HumanBot walker of a world (docs/physical-agents/agent-runtime.md): the `HumanBot` context variable, its Jolt
ragdoll, the world's `AgentIO` and the first episode. It is the factory for the human walker used in training
(`humanbot_world`, `humanbot_terrain_world`), in the kinematic walk (`ik_world`, `ik_demo_world`) and in track playback
(`rig_world`).

## Behaviour

**preinit**: `agentIO(reg)` emplaces an empty `AgentIO` context variable. Its presence before init tells the training host
that this world holds a (world) agent.

**init**:
1. Takes the first entity with `HumanBotSpawn`. With none it logs `AgentFactory: no entity with HumanBotSpawn` and returns:
   no `HumanBot` exists and every other HumanBot system will then fail on `ctx().get<HumanBot>()`.
2. Emplaces `HumanBot`, loads the body file (`loadBody`) and the params file (`loadParams`) through `resourceFile()`
   (`resources/<path>` in the working directory, else next to the executable). Copies `kinematic`, `recording`, `draw`,
   `view`, `view_speed`, `view_truncate`, `max_recording_ticks`; `target_speed` = the params file's.
3. Copies the world's `std::shared_ptr<GroundField>` (when a `GroundPlane` / `GroundTerrain` ran before) into
   `HumanBot::ground`, and a `WalkRoutes` component of the spawn entity into `HumanBot::routes`. A dynamic walker with
   `WalkRoutes` and no ground field logs an error (routes are then ignored).
4. `applyEnvParams`: `params` = file params overridden by every known key of `AgentEnvParams` (rotationSpring,
   maxTorque, totalMass, pushing, randomTarget, energy*, statsSettleSeconds ...). The build mass is forced back to the
   file's `total_mass` (a different env mass is applied at the first reset).
5. `buildRagdoll` -> `buildRagdollParts` (`ragdoll.cpp`): one Jolt body per segment (16) at the rest pose, shape from
   the body file with its centre of mass offset, mass and inertia overridden, friction / restitution / damping from the
   file, `Discrete` motion quality (`LinearCast` + enhanced internal edge removal when the world has `TerrainColliders`),
   sleeping off, a `GroupFilterTable` so no two segments collide, user data `(group << 32) | segment`. When dynamic, one
   `SwingTwistConstraint` per joint (15) at the anchor, cone swing limits and twist limits from the file, both motors in
   `PositionAndVelocity` mode with zero gains. Records `est0` and the hip / knee / ankle joint indices.
6. With terrain colliders, `insert_or_assign(TerrainUsers { bodies })`: `WorldTerrain` builds colliders around them.
7. `AgentIO::configure(behavior, 276, 120)`, sensor name `StackingSensor_size2_VectorSensor_size138`.
8. With `draw`, one entity per collision shape: `Transform`, `WorldShape` (segment, local pose, type and size) and a
   `ModelRef` with an empty path and a colour per segment.
9. `resetHumanBot` starts the first episode (see below).

**resetHumanBot** (also called by `Rewards`): applies env params again; in view mode turns randomisation off and uses
`view_speed`; draws the speed (`continuousSpeed`: uniform in [targetSpeedMin, targetSpeedMax]; else one of `speeds` when
randomising); `targetSpeed` from env params overrides. When not recording: updates segment masses when `totalMass` changed,
draws a spawn point and first direction with `drawStart` on terrain routes, places the target (route direction x 1000 m,
random 20 to 30 m away when `randomTarget`, else 1000 m toward -z), tilts the ground (`applySlope`: `Ground` boxes turned
about their top face by `slopeAngle` with sign / random choice, target speed times cos(slope) when compensating), draws a
random yaw and the random-init tumble (lift 2 m, -4 m/s), lowers the spawn pose onto the terrain by the highest sole
corner, teleports every body, resets the constraints' warm start and reads the state back. Then clears the observation
history, the snapshot, the counters and flags, the energy and formula books, `AgentIO` action / reward / done / stats,
publishes the last episode's `DeVita/*` stats (4 stances or more), opens a walk leg (eval) and un-parks the world.

**finish**: removes the constraints and removes / destroys the bodies; `built = false`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentIO` | context | RW | emplaced in preinit, configured in init, cleared by the reset |
| `HumanBotSpawn` | component | R | view, get (first entity) |
| `WalkRoutes` | component | R | try_get on the spawn entity |
| `HumanBot` | context | RW | emplaced and filled |
| `GroundField` | context | R | find (`std::shared_ptr<GroundField>`) |
| `TerrainColliders` | context | R | contains (`std::shared_ptr<TerrainColliders>`) |
| `TerrainUsers` | context | W | insert_or_assign |
| `Transform`, `WorldShape`, `ModelRef` | component | W | emplace on new shape entities (draw) |
| `AgentEnvParams` | context | R | find |
| `WorldRng` | context | RW | draws |
| `PhysicsWorld` | context | RW | bodies and constraints created, teleported, destroyed |
| `Ground` | component | R | view (applySlope moves its Jolt body) |
| `Parked` | context | W | find, value = false |

## Side effects

- 16 Jolt bodies and, for a dynamic walker, 15 constraints added to the world's `PhysicsSystem`; removed in finish.
- Reads the body and params JSON files; `AssetError` on a malformed file.
- Creates shape entities when `draw`.
- Moves the `Ground` boxes' Jolt bodies (slope).
- Logs: no spawn entity (error), routes without ground (error), no spawn point in the band after N draws (warning),
  unusable continuous speed range (error).

## Interactions

- Before: `RigidBody` (the `Ground` box bodies must exist for `applySlope`), `WorldTerrain` (TerrainColliders),
  `GroundTerrain` / `GroundPlane` (the ground field is copied at init).
- After: every system reading `HumanBot` (`DriveTargets`, `BodySync`, `Task`, `Termination`, `Rewards`, `Observation`,
  `Episode`, `Energy`, the gait systems through `ensureRig`, `RigPoseApply`, `TrackActions`).

## Tests and scenes

`tests/unit/humanbot.cpp` (T4.*, S4.1, S4.3: episodes run, kills and resets), `tests/unit/humanbot_rig.cpp`,
`tests/unit/humanbot_joints.cpp`, `tests/unit/terrain_walker.cpp` (TW.5, TW.6: spawn on terrain), `tests/unit/ik_gait.cpp`.
