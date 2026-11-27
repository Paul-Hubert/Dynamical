# src/logic/agents

The physical and kinematic agents of the training worlds (docs/physical-agents/, docs/action-agents.md): the HumanBot walker
on a Jolt ragdoll (actions, observations, rewards, episodes, energy books), the kinematic walk (procedural gait, IK,
ground fields, recorded routes), the agent interface the training host talks to (`AgentIO`), and two small fixtures (the
sphere roller and the pursuit of chasers and runners). Every system here is a World system: it runs in a world's fixed
lane, never in the host's frame loop. The animal agents (`src/logic/animals/`) and the sandbox (`src/logic/sandbox/`)
reuse the ragdoll build, `AgentIO`, the ground fields and the IK.

## Files

| File | What it holds |
|---|---|
| `agent_io.h` | `AgentIO` (an agent as the host sees it: world context or component), `AgentSensor` (vector / buffer observations), `AgentStat`, `AgentsReset`, `agentIO()` |
| `agent_env_params.h` | `AgentEnvParams`: the trainer's environment parameters as a world reads them at episode start |
| `humanbot_assets.h`, `humanbot_assets.cpp` | the walker's files: `BodyDef` (segments, shapes, joints, limits, spawn pose; Unity to engine axes), `PoseTrack`, `AgentParams` (params JSON), loaders, `AssetError`, `fileSha256` |
| `ragdoll.h`, `ragdoll.cpp` | `RagdollBuild`, `RagdollParts`, `buildRagdollParts` / `destroyRagdollParts` (one Jolt body per segment, swing-twist constraints with position-and-velocity motors, no self collision), `ragdollInertia`; shared with `AnimalBot` |
| `humanbot.h`, `humanbot.cpp` | the HumanBot walker: `HumanBotSpawn`, `WorldShape`, `HumanBot` and its books, `observeV2`, `resetHumanBot`, `applySlope` declaration, `PoseTrackPlayer`; systems `AgentFactory`, `DriveTargets`, `Disturbances`, `BodySync`, `Task`, `Termination`, `Rewards`, `Observation`, `Episode`, `TrackActions` |
| `humanbot_energy.cpp` | systems `Energy`, `DeVitaStepStat`, `EnergyFormulas` (registration); `applySlope` (tilts the `Ground` boxes) |
| `humanbot_formulas.cpp` | `EnergyFormulasSys::tick`: Lagrangian, recursive Newton-Euler and drive work, verified against Jolt; `ContactRecorderHandle` |
| `rig_pose.h`, `rig_pose.cpp` | `RigPose`, `SegmentPoses`, `JointLimit`, swing-twist decomposition, `RigModel` (forward kinematics without Jolt, joint frames, limits, centre of mass), `Rig`, `ensureRig` |
| `ik.h`, `ik.cpp` | `fabrik()`, `solveChain()`, `IKChain`, `IKTarget`, `IKGoal`, `IKSolve`; systems `Fabrik`, `RigPoseApply` |
| `gait.h`, `gait.cpp` | the procedural walk: `GaitCommand`, `GaitParams`, `Footprint`, `FootGeometry`, `FootState`, `HandGeometry`, `HandState`, `GaitState`, `BalanceState`, `GaitReport`, `footGeometry`, `handGeometry`, `fitFootprint`, `footPose`; systems `GaitBase`, `GaitFootIK`, `GaitHandIK`, `GaitBalance`, `GaitChecks` |
| `ground_field.h`, `ground_field.cpp` | `GroundField` (density, below, top, height, version), `PlaneField`, `TerrainField` (marching cubes blocks, cached), `groundField()`; systems `GroundPlane`, `GroundTerrain` |
| `walk_routes.h`, `walk_routes.cpp` | `WalkRoutes` (slope band), `RouteSlope`, `measureRoute`, `inBand`, `drawDirection`, `drawStart`, `GaitRoute`; system `GaitRoutes` |
| `sphere_roller.h`, `sphere_roller.cpp` | `GoalFrame`, `SphereAgent`, `SphereObs`, `sphereReward`, `steerSphere`, `leanSpeed`, `sphereHeuristic`, `resetSphereEpisode`; systems `SphereControl`, `SphereTask`, `SphereObserve`, `TrainerActions`, `SphereHeuristic` |
| `pursuit.h`, `pursuit.cpp` | `PursuitParams`, `PursuitDot`, `PursuitField`, `PursuitObs`, `pursuitHeuristic`; systems `Pursuit`, `PursuitObserve` |

