---
title: "AgentFactory"
kind: system
generated: tools/gen_reference.py
class: "AgentFactorySys"
scope: "World"
---
# AgentFactory

Creates the world's HumanBot walker (context variable) from the scene's HumanBotSpawn entity: loads the body and params files, builds the Jolt ragdoll, configures the AgentIO, and starts the first episode.

| | |
|---|---|
| Kind | system |
| Class | `AgentFactorySys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:305`](../../../src/logic/agents/humanbot.h#L305), [`src/logic/agents/humanbot.cpp:482`](../../../src/logic/agents/humanbot.cpp#L482), [`src/logic/agents/humanbot.cpp:486`](../../../src/logic/agents/humanbot.cpp#L486), [`src/logic/agents/humanbot.cpp:540`](../../../src/logic/agents/humanbot.cpp#L540), [`src/logic/agents/humanbot.cpp:42`](../../../src/logic/agents/humanbot.cpp#L42), [`src/logic/agents/humanbot.cpp:317`](../../../src/logic/agents/humanbot.cpp#L317), [`src/logic/agents/ragdoll.cpp:62`](../../../src/logic/agents/ragdoll.cpp#L62) |

## Functionality

`AgentFactory` is the entry point of every HumanBot world (the physical human walker of docs/physical-agents/agent-runtime.md). In `preinit` it only makes sure the world has an `AgentIO` context variable (`agentIO(reg)`, agent_io.h), which is what tells the training host the world holds an agent before anything else exists.

In `init` it takes the **first** entity with a `HumanBotSpawn` (an error is logged and nothing is built when there is none), emplaces the `HumanBot` context variable and fills it: `loadBody(resourceFile(spawn.body))` and `loadParams(resourceFile(spawn.params))` (files under `resources/`, relative to the working directory, else next to the executable: `resourceFile`, humanbot.cpp:474), the spawn flags (`kinematic`, `recording`, `draw`, `view`, `view_speed`, `view_truncate`, `max_recording_ticks`), and the initial target speed from the params. It copies the world's ground field (`std::shared_ptr<GroundField>` context variable, set by `GroundPlane` / `GroundTerrain` in their preinit) into `bot.ground`, and the spawn entity's `WalkRoutes` component into `bot.routes` (logs an error when routes are set on a dynamic bot without a ground field). The env params are applied once (`applyEnvParams`), but the mass is forced back to the params file's `total_mass` for the build.

`buildRagdoll` (humanbot.cpp:42) calls `buildRagdollParts` (ragdoll.cpp:62): one Jolt body per body-file segment (capsules / boxes / spheres in a `RotatedTranslatedShape` or `StaticCompoundShape`, wrapped in `OffsetCenterOfMassShape`; mass and inertia from the file scaled to the params mass; friction, restitution, damping from the file; `agent_layer`; no sleeping; a `GroupFilterTable` so segments never collide with each other), and for a dynamic bot one `SwingTwistConstraint` per joint (cone swing limits, twist limits, position+velocity motors with zero gains). When the world has `TerrainColliders` the dynamic bodies use `LinearCast` and enhanced internal edge removal. The joint indices of both hips, knees and ankles (`LeftUpLeg`, `LeftLeg`, `LeftFoot`, ...) and `est0` (head-to-foot height at the spawn pose) are cached. With terrain colliders it writes the `TerrainUsers` context variable with the bot's body ids so `WorldTerrain` meshes colliders around them.

The AgentIO is configured as behaviour `params.behavior` (default `HeidelBotBehavior`), 276 observations (2 stacked frames of 138) and 120 actions (8 per joint x 15), sensor name `StackingSensor_size2_VectorSensor_size138`. With `draw`, one entity per collision shape is created with `Transform`, `WorldShape` (segment, local offset, box/sphere/capsule half extents) and a coloured `ModelRef` (empty path) for `WorldView`. Finally it calls `resetHumanBot` to start the first episode (see `Rewards` for what a reset does).

`finish` removes every constraint and removes + destroys every body of the ragdoll and marks the bot unbuilt.

## Lifecycle

### `preinit`

`agentIO(reg)`: creates the AgentIO context variable if missing.

### `init`

Reads HumanBotSpawn (+ WalkRoutes), emplaces HumanBot, loads assets, builds the ragdoll, sets TerrainUsers, configures AgentIO, creates WorldShape entities when `draw`, calls `resetHumanBot`.

### `tick`

Empty.

### `finish`

Removes the constraints and bodies from the Jolt world.

## Expected behaviour

- Exactly one HumanBot per world; only the first HumanBotSpawn entity is used.
- After init `HumanBot::built` is true, `bodies.size()` equals the body file's segment count (16) and `constraints.size()` the joint count (15), or 0 constraints for a kinematic bot.
- AgentIO observation size 276, action size 120.
- Asset errors (`AssetError`) from a bad body/params file propagate out of init.

## Ordering

Listed right after `RigidBody` (and `WorldTerrain` / `GroundTerrain` / `GroundPlane` in terrain and IK worlds) in the fixed list: the ground field must exist before `init` (GroundPlane/GroundTerrain create it in `preinit`, so their position after AgentFactory in `ik_world` is fine). Every other HumanBot system assumes the HumanBot context variable exists (they `get` it). Used by: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`); ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view, get | first entity: body/params files and flags |
| [`WalkRoutes`](../components/WalkRoutes.md) | **R** (read) | try_get | on the spawn entity: copied into `bot.routes` (terrain walker) |
| [`Ground`](../components/Ground.md) | **R** (read) | view | through `resetHumanBot` -> `applySlope` (humanbot_energy.cpp:178): `created()`, `body`, `top_y`, `size` of every flat ground box; the box's Jolt body (not the component) is tilted and lowered for the episode's slope |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | on the WorldShape entities when `draw` |
| [`WorldShape`](../components/WorldShape.md) | **W** (write) | emplace | one per collision shape when `draw` |
| [`ModelRef`](../components/ModelRef.md) | **W** (write) | emplace | colour of the drawn shape (path empty) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | created in preinit; `configure(behavior, 276, 120)`, sensor name; cleared by the reset; `agentIO(reg)`: action zeroed, reward/done/truncated cleared, stats cleared then the previous episode's DeVita/* stats published |
| [`HumanBot`](../components/HumanBot.md) | **W** (write) | emplace | the walker's whole state |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`, copied into `bot.ground` |
| [`TerrainColliders`](../components/TerrainColliders.md) | **R** (read) | contains | `std::shared_ptr<TerrainColliders>`: switches the ragdoll to LinearCast and enables TerrainUsers |
| [`TerrainUsers`](../components/TerrainUsers.md) | **W** (write) | insert_or_assign | the ragdoll's body ids, for WorldTerrain |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | env params applied over the params file each episode (`applyEnvParams`, humanbot.cpp:97: rotationSpring, maxTorque, totalMass, pushing, rewards, continuousSpeed, energy*, ...), `targetSpeed` overrides the drawn speed, slope* keys in `applySlope` |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | speed draw, target/yaw draw, random init, slope sign, spawn point and direction draws (`drawStart`, `drawDirection`) |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for episode and arc lengths |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)`: bodies teleported to the spawn pose (`SetPositionRotationAndVelocity`), mass properties rewritten when `totalMass` changed, max angular velocity set, constraint warm starts reset |
| [`Parked`](../components/Parked.md) | **W** (write) | find | set to false: the world runs again |

## Side effects

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `rig_anim` | world |
| `rig_check` | world |
| `walker_demo` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## Tests

- T4.*, S4.*, S8.*, T6.3, T8.* tests/unit/humanbot.cpp
- S6.*, T6.1 tests/unit/humanbot_joints.cpp
- S5.*, S7.5, S8.4, T9.2 tests/unit/humanbot_rig.cpp
- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../physical-agents/agent-runtime.md)
- [docs/physical-agents/physics.md](../../physical-agents/physics.md)
- [docs/physical-agents/assets.md](../../physical-agents/assets.md)
- [docs/physical-agents/reports/terrain-walker.md](../../physical-agents/reports/terrain-walker.md)

