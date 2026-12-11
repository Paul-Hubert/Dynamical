---
title: "HumanBot"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/humanbot.h:227"
registered_as: ""
---
# HumanBot

The HumanBot walker of a world: body and params, the Jolt ragdoll, its state, command, episode counters and the energy / DeVita / formula books.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/humanbot.h:227`](../../../src/logic/agents/humanbot.h#L227) |

## Description

One per world (docs/physical-agents/agent-runtime.md), created by `AgentFactory` from `HumanBotSpawn`. Nested types (all in humanbot.h): `RagdollState` (per segment position, rotation, linear and angular velocity; per joint anchor previous position and finite-difference velocity; `history_valid`), `DecisionSnapshot` (spine, target velocity `tsv`, target speed of the last observation, against which the window is rewarded), `EnergyBooks` (per tick and per window positive / negative motor work, `JointWork` per joint: torque N m, mid-step relative omega, work J; contact impulses per segment; energy; torque variation; cumulative closure residuals), `DeVitaBooks` (two `StanceWindow<SagittalWork>`, strikes, per-episode sums and run totals), `FormulaBooks` (previous state, Lagrangian, per-limb `StanceWindow<FormulaStanceWork>`, `FormulaTotals` of the three energy formulas and their verification), `WalkLeg` (eval: a stretch between two targets: from, to, direction, ticks, strikes, fell). Methods: `groundUnder(p)` (ground field height under p or p.y), `currentHeight()` (head over the lower foot, each over the ground under it when there is a field), `isDying()` (< dying_height_factor x est0). Positions in metres, world frame (Y up); 16 segments, 15 joints (`humanbot_joints`).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `body` | `std::shared_ptr<const BodyDef>` | null | the body file (segments, joints, shapes, masses) |
| `base_params` | `std::shared_ptr<const AgentParams>` | null | the params file |
| `params` | `AgentParams` |  | base_params + env params, refreshed each episode |
| `kinematic, recording, draw, view, view_truncate` | `bool` | false | from HumanBotSpawn |
| `view_speed` | `float` | 1.36 | m/s |
| `recording_ticks` | `int` | 1000 | episode length while recording |
| `built` | `bool` | false | the ragdoll exists |
| `bodies` | `std::vector<JPH::BodyID>` |  | one per segment |
| `constraints` | `std::vector<JPH::Ref<JPH::SwingTwistConstraint>>` |  | one per joint (empty when kinematic) |
| `frame1, frame2` | `std::vector<glm::quat>` |  | constraint frame in the parent / child body (X twist, Y plane, Z normal) |
| `built_mass` | `float` | 0 | kg the bodies currently have |
| `state` | `RagdollState` |  | world state of every segment (BodySync) |
| `est0` | `float` | 1 | head-foot height at the spawn pose, m |
| `target` | `glm::vec3` | 0 | world point the walker heads to |
| `target_speed` | `float` | 0 | m/s commanded |
| `continuous_speed_mode` | `bool` | false | speed drawn from [min, max] at reset only |
| `snapshot` | `DecisionSnapshot` |  | command of the last observation |
| `previous_frame` | `std::array<float, 138>` | zeros | older half of the observation stack |
| `tick, decisions, window_ticks, arc_ticks, dying_ticks` | `int` | 0 | episode counters (physics ticks, decisions, ticks in the window, ticks since the target moved, ticks dying) |
| `dying, killed, truncated, pending_reset, fresh` | `bool` | false | episode flags |
| `cumulative_reward` | `double` | 0 | episode return |
| `target_clamps` | `uint64_t` | 0 | target orientations Jolt clamped |
| `books` | `EnergyBooks` |  | Energy system |
| `devita` | `DeVitaBooks` |  | DeVitaStepStat |
| `formulas` | `FormulaBooks` |  | EnergyFormulas (eval) |
| `left_hip, left_knee, left_ankle, right_hip, right_knee, right_ankle` | `int` | -1 | joint indices |
| `head_max_speed, head_max_error, head_max_height, head_min_height, root_max_speed, root_max_error, root_max_distance` | `float` | 0 (head_min_height 10) | Unity's running extremes for the stats |
| `slope_angle` | `float` | 0 | params default for the slope, degrees |
| `slope_applied` | `float` | 0 | this episode's ground tilt, degrees |
| `energy_speed` | `float` | 0 | smoothed horizontal speed of the energy reward, m/s |
| `energy_speed_valid` | `bool` | false |  |
| `ground` | `std::shared_ptr<GroundField>` | null | the world's ground field (null on the flat ground prefab) |
| `routes` | `std::optional<WalkRoutes>` | none | set: episodes spawn and head where the ground stays in the slope band |
| `origin` | `glm::vec3` | 0 | this episode's spawn point on the ground |
| `spawn_spine` | `glm::vec3` | 0 | spine at the episode's start |
| `route_lost` | `bool` | false | no direction in the band: the episode is truncated |
| `spawn_tries` | `int` | 0 | points drawn for this spawn |
| `legs` | `std::vector<WalkLeg>` | {} | eval stretches of this episode |
| `leg_open` | `bool` | false |  |

## Lifecycle

Emplaced by AgentFactory::init; reset each episode by `resetHumanBot` (from AgentFactory and Rewards); bodies removed in AgentFactory::finish; lives with the world registry.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Disturbances](../systems/Disturbances.md), [Fabrik](../systems/Fabrik.md), [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [RigPoseApply](../systems/RigPoseApply.md), [TrackActions](../systems/TrackActions.md), [WalkerView](../systems/WalkerView.md) |
| **W** write | [AgentFactory](../systems/AgentFactory.md) |
| **RW** readwrite | [BodySync](../systems/BodySync.md), [DeVitaStepStat](../systems/DeVitaStepStat.md), [DriveTargets](../systems/DriveTargets.md), [Energy](../systems/Energy.md), [EnergyFormulas](../systems/EnergyFormulas.md), [Episode](../systems/Episode.md), [GaitRoutes](../systems/GaitRoutes.md), [Observation](../systems/Observation.md), [Rewards](../systems/Rewards.md), [Task](../systems/Task.md), [Termination](../systems/Termination.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | emplace | the walker's whole state |
| [BodySync](../systems/BodySync.md) | system | World | **RW** | get | `state` (positions, rotations, velocities, anchor velocities), `tick`, `window_ticks` |
| [DeVitaStepStat](../systems/DeVitaStepStat.md) | system | World | **RW** | get | writes `devita` (DeVitaBooks); reads books, state, target, params, joint indices |
| [Disturbances](../systems/Disturbances.md) | system | World | **R** | get | params (randomize, pushing, push_chance, push_force, total_mass), body ids |
| [DriveTargets](../systems/DriveTargets.md) | system | World | **RW** | get | params, body joints, constraints (motor settings written), `target_clamps`, `decisions`, `window_ticks` |
| [Energy](../systems/Energy.md) | system | World | **RW** | get | writes `books` (EnergyBooks); reads state, params, body, constraints |
| [EnergyFormulas](../systems/EnergyFormulas.md) | system | World | **RW** | get | writes `formulas` (FormulaBooks, totals); reads state, params, body, constraints, books, target |
| [Episode](../systems/Episode.md) | system | World | **RW** | get | reads `killed`, `truncated`; writes `fresh`, `pending_reset` |
| [Fabrik](../systems/Fabrik.md) | system | World | **R** | find | ensureRig: the body |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | find | ensureRig: the body |
| [GaitBase](../systems/GaitBase.md) | system | World | **R** | find | ensureRig: the body |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | find | ensureRig: the body; `state`: the bodies' poses |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | find | ensureRig: the body |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | find | ensureRig: the body |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | find, get | `previous_frame` zeroed, `state.history_valid` cleared |
| [Observation](../systems/Observation.md) | system | World | **RW** | get | writes `snapshot`, `previous_frame`; reads state, target, body, est0, ground |
| [Rewards](../systems/Rewards.md) | system | World | **RW** | get | everything the reset rewrites; snapshot, books, energy speed, running maxima, cumulative reward |
| [RigPoseApply](../systems/RigPoseApply.md) | system | World | **R** | find | body ids, kinematic |
| [Task](../systems/Task.md) | system | World | **RW** | get | `arc_ticks`, `target`, `target_speed`, `route_lost`, `legs`, `leg_open`; reads params, state, routes, ground |
| [Termination](../systems/Termination.md) | system | World | **RW** | get | `dying`, `dying_ticks`, `killed`, `truncated`, legs; reads state, est0, params, ground, route_lost |
| [TrackActions](../systems/TrackActions.md) | system | World | **R** | find, get | body name and body ids |
| [WalkerView](../systems/WalkerView.md) | system | Host | **R** | find | World context: `built`, `state` positions/velocities, `body` indices, `target`, `target_speed`, `ground`, `tick`, `decisions`, `currentHeight()`, `params.dying_height_factor`, `est0`, `cumulative_reward`. |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [BodySync](../systems/BodySync.md)

- Emplaces PhysicsPose on drawn shape entities.

### [DeVitaStepStat](../systems/DeVitaStepStat.md)

_None._

### [Disturbances](../systems/Disturbances.md)

- Applies Jolt impulses.
- Consumes WorldRng draws every tick when pushing is on.

### [DriveTargets](../systems/DriveTargets.md)

- Writes Jolt SwingTwistConstraint motor settings and targets.

### [Energy](../systems/Energy.md)

- Reads Jolt constraint lambdas.

### [EnergyFormulas](../systems/EnergyFormulas.md)

- Sets the Jolt PhysicsSystem's ContactImpulseListener (once per world).

### [Episode](../systems/Episode.md)

- Parks the world.

### [Fabrik](../systems/Fabrik.md)

_None._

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

### [Observation](../systems/Observation.md)

_None._

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [RigPoseApply](../systems/RigPoseApply.md)

- Moves Jolt bodies.
- Logs an error once per process when the bot is dynamic (static flag).

### [Task](../systems/Task.md)

- Draws from WorldRng.
- Samples the GroundField (marching cubes blocks may be meshed and cached in TerrainField).

### [Termination](../systems/Termination.md)

- Parks the world (SystemSet skips non-observe systems).

### [TrackActions](../systems/TrackActions.md)

- Reads `resources/agents/tracks/*.track.json` (+ binary).
- Throws AssetError on a mismatched track.

### [WalkerView](../systems/WalkerView.md)

- ImGui window `Walker`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/train_host.cpp:289`](../../../src/train/train_host.cpp#L289) | **R** | eval/replay: segment poses for replays, killed / tick / legs / devita / formulas totals summed over worlds, target speed for CoT tables |
| [`src/view/walker_view.cpp:30`](../../../src/view/walker_view.cpp#L30) | **R** | camera follows the spine and the target |
| [`src/logic/agents/rig_pose.cpp:159`](../../../src/logic/agents/rig_pose.cpp#L159) | **R** | ensureRig: the body of the rig |