## Main types and entry points

- **`AgentIO`**: the contract with the training host (`src/train/`). The world agent (HumanBot, sphere) is a context
  variable created in preinit by `agentIO()`; component agents (pursuit, sandbox, animals) are entities with an `AgentIO`,
  plus the `AgentsReset` flag. The host writes `action` / `discrete` / `reset_requested` between windows and reads
  `observation`, `sensors`, `reward`, `done`, `truncated`, `recordable`, `stats` after the Observe phase.
- **`HumanBot`** (world context): the walker. Fixed lane of training (`humanbot_world`):
  `RigidBody`, `AgentFactory`, `TrainerActions@act`, `DriveTargets@act`, `Disturbances`, `PhysicsStep`, `BodySync`, `Energy`,
  `EnergyFormulas`, `Task`, `Termination`, `DeVitaStepStat`, `Rewards@observe`, `Observation@observe`, `Episode@observe`.
  Episodes: `resetHumanBot`; a kill parks the world (`Parked`) until the window ends; `Rewards` resets one window after
  `Episode` reported done. 15 joints, 8 actions each (gains, twist and swing targets, target angular velocity),
  2 x 138 observations.
- **Kinematic walk** (`ik_world`): `GaitBase`, `GaitFootIK`, `GaitHandIK`, `GaitBalance`, `Fabrik`, `RigPoseApply`,
  `PhysicsStep`, `BodySync`, `GaitChecks` on a `HumanBotSpawn` with `motion: kinematic`. All gait components sit on the rig
  entity (the `HumanBotSpawn` one); `ensureRig` adds `Rig` and `RigPose`. IK is component driven: any system posts
  `IKTarget`s for an `IKChain`; `Fabrik` solves them all; `solveChain` is also callable directly.
- **Ground** (`std::shared_ptr<GroundField>` context): `GroundPlane` or `GroundTerrain` in preinit, else a level plane.
- **Fixtures**: `SphereAgent` (one dynamic sphere, `sphere_world`), `PursuitDot` + `AgentIO` components (`pursuit_world`).
- Registration: `registerHumanBot` (with `registerHumanBotEnergy`), `registerIK`, `registerGait`, `registerGroundField`,
  `registerWalkRoutes`, `registerSphereRoller`, `registerPursuit`, called from `registerSimSystems`.

## Systems

- HumanBot walker: [AgentFactory](../systems/AgentFactory.md), [DriveTargets](../systems/DriveTargets.md),
  [Disturbances](../systems/Disturbances.md), [BodySync](../systems/BodySync.md), [Task](../systems/Task.md),
  [Termination](../systems/Termination.md), [Rewards](../systems/Rewards.md), [Observation](../systems/Observation.md),
  [Episode](../systems/Episode.md), [TrackActions](../systems/TrackActions.md)
- Energy: [Energy](../systems/Energy.md), [DeVitaStepStat](../systems/DeVitaStepStat.md),
  [EnergyFormulas](../systems/EnergyFormulas.md)
- IK: [Fabrik](../systems/Fabrik.md), [RigPoseApply](../systems/RigPoseApply.md)
- Gait: [GaitBase](../systems/GaitBase.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md),
  [GaitBalance](../systems/GaitBalance.md), [GaitChecks](../systems/GaitChecks.md), [GaitRoutes](../systems/GaitRoutes.md)
- Ground: [GroundPlane](../systems/GroundPlane.md), [GroundTerrain](../systems/GroundTerrain.md)
- Sphere roller: [SphereControl](../systems/SphereControl.md), [SphereTask](../systems/SphereTask.md),
  [SphereObserve](../systems/SphereObserve.md), [TrainerActions](../systems/TrainerActions.md),
  [SphereHeuristic](../systems/SphereHeuristic.md)
- Pursuit: [Pursuit](../systems/Pursuit.md), [PursuitObserve](../systems/PursuitObserve.md)

## Tests

`tests/unit/humanbot.cpp`, `humanbot_joints.cpp`, `humanbot_rig.cpp`, `ik_gait.cpp` (`IK.*`, `GAIT.*`), `terrain_walker.cpp`
(`TW.*`), `sphere_roller.cpp` (`SR.*`), `pursuit.cpp` (`PURSUIT.*`); `tests/protocol/sphere_env.cpp`, `multi_env.cpp` (`MA.*`);
`tests/onnx/agent_policy.cpp` (`AP.*`), `vr_roller.cpp`.
