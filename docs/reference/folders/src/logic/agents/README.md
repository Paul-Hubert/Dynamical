# src/logic/agents

The physical agents of the engine and what they stand on (docs/physical-agents/README.md). This folder holds:
- the HumanBot walker, a Jolt ragdoll of 16 segments driven by 15 motorised joints, trained with ML-Agents (one agent per world), and the energy books measured on it;
- the kinematic walk that records demonstrations for it (procedural gait, FABRIK inverse kinematics, ground fields, routes on the terrain);
- the shared ragdoll build used by the animals;
- the `AgentIO` interface between a world and the training host;
- two small training fixtures: the sphere roller and pursuit.

Every system here is World scope. They run in a world's fixed lane, at the physics rate (60 Hz) or, marked `@act` / `@observe`, on the first / last tick of each decision window (`Phase` in [src/logic/systems/system.h](../../../../../../src/logic/systems/system.h); docs/physical-agents/simulation.md).

## Files

| File | Content |
|---|---|
| [agent_io.h](../../../../../../src/logic/agents/agent_io.h) | `AgentIO` (an agent as the host sees it: the world's context variable or a component), `AgentSensor`, `AgentStat`, `AgentsReset`, `agentIO(reg)` |
| [agent_env_params.h](../../../../../../src/logic/agents/agent_env_params.h) | `AgentEnvParams`: the trainer's environment parameters, read at each episode start |
| [humanbot.h](../../../../../../src/logic/agents/humanbot.h) | the walker: `HumanBotSpawn`, `HumanBot` and its books, `WorldShape`, `PoseTrackPlayer`, `observeV2`, `resetHumanBot`, `applySlope`, the walker's systems |
| [humanbot.cpp](../../../../../../src/logic/agents/humanbot.cpp) | ragdoll build and reset, env params, target and speed draws; `AgentFactory`, `DriveTargets`, `Disturbances`, `BodySync`, `Task`, `Termination`, `Rewards`, `Observation`, `Episode`, `TrackActions`; component registration |
| [humanbot_energy.cpp](../../../../../../src/logic/agents/humanbot_energy.cpp) | `Energy`, `DeVitaStepStat`, `applySlope` |
| [humanbot_formulas.cpp](../../../../../../src/logic/agents/humanbot_formulas.cpp) | `EnergyFormulas` (eval: Lagrangian, Newton-Euler, drive work), `ContactRecorderHandle` |
| [humanbot_assets.h](../../../../../../src/logic/agents/humanbot_assets.h), [.cpp](../../../../../../src/logic/agents/humanbot_assets.cpp) | the files exported from Unity, converted to the engine frame: `BodyDef` (segments, shapes, joints), `PoseTrack`, `AgentParams`; `loadBody`, `loadTrack`, `loadParams`, `fileSha256`; `AssetError` |
| [ragdoll.h](../../../../../../src/logic/agents/ragdoll.h), [.cpp](../../../../../../src/logic/agents/ragdoll.cpp) | `RagdollBuild`, `RagdollParts`, `buildRagdollParts` (one body per segment, one swing-twist constraint with motors per joint, no self collision), `destroyRagdollParts`, `ragdollInertia`; shared by HumanBot and AnimalBot |
| [walk_routes.h](../../../../../../src/logic/agents/walk_routes.h), [.cpp](../../../../../../src/logic/agents/walk_routes.cpp) | routes on uneven ground: `WalkRoutes` (slope band), `measureRoute`, `inBand`, `drawDirection`, `drawStart`; `GaitRoute` and the `GaitRoutes` system |
| [pursuit.h](../../../../../../src/logic/agents/pursuit.h), [.cpp](../../../../../../src/logic/agents/pursuit.cpp) | the pursuit fixture: `PursuitParams`, `PursuitDot`, `PursuitField`, `pursuitHeuristic`; `Pursuit`, `PursuitObserve` |
| [sphere_roller.h](../../../../../../src/logic/agents/sphere_roller.h), [.cpp](../../../../../../src/logic/agents/sphere_roller.cpp) | the sphere roller: `SphereAgent`, `GoalFrame`, `sphereReward`, `steerSphere`, `leanSpeed`, `sphereHeuristic`, `resetSphereEpisode`; `SphereControl`, `SphereTask`, `SphereObserve`, `TrainerActions`, `SphereHeuristic` |
| [gait.h](../../../../../../src/logic/agents/gait.h), [.cpp](../../../../../../src/logic/agents/gait.cpp) | the kinematic walk: a procedural gait on any ground, legs by inverse kinematics (`GaitCommand`, `GaitParams`, `GaitState`, `BalanceState`, `GaitReport`, foot and hand geometry) |
| [ik.h](../../../../../../src/logic/agents/ik.h), [.cpp](../../../../../../src/logic/agents/ik.cpp) | inverse kinematics: systems post `IKTarget`s for an `IKChain`, `Fabrik` solves them all in one batch into the rig's `RigPose` |
| [ground_field.h](../../../../../../src/logic/agents/ground_field.h), [.cpp](../../../../../../src/logic/agents/ground_field.cpp) | `GroundField` (what feet are planted on: `PlaneField`, `TerrainField` from the marching cubes densities), `groundField(reg)` |
| [rig_pose.h](../../../../../../src/logic/agents/rig_pose.h), [.cpp](../../../../../../src/logic/agents/rig_pose.cpp) | `RigPose` (a rig's pose as joint angles), `RigModel` (forward kinematics, limits, centre of mass), `Rig`, `ensureRig` |

## Systems

HumanBot walker, in the order of the `humanbot_world` template:

| System | Phase | What it does |
|---|---|---|
| [AgentFactory](../../../../systems/AgentFactory.md) | init | builds the walker from `HumanBotSpawn`, configures `AgentIO`, first episode |
| [DriveTargets](../../../../systems/DriveTargets.md) | act | actions to joint motor gains and targets |
| [Disturbances](../../../../systems/Disturbances.md) | every tick | random pushes |
| [BodySync](../../../../systems/BodySync.md) | every tick | Jolt state back into `HumanBot`, drawn shapes |
| [Energy](../../../../systems/Energy.md) | every tick | joint work and contact impulses of the step |
| [EnergyFormulas](../../../../systems/EnergyFormulas.md) | every tick | eval: the three energy formulas |
| [Task](../../../../systems/Task.md) | every tick | target placed again every arc |
| [Termination](../../../../systems/Termination.md) | every tick | kill and truncation, parking |
| [DeVitaStepStat](../../../../systems/DeVitaStepStat.md) | every tick | stance work of the legs |
| [Rewards](../../../../systems/Rewards.md) | observe | reset, or the window's reward and stats |
| [Observation](../../../../systems/Observation.md) | observe | snapshot and stacked observation |
| [Episode](../../../../systems/Episode.md) | observe | done / truncated, parking |
| [TrackActions](../../../../systems/TrackActions.md) | every tick | plays a pose track on the kinematic rig |

Kinematic walk (another area's pages; order of the `ik_world` template):

| System | What it does |
|---|---|
| [GaitRoutes](../../../../systems/GaitRoutes.md) | recording episodes on fresh routes in the slope band (`ik_demo_world`) |
| [GroundPlane](../../../../systems/GroundPlane.md) | a tilted plane as the world's ground field |
| [GroundTerrain](../../../../systems/GroundTerrain.md) | the marching cubes terrain as the world's ground field |
| [GaitBase](../../../../systems/GaitBase.md) | the gait's clock and base animation: pelvis, trunk, head, arms |
| [GaitFootIK](../../../../systems/GaitFootIK.md) | plants the feet, posts the legs' IK targets |
| [GaitHandIK](../../../../systems/GaitHandIK.md) | scrambling: palms on the ground |
| [GaitBalance](../../../../systems/GaitBalance.md) | places the pelvis over the centre of mass target |
| [Fabrik](../../../../systems/Fabrik.md) | solves every IK chain in one batch into `RigPose` |
| [RigPoseApply](../../../../systems/RigPoseApply.md) | moves the kinematic bodies to the `RigPose` |
| [GaitChecks](../../../../systems/GaitChecks.md) | measures the bodies against the ground, prints and limits |

Fixtures:

| System | Phase | What it does |
|---|---|---|
| [TrainerActions](../../../../systems/TrainerActions.md) | act | empty action slot of every training template |
| [SphereControl](../../../../systems/SphereControl.md) | every tick | sphere agent setup, reset, torque |
| [SphereTask](../../../../systems/SphereTask.md) | every tick | tick reward, target drift, bounds |
| [SphereObserve](../../../../systems/SphereObserve.md) | observe | window reward, end, observation |
| [SphereHeuristic](../../../../systems/SphereHeuristic.md) | act | proportional controller in place of a policy |
| [Pursuit](../../../../systems/Pursuit.md) | every tick | chasers and runners: births, actions, motion, catches |
| [PursuitObserve](../../../../systems/PursuitObserve.md) | observe | RESET, rewards, ends, observations |

## Components and context variables

Defined in this area: [HumanBotSpawn](../../../../components/HumanBotSpawn.md), [HumanBot](../../../../components/HumanBot.md), [WorldShape](../../../../components/WorldShape.md), [PoseTrackPlayer](../../../../components/PoseTrackPlayer.md), [AgentIO](../../../../components/AgentIO.md), [AgentsReset](../../../../components/AgentsReset.md), [AgentEnvParams](../../../../components/AgentEnvParams.md), [WalkRoutes](../../../../components/WalkRoutes.md), [GaitRoute](../../../../components/GaitRoute.md), [SphereAgent](../../../../components/SphereAgent.md), [PursuitDot](../../../../components/PursuitDot.md), [PursuitField](../../../../components/PursuitField.md), [ContactRecorderHandle](../../../../components/ContactRecorderHandle.md).

Kinematic walk (the other writer of this folder): [GaitCommand](../../../../components/GaitCommand.md), [GaitParams](../../../../components/GaitParams.md), [GaitState](../../../../components/GaitState.md), [BalanceState](../../../../components/BalanceState.md), [GaitReport](../../../../components/GaitReport.md), [IKChain](../../../../components/IKChain.md), [IKTarget](../../../../components/IKTarget.md), [RigPose](../../../../components/RigPose.md), [Rig](../../../../components/Rig.md), [GroundField](../../../../components/GroundField.md).

Scenes declare `HumanBotSpawn`, `PoseTrackPlayer`, `WalkRoutes`, `SphereAgent`, `GaitCommand` and `GaitParams`. The HumanBotSpawn entity is also the rig entity of the kinematic walk.

## How it fits

- **Physics** ([src/physics](../../../../../../src/physics)): the ragdoll lives in the world's `PhysicsWorld`; `PhysicsStep` steps it between the drive and the read-back. On the marching cubes terrain, `WorldTerrain` builds colliders around the segments listed in `TerrainUsers`; `Parked` (in [src/logic/systems](../../../../../../src/logic/systems)) stops the fixed lane of a killed agent until the window ends.
- **Training host** ([src/train](../../../../../../src/train)): `train_host.cpp` and `worlds_env.cpp` read and write `AgentIO`, `AgentsReset` and `AgentEnvParams`, and read `HumanBot`'s books for eval summaries. **Inference** ([src/onnx](../../../../../../src/onnx)): `Policy` / `Policies` replace `TrainerActions@act`.
- **Viewers** ([src/view](../../../../../../src/view)): `WorldView` draws `WorldShape`s; `WalkerView`, `SphereView`, the rollers read the walker and the sphere.
- **Animals** ([src/logic/animals](../../../../../../src/logic/animals)): `AnimalBot` uses `buildRagdollParts`, `AgentIO`, `WalkRoutes` and the same phases; the sandbox ([src/logic/sandbox](../../../../../../src/logic/sandbox)) uses `AgentIO` components and `AgentsReset` as pursuit does.
- **Terrain** ([src/logic/terrain](../../../../../../src/logic/terrain)): `TerrainField` samples the generator's densities and meshes them like the colliders.

Scene templates: `resources/scenes/common/humanbot_world.json`, `humanbot_terrain_world.json`, `rig_world.json`, `ik_world.json`, `ik_demo_world.json`, `sphere_world.json`, `sphere_world_hills.json`, `pursuit_world.json`.

## Design docs

- [docs/physical-agents/README.md](../../../../../physical-agents/README.md), [agent-runtime.md](../../../../../physical-agents/agent-runtime.md), [physics.md](../../../../../physical-agents/physics.md), [assets.md](../../../../../physical-agents/assets.md), [simulation.md](../../../../../physical-agents/simulation.md), [energy-formulas.md](../../../../../physical-agents/energy-formulas.md), [rig-animation.md](../../../../../physical-agents/rig-animation.md), [ik-gait.md](../../../../../physical-agents/ik-gait.md), [sphere-roller.md](../../../../../physical-agents/sphere-roller.md), [mlagents-bridge.md](../../../../../physical-agents/mlagents-bridge.md)
- [docs/physical-agents/reports/terrain-walker.md](../../../../../physical-agents/reports/terrain-walker.md)
- [docs/action-agents.md](../../../../../action-agents.md) (several agents in a world, pursuit)
