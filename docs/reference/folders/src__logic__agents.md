---
title: "src/logic/agents"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/agents/`

The physical agents of the training worlds: the HumanBot walker on Jolt (ragdoll, act / observe systems, rewards, energy books), the kinematic walk that records its demonstrations (procedural gait + FABRIK inverse kinematics on a ground field), walk routes on the marching cubes terrain, the shared agent interface with the training host (AgentIO), the ragdoll builder shared with the animals, and two small fixtures (sphere_roll, pursuit). Every system here is World scope: it runs in a world registry's fixed lane.

## How it fits together

**Agent interface.** `AgentIO` (agent_io.h) is what the training host (`src/train/worlds_env.cpp`, `train_host.cpp`) and policy inference (`src/onnx/`) exchange with a world: a context variable for one-agent worlds (HumanBot, sphere roller, animal walker) or a component for worlds of many agents (pursuit, sandbox, with the `AgentsReset` flag). `AgentEnvParams` carries the trainer's environment parameters into the world.

**HumanBot walker** (humanbot.*, humanbot_energy.cpp, humanbot_formulas.cpp, humanbot_assets.*, ragdoll.*; docs/physical-agents/agent-runtime.md). Templates `common/humanbot_world.json` and `common/humanbot_terrain_world.json` list the fixed lane: `RigidBody`, (`WorldTerrain`, `GroundTerrain`), `AgentFactory` (builds the `HumanBot` context variable and the ragdoll from `HumanBotSpawn`), `TrainerActions@act` (sphere_roller.cpp: action from the host or a policy), `DriveTargets@act` (actions -> swing-twist motors), `Disturbances`, `PhysicsStep`, `BodySync` (Jolt -> `HumanBot::state`), `Energy`, `EnergyFormulas`, `Task` (target re-placement), `Termination` (fall parks the world, time truncation), `DeVitaStepStat`, then the observe phase `Rewards@observe` (reset or reward + stats), `Observation@observe` (snapshot + 2 x 138 observation), `Episode@observe` (done, pending reset). Body, params and pose-track files are loaded by humanbot_assets.cpp (Unity export converted to the engine frame). `rig_world` replaces the actions with `TrackActions` playing a `PoseTrackPlayer` track on kinematic bodies (demonstrations from Unity clips).

**Kinematic walk** (gait.*, ik.*, rig_pose.*, ground_field.*; docs/physical-agents/ik-gait.md). On the `HumanBotSpawn` entity, `ensureRig` adds `Rig` (RigModel: the body's kinematic tree) and `RigPose` (joint angles). Lane of `common/ik_world.json`: `GaitBase` (clock, command, pelvis/trunk/arms) -> `GaitFootIK` (footprints, swing; leg `IKChain` / `IKTarget` entities) -> `GaitHandIK` (scrambling holds; arm chains) -> `GaitBalance` (pelvis height and CoM placement, `BalanceState`) -> `Fabrik` (solves every chain with targets into the RigPose) -> `RigPoseApply` (MoveKinematic of the kinematic HumanBot bodies) -> `PhysicsStep` -> `BodySync` -> `GaitChecks` (`GaitReport`) -> `Observation@observe`. The ground is a `GroundField` context variable: `GroundPlane` (tilted plane) or `GroundTerrain` (marching cubes of the TerrainGenerator), made in preinit.

**Routes** (walk_routes.*; docs/physical-agents/reports/terrain-walker.md). `WalkRoutes` bounds slopes along and across a path; `drawStart` / `drawDirection` are used by the HumanBot's reset and `Task` on terrain, and by `GaitRoutes`, which turns the kinematic walk into recorded demonstration episodes (`common/ik_demo_world.json`: walker_demo_gait, walker_demo_terrain) by setting `AgentIO::recordable` / `done`.

**Entry points.** `registerHumanBot`, `registerIK`, `registerGroundField`, `registerGait`, `registerWalkRoutes` (called from `src/scene/system_registry.cpp:199`), plus the sphere roller's and pursuit's own register functions. The ragdoll builder (`buildRagdollParts`) and `WorldShape`, `AgentIO`, `GroundField`, `WalkRoutes` are reused by `src/logic/animals/` and `src/logic/sandbox/`.

## Files

| File | Role |
|---|---|
| [`agent_env_params.h`](../../../src/logic/agents/agent_env_params.h) | `AgentEnvParams` world context variable: the trainer's environment parameters |
| [`agent_io.h`](../../../src/logic/agents/agent_io.h) | `AgentIO` (context variable or component), `AgentSensor`, `AgentStat`, `AgentsReset`, `agentIO(reg)`: the agent/host interface |
| [`gait.cpp`](../../../src/logic/agents/gait.cpp) | GaitBase, GaitFootIK, GaitHandIK, GaitBalance, GaitChecks; foot/hand geometry, footprint fitting, foot poses; component registration of GaitCommand and GaitParams |
| [`gait.h`](../../../src/logic/agents/gait.h) | kinematic walk components (`GaitCommand`, `GaitParams`, `GaitState`, `BalanceState`, `GaitReport`, foot/hand geometry and state) and the five gait systems |
| [`ground_field.cpp`](../../../src/logic/agents/ground_field.cpp) | plane and marching cubes ground fields (block cache, ray-down queries), GroundPlane / GroundTerrain preinit, registration |
| [`ground_field.h`](../../../src/logic/agents/ground_field.h) | `GroundField` interface, `PlaneField`, `TerrainField`, `groundField(reg)`, GroundPlane and GroundTerrain systems |
| [`humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) | AgentFactory, DriveTargets, Disturbances, BodySync, Task, Termination, Rewards, Observation, Episode, TrackActions; episode reset, env params, observation `observeV2`, registration |
| [`humanbot.h`](../../../src/logic/agents/humanbot.h) | `HumanBot` context variable and its books, `HumanBotSpawn`, `WorldShape`, `PoseTrackPlayer`, observation layout constants, the HumanBot system classes |
| [`humanbot_assets.cpp`](../../../src/logic/agents/humanbot_assets.cpp) | JSON loaders `loadBody` / `parseBody`, `loadTrack`, `loadParams` / `parseParams`, `fileSha256` |
| [`humanbot_assets.h`](../../../src/logic/agents/humanbot_assets.h) | body (`BodyDef`, `SegmentDef`, `JointDef`, `ShapeDef`), pose track (`PoseTrack`) and params (`AgentParams`) definitions; Unity-to-engine frame conversion |
| [`humanbot_energy.cpp`](../../../src/logic/agents/humanbot_energy.cpp) | Energy and DeVitaStepStat systems, `applySlope` (tilts the flat ground per episode), their registration |
| [`humanbot_formulas.cpp`](../../../src/logic/agents/humanbot_formulas.cpp) | EnergyFormulas system (eval): Lagrangian, recursive Newton-Euler and drive work with Jolt verification; contact impulse recorder |
| [`ik.cpp`](../../../src/logic/agents/ik.cpp) | FABRIK with pole, chain solve to joint rotations with limits and yielding, Fabrik batch system, RigPoseApply |
| [`ik.h`](../../../src/logic/agents/ik.h) | `IKChain`, `IKTarget`, `IKGoal`, `IKSolve`, `fabrik`, `solveChain`, Fabrik and RigPoseApply systems |
| [`pursuit.cpp`](../../../src/logic/agents/pursuit.cpp) | Pursuit and PursuitObserve systems |
| [`pursuit.h`](../../../src/logic/agents/pursuit.h) | pursuit fixture (docs/action-agents.md): chasers and runners as component agents, no physics |
| [`ragdoll.cpp`](../../../src/logic/agents/ragdoll.cpp) | Jolt bodies and swing-twist motor constraints of a BodyDef, shared by the HumanBot and the animal agents |
| [`ragdoll.h`](../../../src/logic/agents/ragdoll.h) | `RagdollBuild`, `RagdollParts`, `buildRagdollParts`, `destroyRagdollParts`, `ragdollInertia` |
| [`rig_pose.cpp`](../../../src/logic/agents/rig_pose.cpp) | RigModel construction, forward kinematics, rest/spawn poses, limit clamping and enlarging, centre of mass, `ensureRig` |
| [`rig_pose.h`](../../../src/logic/agents/rig_pose.h) | `RigPose`, `Rig`, `RigModel` (kinematic tree, limits, forward kinematics), swing-twist helpers, `ensureRig` |
| [`sphere_roller.cpp`](../../../src/logic/agents/sphere_roller.cpp) | SphereControl, SphereTask, SphereObserve, SphereHeuristic, TrainerActions (writes the world AgentIO's action from the host or a policy) |
| [`sphere_roller.h`](../../../src/logic/agents/sphere_roller.h) | sphere_roll fixture (docs/physical-agents/sphere-roller.md): sphere agent component and systems, `TrainerActions` |
| [`walk_routes.cpp`](../../../src/logic/agents/walk_routes.cpp) | `measureRoute`, `inBand`, `drawDirection`, `drawStart`; GaitRoutes (demonstration episodes of the kinematic walk); WalkRoutes component registration |
| [`walk_routes.h`](../../../src/logic/agents/walk_routes.h) | `WalkRoutes`, `RouteSlope`, `RouteStart`, `GaitRoute`, route drawing functions, GaitRoutes system |

## Systems implemented here

- [AgentFactory](../systems/AgentFactory.md): Creates the world's HumanBot walker (context variable) from the scene's HumanBotSpawn entity: loads the body and params files, builds the Jolt ragdoll, configures the AgentIO, and starts the first episode.
- [BodySync](../systems/BodySync.md): After the physics step: reads every segment's pose and velocities into `HumanBot::state`, finite-differences joint anchor velocities, counts the tick, and moves the drawn shapes.
- [DeVitaStepStat](../systems/DeVitaStepStat.md): DeVita's protocol: per stance of each foot, sagittal positive and negative work of its hip, knee and ankle; counts steps and sums accepted stances for the episode's negative/positive work ratio.
- [Disturbances](../systems/Disturbances.md): Random pushes: with probability `push_chance` per tick, an impulse and an angular impulse on one random segment of the ragdoll.
- [DriveTargets](../systems/DriveTargets.md): Act phase: turns the window's 120 continuous actions into the swing-twist motors' gains, target orientations and target angular velocities.
- [Energy](../systems/Energy.md): After BodySync: the energy books of the physics tick just done (whole-body energy, exact motor work per joint, contact impulses), accumulated over the decision window for the energy reward.
- [EnergyFormulas](../systems/EnergyFormulas.md): Eval only (`view_truncate`): the three energy formulas of a long rollout (Lagrangian, recursive Newton-Euler joint work, drive work) and their verification against what Jolt applied, summed into `HumanBot::formulas.totals`.
- [Episode](../systems/Episode.md): Observe phase: publishes `done` / `truncated` to the host and, at an episode end, schedules the reset and parks the world.
- [Fabrik](../systems/Fabrik.md): Solves every IKChain that has enabled IKTargets in one batch (FABRIK with pole, joint limits, optional yielding) and writes the joint angles into the rig's RigPose.
- [GaitBalance](../systems/GaitBalance.md): Places the pelvis: as high as the legs reach (minus a crouch held through the stride) and where the solved pose's centre of mass sits on its target; leans the trunk for the planted hands; computes the support polygon and capture metrics.
- [GaitBase](../systems/GaitBase.md): The kinematic walk's clock and base animation: follows the GaitCommand at the allowed rates, slows on slopes, advances the stride phase and the reference point, and writes pelvis, trunk, head and arms into the RigPose (legs are left to the IK).
- [GaitChecks](../systems/GaitChecks.md): After BodySync: measures the kinematic bodies against the ground, the footprints, the joint limits and the IK residuals, keeping this tick's values and the worst since `settle` seconds in GaitReport.
- [GaitFootIK](../systems/GaitFootIK.md): Plants the feet on the ground field: footsteps where the balance rule wants them, heel strike / flat / toe-off on prints fixed in the world, swing arcs that clear the ground; owns the legs' IKChain and IKTarget entities.
- [GaitHandIK](../systems/GaitHandIK.md): Scrambling (`GaitParams::scramble`): a hand within reach of the ground takes a hold, palm flat, keeps it while the arm reaches, then moves on; owns the arms' IKChain and IKTarget entities.
- [GaitRoutes](../systems/GaitRoutes.md): The recording episodes of the kinematic walk (GAIL demonstrations): each episode walks a fresh route drawn in the WalkRoutes slope band, unrecorded during a warm-up, then `decisions` decisions are marked recordable and the last one done.
- [GroundPlane](../systems/GroundPlane.md): Makes a tilted plane through the origin the world's ground field (`std::shared_ptr<GroundField>` context variable) in preinit.
- [GroundTerrain](../systems/GroundTerrain.md): Makes the marching cubes terrain the world's ground field: a TerrainField over the world's TerrainGenerator (created with `seed` if missing).
- [Observation](../systems/Observation.md): Observe phase: records the command of the next window (snapshot) and writes the stacked 2 x 138 observation (layout heidelbot_notoes_2) into AgentIO.
- [Pursuit](../systems/Pursuit.md): The pursuit fixture: chasers and runners as points on a square field, agents of two behaviours (`Chaser`, `Runner`) that are AgentIO components, born, caught and replaced.
- [PursuitObserve](../systems/PursuitObserve.md): Observe phase of the pursuit: pays every due dot its reward, decides its end of episode, writes its observation and asks for a decision.
- [Rewards](../systems/Rewards.md): Observe phase: performs a pending or requested episode reset, else computes the window's reward (root speed, life/dying, win/death, energy) and the trainer's stats.
- [RigPoseApply](../systems/RigPoseApply.md): Forward kinematics of every RigPose onto the kinematic HumanBot's Jolt bodies (MoveKinematic, or a teleport the first time).
- [SphereControl](../systems/SphereControl.md): Sphere roller, before PhysicsStep: at the start of a window applies a pending episode reset and turns the agent's action into a world torque; every tick adds that torque to the sphere's Jolt body.
- [SphereHeuristic](../systems/SphereHeuristic.md): Act phase: replaces the sphere roller's action with the proportional controller `sphereHeuristic` on the last observation.
- [SphereObserve](../systems/SphereObserve.md): Sphere roller, Observe phase: the window's mean reward and end of episode, then the 16-float observation in the goal frame of the live target, which becomes the decision target of the next window.
- [SphereTask](../systems/SphereTask.md): Sphere roller, after PhysicsStep: accumulates the per-tick reward against the observed target, drifts the live target toward its goal, and ends the episode off the field or after a fall.
- [Task](../systems/Task.md): Unity's ArcUpdate: every `arc_frames_60hz` (scaled to the world rate) ticks, a new target is placed and (outside continuous speed mode) a new target speed is drawn.
- [Termination](../systems/Termination.md): Decides a fall (kill, which parks the world until the window ends) and the time or route-lost truncation of the episode.
- [TrackActions](../systems/TrackActions.md): Plays a baked pose track (retargeted Unity clip) on the kinematic HumanBot's bodies, one frame per physics tick.
- [TrainerActions](../systems/TrainerActions.md): The Act-phase placeholder of training templates: does nothing, the training host writes `AgentIO::action` itself.

## Components and context types defined here

- [`AgentEnvParams`](../components/AgentEnvParams.md) (context): The resolved environment parameters of a world (name -> float), written by the training host between decision windows.
- [`AgentIO`](../components/AgentIO.md) (context): An agent as the training host sees it: behaviour, observation/action sizes, the action written by the host, and the observation, reward, done flags and stats written by the world.
- [`AgentsReset`](../components/AgentsReset.md) (context): World flag of worlds whose agents are components: the host asks every agent for a fresh start at the next Observe phase.
- [`BalanceState`](../components/BalanceState.md) (component): GaitBalance's results: the solved pose's centre of mass, its velocity and extrapolation, the hips' crouch / lift / offset, the support polygon and capture metrics.
- [`ContactRecorderHandle`](../components/ContactRecorderHandle.md) (context): Owns the Jolt ContactImpulseListener that records the solved contacts of each step for EnergyFormulas.
- [`GaitCommand`](../components/GaitCommand.md) (component): What the kinematic walker is asked to do: speed, heading and starting point.
- [`GaitParams`](../components/GaitParams.md) (component): The kinematic walk's laws and shapes (stride, rockers, swing, pelvis, command following, slopes, balance, scrambling).
- [`GaitReport`](../components/GaitReport.md) (component): GaitChecks' measurements of the kinematic bodies: this tick's values and the worst since `settle` seconds (contact, penetration, slip, sole angle, limits, IK residuals, capture, hands).
- [`GaitRoute`](../components/GaitRoute.md) (component): The route the kinematic walker is recording (GaitRoutes): episode count, the drawn start and direction, and the recording window.
- [`GaitState`](../components/GaitState.md) (component): The kinematic walk's running state: clock, phase, followed speed and heading, reference point, this tick's gait laws, slope, both feet (FootState) and hands (HandState), scrambling.
- [`GroundField`](../components/GroundField.md) (context): The ground as a density function and ray-down queries (`std::shared_ptr<GroundField>` world context variable): what the kinematic walk plants its feet on and what walker heights are measured from, with no collider.
- [`HumanBot`](../components/HumanBot.md) (context): The HumanBot walker of a world: body and params, the Jolt ragdoll, its state, command, episode counters and the energy / DeVita / formula books.
- [`HumanBotSpawn`](../components/HumanBotSpawn.md) (component): The scene entity asking for a HumanBot walker in its world; also the rig entity of the kinematic walk.
- [`IKChain`](../components/IKChain.md) (component): A chain of a rig's joints from root to tip, solved by Fabrik whenever it has enabled IKTargets; also carries the last solve's results.
- [`IKTarget`](../components/IKTarget.md) (component): What a system wants from an IKChain: a tip position, rotation and pole, with weight and priority.
- [`PoseTrackPlayer`](../components/PoseTrackPlayer.md) (component): Plays a baked pose track on the kinematic HumanBot's bodies (rig_anim, the track demo recorder).
- [`PursuitDot`](../components/PursuitDot.md) (component): A chaser or runner of the pursuit fixture, next to its AgentIO component.
- [`PursuitField`](../components/PursuitField.md) (context): World context variable of the pursuit: its parameters and counters.
- [`Rig`](../components/Rig.md) (component): The rig of a world: a shared RigModel (the body file's kinematic tree without Jolt) on the entity with HumanBotSpawn.
- [`RigPose`](../components/RigPose.md) (component): A rig's pose as joint angles: the pelvis segment's world pose and one rotation per joint in its constraint frame (identity at rest).
- [`SphereAgent`](../components/SphereAgent.md) (component): The sphere roller agent next to the sphere's Transform and RigidBody: the task settings (scene JSON) and the episode state.
- [`WalkRoutes`](../components/WalkRoutes.md) (component): Where a walker's episodes go on uneven ground: spawn points and target directions are drawn until the ground along the path stays in a slope band.
- [`WorldShape`](../components/WorldShape.md) (component): One collision shape of a world's ragdoll segment, drawn by WorldView; its Transform and PhysicsPose follow the segment.

