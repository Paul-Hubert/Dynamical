---
title: "Engine reference"
kind: index
generated: tools/gen_reference.py
---
# Engine reference

Generated documentation of every system, render pass, component, context variable and source folder of the engine: what each does, and for every system the components and context variables it reads and writes, and its side effects. Each component page lists every system that touches it.

Checked against commit `0cb5356` (2026-12-18).

- Pages: `systems/`, `components/`, `folders/` (Markdown with YAML front matter: MkDocs, Docusaurus, pandoc or a wiki import take them as they are)
- [`index.json`](index.json): all of it as one JSON document; [`access.csv`](access.csv): the read / write table (system, type, access, operations)
- Source of truth: `data/` (format in [SCHEMA.md](SCHEMA.md)). Regenerate with `python3 tools/gen_reference.py`, check coverage with `--check`
- Export: `mkdocs build --strict` (site of all of `docs/` in `build/site`, `mkdocs.yml`; links out of `docs/` go to GitHub), `python3 tools/export_reference_docs.py` (this reference as one document: `build/docs/dynamical-reference.{md,html,docx}`, Pandoc)

**Access**: **R** read, **W** write (creates, assigns, removes, destroys), **RW** both.

## How systems run

A scene (`resources/scenes/<name>.scene.json`) lists the systems by registry name in three lanes: `host.pre` (every frame after `renderer->prepare()`, in order), `host.post` (after them, before `renderer->render()`), and the `fixed` list of each world template, run at the world's fixed rate in its own registry (`Phase`: `Name@act` runs on the first tick of a decision window, `Name@observe` on the last). Scope `Host` systems may only be in the host lanes, `World` ones only in worlds, `Both` anywhere. Every system has `preinit`, `init` (once, in list order), `tick(dt)` and `finish`.

## Systems

| Name | Scope | Reads | Writes | Summary |
|---|---|---|---|---|
| [AgentFactory](systems/AgentFactory.md) | World | 10 | 9 | Creates the world's HumanBot walker (context variable) from the scene's HumanBotSpawn entity: loads the body and params files, builds the Jolt ragdoll, configures the AgentIO, and starts the first episode. |
| [AnimalAgentView](systems/AnimalAgentView.md) | Host | 8 | 9 | Draws the library's skinned mesh over each world's physical animal ragdoll, optionally replaces the walk command draws by scripted orders, lays a chequer on the ground, logs a CSV, follows one animal with the camera and shows an `Animal` panel. |
| [AnimalAnimation](systems/AnimalAnimation.md) | Host | 3 | 3 | Advances the clip of every `Animal` by the frame time and writes its `AnimalPose` (local joints, model-space joint matrices, skinning matrices), in parallel on the taskflow executor. |
| [AnimalBotSteer](systems/AnimalBotSteer.md) | Host | 4 | 5 | Host side of a physical animal: makes one `AnimalBotProxy` entity per world with an `AnimalBot` (Transform + AnimalPose of the ragdoll), and turns the proxy's `AnimalSteer` into the bot's `WalkCommand` within its trained ranges. |
| [AnimalChecks](systems/AnimalChecks.md) | World | 4 | 1 | Measures the quality of a recorded demonstration (joint-limit excess, lowest point, would-be falls, stretch, foot slide, observation jumps, heading flips, speed error, command kinds) into the `AnimalDemoChecks` context variable. |
| [AnimalDrive](systems/AnimalDrive.md) | World | 2 | 1 | Act phase: turns the policy's action (8 values per joint) into the gains, target orientation and target angular velocity of every joint motor of the ragdoll. |
| [AnimalEpisode](systems/AnimalEpisode.md) | World | 1 | 3 | Observe phase: publishes `done` / `truncated` to the trainer, closes the episode record and schedules the reset. |
| [AnimalFactory](systems/AnimalFactory.md) | World | 8 | 9 | Builds the world's physical animal (`AnimalBot` context variable) from the scene's `AnimalSpawn`: loads body, params and ranges, makes the Jolt ragdoll, configures the agent's I/O and starts the first episode. |
| [AnimalGait](systems/AnimalGait.md) | Host | 9 | 5 | The procedural walk: animals with an `AnimalGait` that play a walk, trot or run clip get their pose bent along the curve of their path and their feet planted on the ground by leg IK; it also sets the clip's playback rate so the steps match the speed over the ground. |
| [AnimalGaitPlayer](systems/AnimalGaitPlayer.md) | World | 5 | 4 | Demonstrations: plays the procedural walk (`GaitWalk`) of the animal's clip on its kinematic ragdoll, following a `WalkCommand` drawn by the same process as the physical animal's task, for GAIL recordings. |
| [AnimalLineup](systems/AnimalLineup.md) | Host | 6 | 5 | Lays the animals of the library out in rows on the ground, smallest in front, each cycling through its clips (scene `animals_test`). |
| [AnimalObservation](systems/AnimalObservation.md) | World | 2 | 2 | Observe phase: snapshots the command and order for the next window and writes the stacked observation (previous frame + current frame) and the order sensor. |
| [AnimalRewards](systems/AnimalRewards.md) | World | 6 | 5 | Observe phase: resets the episode when asked, otherwise rates the decision window (progress along the command, with orders the head and mode rewards), writes the reward and the training statistics. |
| [AnimalSoftGround](systems/AnimalSoftGround.md) | World | 2 | 1 | Soft ground: adds a drag force to every segment inside the soft layer over the hard ground, full sideways, a part upwards, none downwards. |
| [AnimalSync](systems/AnimalSync.md) | World | 4 | 3 | After `PhysicsStep`: reads every segment's position, rotation and velocities from Jolt into the `AnimalBot`, computes finite-difference origin velocities, and moves the drawn shape entities. |
| [AnimalTask](systems/AnimalTask.md) | World | 2 | 2 | Advances the walk command (`WalkCommand`: speed, turn, heading drawn from `GaitRanges`) of a dynamic animal each tick, steering toward route headings on terrain and redrawing the order (mode, head offsets) when the animal has orders. |
| [AnimalTermination](systems/AnimalTermination.md) | World | 2 | 2 | Ends the dynamic animal's episode by a fall (trunk too low, or a body other than a foot / lower leg on the ground) or truncates it by time or lost route. |
| [AnimalWalkers](systems/AnimalWalkers.md) | Host | 7 | 6 | Puts a row of library animals on the ground, each walking its own path (circle, figure of eight, weave, straight), to look at the procedural walk; optionally orbits the camera round one. |
| [BodyDrives](systems/BodyDrives.md) | Host | 4 | 3 | Owns one Jolt SixDOFConstraint with force-limited velocity motors per `BodyDrive`, and each physics step sets its target velocities to bring the body to its pose relative to the anchor. |
| [BodySync](systems/BodySync.md) | World | 4 | 3 | After the physics step: reads every segment's pose and velocities into `HumanBot::state`, finite-differences joint anchor velocities, counts the tick, and moves the drawn shapes. |
| [BoxDrop](systems/BoxDrop.md) | World | 1 | 4 | World init system of the test scenes: drops a grid of random boxes (and optionally capsules) above the ground with the world RNG. |
| [BoxRing](systems/BoxRing.md) | Host | 3 | 5 | At init, drops a ring of 12 coloured dynamic boxes on the terrain around the spawn. |
| [BoxThrower](systems/BoxThrower.md) | Host | 3 | 5 | Left click (not over ImGui) throws a 1 m box from the desktop camera at 25 m/s. |
| [CameraWalk](systems/CameraWalk.md) | Host | 19 | 3 | Walks the desktop camera at eye height along a chosen line through forests (and past soil patches and herds), routed around trunks and low branches, once the land, plants, animals and lighting are loaded; publishes progress in `CameraWalk`. |
| [ChunkGenerator](systems/ChunkGenerator.md) | Host | 7 | 6 | Fills new chunks with marching cubes densities from the TerrainGenerator on the taskflow executor, nearest chunks first. |
| [ChunkManager](systems/ChunkManager.md) | Host | 6 | 3 | Streams marching cubes chunk entities in and out around the desktop camera and the VR rig. |
| [ControllersInput](systems/ControllersInput.md) | Host | 3 | 1 | Reads the first SDL gamepad into the `ControllersInput` component of the `DesktopView` player (sticks, triggers, A, X, left shoulder, d-pad edges). |
| [DebugMenu](systems/DebugMenu.md) | Host | 18 | 12 | The `Dynamical` ImGui window: frame time, camera, graphics level, terrain/soil/sky/lighting/physics/grass/vegetation/animal statistics and live settings, VR state. |
| [DesktopRoller](systems/DesktopRoller.md) | Host | 8 | 2 | The desktop player rides a world's trained sphere: WASD relative to the camera steers it, and the desktop camera sits `eye_height` above the sphere's top. |
| [DeVitaStepStat](systems/DeVitaStepStat.md) | World | 1 | 1 | DeVita's protocol: per stance of each foot, sagittal positive and negative work of its hip, knee and ankle; counts steps and sums accepted stances for the episode's negative/positive work ratio. |
| [Disturbances](systems/Disturbances.md) | World | 3 | 2 | Random pushes: with probability `push_chance` per tick, an impulse and an angular impulse on one random segment of the ragdoll. |
| [DriveTargets](systems/DriveTargets.md) | World | 2 | 1 | Act phase: turns the window's 120 continuous actions into the swing-twist motors' gains, target orientations and target angular velocities. |
| [Energy](systems/Energy.md) | World | 2 | 1 | After BodySync: the energy books of the physics tick just done (whole-body energy, exact motor work per joint, contact impulses), accumulated over the decision window for the energy reward. |
| [EnergyFormulas](systems/EnergyFormulas.md) | World | 3 | 3 | Eval only (`view_truncate`): the three energy formulas of a long rollout (Lagrangian, recursive Newton-Euler joint work, drive work) and their verification against what Jolt applied, summed into `HumanBot::formulas.totals`. |
| [Episode](systems/Episode.md) | World | 2 | 3 | Observe phase: publishes `done` / `truncated` to the host and, at an episode end, schedules the reset and parks the world. |
| [Fabrik](systems/Fabrik.md) | World | 6 | 3 | Solves every IKChain that has enabled IKTargets in one batch (FABRIK with pole, joint limits, optional yielding) and writes the joint angles into the rig's RigPose. |
| [FixedCamera](systems/FixedCamera.md) | Host | 0 | 1 | Places the desktop camera once at init at `pos`, looking at `look_at`. |
| [Forest](systems/Forest.md) | Host | 7 | 6 | Plants forests in patches on the gentle land of each generated chunk (Plant entities of the vegetation library), and publishes the ForestField and the species to preload. |
| [GaitBalance](systems/GaitBalance.md) | World | 11 | 5 | Places the pelvis: as high as the legs reach (minus a crouch held through the stride) and where the solved pose's centre of mass sits on its target; leans the trunk for the planted hands; computes the support polygon and capture metrics. |
| [GaitBase](systems/GaitBase.md) | World | 9 | 4 | The kinematic walk's clock and base animation: follows the GaitCommand at the allowed rates, slows on slopes, advances the stride phase and the reference point, and writes pelvis, trunk, head and arms into the RigPose (legs are left to the IK). |
| [GaitChecks](systems/GaitChecks.md) | World | 11 | 3 | After BodySync: measures the kinematic bodies against the ground, the footprints, the joint limits and the IK residuals, keeping this tick's values and the worst since `settle` seconds in GaitReport. |
| [GaitFootIK](systems/GaitFootIK.md) | World | 10 | 5 | Plants the feet on the ground field: footsteps where the balance rule wants them, heel strike / flat / toe-off on prints fixed in the world, swing arcs that clear the ground; owns the legs' IKChain and IKTarget entities. |
| [GaitHandIK](systems/GaitHandIK.md) | World | 10 | 5 | Scrambling (`GaitParams::scramble`): a hand within reach of the ground takes a hold, palm flat, keeps it while the arm reaches, then moves on; owns the arms' IKChain and IKTarget entities. |
| [GaitRoutes](systems/GaitRoutes.md) | World | 11 | 13 | The recording episodes of the kinematic walk (GAIL demonstrations): each episode walks a fresh route drawn in the WalkRoutes slope band, unrecorded during a warm-up, then `decisions` decisions are marked recordable and the last one done. |
| [GaitView](systems/GaitView.md) | Host | 11 | 7 | Viewer and control panel of the kinematic IK walk: a camera that keeps the feet in view, markers (test plane grid, foot and palm prints, IK targets, centre of mass, support outline) as host model entities, and a `Gait` panel that edits the command, the plane tilt and the gait parameters. |
| [Grab](systems/Grab.md) | Host | 11 | 5 | Unity's Grabber and Thrower: while a hand's grip is held, locks it with a Jolt FixedConstraint to what it touches (a body or the world), and on release throws a body with the player's and controller's velocity. |
| [GroundPlane](systems/GroundPlane.md) | World | 0 | 1 | Makes a tilted plane through the origin the world's ground field (`std::shared_ptr<GroundField>` context variable) in preinit. |
| [GroundTerrain](systems/GroundTerrain.md) | World | 1 | 2 | Makes the marching cubes terrain the world's ground field: a TerrainField over the world's TerrainGenerator (created with `seed` if missing). |
| [Herds](systems/Herds.md) | Host | 14 | 7 | World-anchored herds of library animals that spawn around the viewer, graze, travel to new places within range of their home, keep apart and round tree trunks, stand on the ground and lean with it. |
| [HerdWatch](systems/HerdWatch.md) | Host | 8 | 1 | Moves the desktop camera round a herd at standing height, for videos of the herds (`tools/herd_video.py`, scene `forest_herds_watch`). |
| [Hold](systems/Hold.md) | Host | 15 | 6 | The FPS hold: interact picks up the dynamic body looked at (a BodyDrive anchored on the player brings it in front of the eyes), interact again drops it, primary throws it, the control axis changes the distance. |
| [Input](systems/Input.md) | Host | 2 | 1 | Pumps the SDL event queue once a frame into the `Input` context variable (keys as action bits, mouse buttons, motion, wheel, text, window state). |
| [LookTurn](systems/LookTurn.md) | Host | 6 | 1 | Turns the `PlayerView` of players with a `LookTurn` by the view axis of their input (mouse motion, or a stick at a rate). |
| [ModelLineup](systems/ModelLineup.md) | Host | 3 | 5 | At init, lines up every glTF file of `resources/models/` (except `box.gltf`) behind the spawn, scaled to 4 m tall, each with a box collider. |
| [ModelWatcher](systems/ModelWatcher.md) | Host | 4 | 2 | Viewer host system: loads ONNX policies for the worlds (a file, or the newest checkpoint of a training run, watched for new ones) and injects them as each world's `PolicyHandle`. |
| [Mountables](systems/Mountables.md) | Host | 8 | 6 | Gives the animals of the listed species a `Mountable` measured once per species on its skin (saddle, carrying joint, trunk box, speeds), and a kinematic collider body while a rider is around. |
| [Mounting](systems/Mounting.md) | Host | 13 | 6 | On a press of jump, a Rider gets on the free Mountable its body touches (legs limp, AnimalSteer on the animal) or off the one it rides; also gets off when the animal is gone or the seat is lost. |
| [MountSpawn](systems/MountSpawn.md) | Host | 3 | 4 | Places a row of kinematic animals of one species on the ground at the start, to be ridden. |
| [MountSteering](systems/MountSteering.md) | Host | 8 | 1 | For a riding player, turns its walk axis along the view's yaw into the heading and speed of the animal's `AnimalSteer`. |
| [MouseKeyboardInput](systems/MouseKeyboardInput.md) | Host | 2 | 2 | Copies the keyboard and mouse state of `Input` into the `MouseKeyboardInput` component of the `DesktopView` player, and captures the mouse (left Alt toggles). |
| [Observation](systems/Observation.md) | World | 2 | 2 | Observe phase: records the command of the next window (snapshot) and writes the stacked 2 x 138 observation (layout heidelbot_notoes_2) into AgentIO. |
| [Physics](systems/Physics.md) | Host | 7 | 5 | Steps the host's Jolt world at a fixed 60 Hz, runs the FixedSteps hooks around each step, and interpolates the Transforms of dynamic bodies between the last two steps. |
| [PhysicsStep](systems/PhysicsStep.md) | World | 4 | 3 | One fixed tick of a world's Jolt simulation: kinematic bodies follow their Transforms, PhysicsConfig::substeps Jolt updates, then dynamic bodies' poses written back. |
| [PlayerControl](systems/PlayerControl.md) | Host | 4 | 3 | Owns the desktop `Camera` context variable: places it at the spawn and flies it with WASD/Space/Ctrl and right-mouse look; R moves the VR play area under it. |
| [PlayerLegs](systems/PlayerLegs.md) | Host | 12 | 5 | Unity's GenericPlayer legs: at the physics rate, stands the body over the ground with a capped upward force, walks it along the view's yaw and jumps, all as forces on its dynamic body; asks for terrain colliders under the legs. |
| [PlayerModels](systems/PlayerModels.md) | Host | 3 | 2 | Gives a box `ModelRenderable` to every player `Hand` and `Prop` the simulation created without one. |
| [PlayerSpawn](systems/PlayerSpawn.md) | Host | 1 | 19 | Creates one physical player (FPS or VR) on the ground and a few boxes (props) in front of it, optionally a flat ground. |
| [PlayerViewpoint](systems/PlayerViewpoint.md) | Host | 6 | 2 | After Physics, puts the desktop `Camera` at the eyes of the `DesktopView` player (or behind it with `ThirdPerson`) and the `VRRig` so that the tracked head sits on the `VRBody`. |
| [Policies](systems/Policies.md) | World | 1 | 1 | Act phase for worlds whose agents are AgentIO components: every agent that asked for a decision gets its behaviour's ONNX policy's action, as the training host would give it the trainer's. |
| [Policy](systems/Policy.md) | World | 2 | 2 | Act phase: runs the world's `PolicyHandle` on its single `AgentIO` observation to write the window's action. |
| [Pursuit](systems/Pursuit.md) | World | 5 | 5 | The pursuit fixture: chasers and runners as points on a square field, agents of two behaviours (`Chaser`, `Runner`) that are AgentIO components, born, caught and replaced. |
| [PursuitObserve](systems/PursuitObserve.md) | World | 5 | 5 | Observe phase of the pursuit: pays every due dot its reward, decides its end of episode, writes its observation and asks for a decision. |
| [Rewards](systems/Rewards.md) | World | 7 | 5 | Observe phase: performs a pending or requested episode reset, else computes the window's reward (root speed, life/dying, win/death, energy) and the trainer's stats. |
| [RiderSeat](systems/RiderSeat.md) | Host | 7 | 3 | Holds a rider's body over the saddle with a force that cancels gravity and pulls toward the saddle like a critically damped spring, eased in over `settle` and capped at `max_acceleration`. |
| [RigidBody](systems/RigidBody.md) | Both | 6 | 7 | Creates the Jolt bodies of new RigidBody, Ground and HeightField components and removes them when the components or entities go away. |
| [RigPoseApply](systems/RigPoseApply.md) | World | 4 | 2 | Forward kinematics of every RigPose onto the kinematic HumanBot's Jolt bodies (MoveKinematic, or a teleport the first time). |
| [Sandbox](systems/Sandbox.md) | World | 12 | 12 | The sandbox's world-start and window-start rules: loads the species, builds the arena walls, spawns animals (ragdoll + walker agent + mind agent), and each window removes carcasses, stands the fallen up, gives births and immigrants, and turns the minds' decisions into walk commands and the walkers' into joint drives. |
| [SandboxHeuristic](systems/SandboxHeuristic.md) | World | 4 | 1 | Act phase: the scripted mind `sandboxHeuristic` answers every mind agent that asked for a decision. |
| [SandboxLife](systems/SandboxLife.md) | World | 8 | 5 | The sandbox's rules of life, every tick after PhysicsStep: reads the ragdolls, detects falls, spends and gains energy, feeds, wounds from the recorded contacts, mates, kills, and regrows the grass. |
| [SandboxObserve](systems/SandboxObserve.md) | World | 12 | 12 | Observe phase of the sandbox: the minds that are due (or whose animal died) get their reward from the objective and the reward file's terms, their end and observation; every walker gets its reward, end and stacked observation. |
| [SandboxWatch](systems/SandboxWatch.md) | Host | 4 | 1 | Orbits the desktop camera round a living animal of the sandbox in world 0 (until it dies), or tours from animal to animal of alternating species. |
| [Sky](systems/Sky.md) | Host | 2 | 1 | Sets the scene's Sky context variable (time of day, day length, latitude, season) and advances the time of day. |
| [SphereControl](systems/SphereControl.md) | World | 9 | 8 | Sphere roller, before PhysicsStep: at the start of a window applies a pending episode reset and turns the agent's action into a world torque; every tick adds that torque to the sphere's Jolt body. |
| [SphereHeuristic](systems/SphereHeuristic.md) | World | 1 | 1 | Act phase: replaces the sphere roller's action with the proportional controller `sphereHeuristic` on the last observation. |
| [SphereObserve](systems/SphereObserve.md) | World | 9 | 8 | Sphere roller, Observe phase: the window's mean reward and end of episode, then the 16-float observation in the goal frame of the live target, which becomes the decision target of the next window. |
| [SphereTask](systems/SphereTask.md) | World | 5 | 3 | Sphere roller, after PhysicsStep: accumulates the per-tick reward against the observed target, drifts the live target toward its goal, and ends the episode off the field or after a fall. |
| [SphereView](systems/SphereView.md) | Host | 12 | 4 | Follows one world's rolling sphere agent with the desktop camera, draws target/velocity bars and rotation dots as host model entities, and shows a `Sphere roller` panel. |
| [SteeredWalk](systems/SteeredWalk.md) | Host | 10 | 4 | Walks kinematic animals that carry an `AnimalSteer` (a rider's heading and speed) over the ground, easing speed and turn, and plays their idle / walk / run clip. |
| [Task](systems/Task.md) | World | 3 | 2 | Unity's ArcUpdate: every `arc_frames_60hz` (scaled to the world rate) ticks, a new target is placed and (outside continuous speed mode) a new target speed is drawn. |
| [Termination](systems/Termination.md) | World | 2 | 2 | Decides a fall (kill, which parks the world until the window ends) and the time or route-lost truncation of the episode. |
| [Terrain](systems/Terrain.md) | Host | 10 | 12 | Meshes chunk densities on the GPU with the marching cubes compute shader, owns the per-chunk vertex buffers and indirect draws, and destroys unloaded chunk entities. |
| [TerrainColliders](systems/TerrainColliders.md) | Host | 10 | 4 | Builds static Jolt mesh colliders of the marching cubes terrain, on the CPU, only in the cells the host's moving bodies will reach this frame, and prefetches those on their path. |
| [Time](systems/Time.md) | Host | 2 | 2 | Keeps an in-game calendar clock (`Time` context variable) advanced by a speed factor, with a pause key and a speed panel, and shows the frame time window. |
| [Torch](systems/Torch.md) | Host | 2 | 2 | A point light of the scene: one Transform + PointLight entity, optionally carried in front of the desktop camera. |
| [TrackActions](systems/TrackActions.md) | World | 4 | 2 | Plays a baked pose track (retargeted Unity clip) on the kinematic HumanBot's bodies, one frame per physics tick. |
| [TrainerActions](systems/TrainerActions.md) | World | 0 | 0 | The Act-phase placeholder of training templates: does nothing, the training host writes `AgentIO::action` itself. |
| [UI](systems/UI.md) | Host | 2 | 1 | Starts the ImGui frame from `Input` (mouse, text, Backspace/Tab, display size, delta time) and hides clicks that ImGui wants from the game. |
| [VegetationLineup](systems/VegetationLineup.md) | Host | 2 | 3 | Places one plant of each selected species in a row on the terrain at init, to compare species (and their levels of detail) side by side. |
| [VegetationScatter](systems/VegetationScatter.md) | Host | 5 | 4 | Test scattering: a few random plants of selected vegetation-library species on every chunk crossing the surface, deterministic per seed and chunk. |
| [VRBody](systems/VRBody.md) | Host | 10 | 6 | Unity's VRPlayer: moves the player's body with the head's motion in the room, turns the play area with the view axis, sets the legs' height from the head and the view from the head's gaze, and holds poses while the session is not focused. |
| [VRControl](systems/VRControl.md) | Host | 6 | 7 | VR locomotion of the play area (left stick move, right stick turn), right-trigger box throwing, and kinematic box hands that follow the controllers. |
| [VRHands](systems/VRHands.md) | Host | 9 | 6 | At the physics rate, turns each VR hand's last trusted controller state into its `BodyDrive` target, teleports a hand too far from its target, and passes the legs' forces on to the hands. |
| [VRPlayerInput](systems/VRPlayerInput.md) | Host | 2 | 2 | Copies the headset state of the `VRInput` context variable into the `VRTracking` and `VRPlayerInput` components of every VR player. |
| [VRRoller](systems/VRRoller.md) | Host | 8 | 2 | The VR player rides a world's trained sphere: left stick or head lean (after pressing A) steers it, and the VR play area is placed on the sphere's top. |
| [WalkerView](systems/WalkerView.md) | Host | 4 | 1 | Follows a world's physical human walker (`HumanBot`) with the desktop camera (terrain-aware on a ground field) and shows a `Walker` panel. |
| [WorldStepper](systems/WorldStepper.md) | Host | 3 | 2 | Steps the scene's simulation worlds (`Worlds`) in real time from the frame clock, at most 8 fixed ticks a frame, with pause and single-step from a `Worlds` panel; publishes the interpolation factor in `WorldStepperState`. |
| [WorldTerrain](systems/WorldTerrain.md) | World | 6 | 3 | Marching cubes ground of a world: TerrainColliders on the world's PhysicsWorld, built synchronously each tick around every dynamic body and ragdoll. |
| [WorldView](systems/WorldView.md) | Host | 9 | 4 | Mirrors the bodies and shapes of the scene's worlds into host entities (`Transform` + `ModelRenderable` + `WorldViewLink`) laid out on a grid, interpolated between ticks, so the renderer only reads the host registry. |

## Render passes

| Name | Scope | Reads | Writes | Summary |
|---|---|---|---|---|
| [pass:animals](systems/pass_animals.md) |  | 9 | 3 | Draws every Transform + Animal + AnimalPose entity as a skinned mesh of the animal library (joint matrices in one storage buffer a frame), and with ray tracing skins the nearest animals for the shadow rays (RayAnimals). |
| [pass:grass](systems/pass_grass.md) |  | 7 | 1 | Grass without blade geometry: redraws every chunk mesh as a shell at the top of the plants and looks each view ray up in rays baked against tiles of ten plant kinds (grass.frag.glsl). |
| [pass:model](systems/pass_model.md) |  | 5 | 2 | Draws every Transform + ModelRenderable entity with the glTF mesh (ModelC) of the entity it points to; gives each new model its material sets and, with ray tracing, a RayMesh. |
| [pass:sky](systems/pass_sky.md) |  | 0 | 0 | Draws the sky (sky colour, sun and moon discs, stars) behind everything as one full-screen triangle; created by every renderer, scenes do not list it. |
| [pass:terrain](systems/pass_terrain.md) |  | 8 | 0 | Draws every meshed marching-cubes chunk with its indirect draw: earth, soil patches (mud, stones, sand) with their relief, rock on steep faces (terrain.frag.glsl). |
| [pass:ui](systems/pass_ui.md) |  | 0 | 0 | Renders the Dear ImGui draw data on the desktop window, as an overlay after the scene (and after the sun composite with ray tracing). |
| [pass:vegetation](systems/pass_vegetation.md) |  | 12 | 4 | Draws every Transform + Plant entity with the SpeedTree geometry of its species (loaded on first use on taskflow), one level of detail per plant and target, and with ray tracing far plants from their baked volume. |

## Renderer code reading the registry

| Name | Scope | Reads | Writes | Summary |
|---|---|---|---|---|
| [renderer:ClassicRender](systems/renderer_ClassicRender.md) |  | 4 | 0 | The desktop window render target: swapchain render pass, per-frame command buffer, view set and ViewUBO from the Camera, optional SunVisibility, GPU pass timings and frame capture. |
| [renderer:Lights](systems/renderer_Lights.md) |  | 7 | 1 | Fills the LightsUBO of the frame (set 0 binding 3): the sun or moon, sky colours, ambient light, the open-sky probe light and the 8 point lights nearest to a viewer. |
| [renderer:ModelManager](systems/renderer_ModelManager.md) |  | 1 | 1 | Context variable that loads glTF files (or code-built meshes) once and hands out the entity holding their ModelC. |
| [renderer:PlantVolumes](systems/renderer_PlantVolumes.md) |  | 6 | 5 | With ray tracing only: bakes, a few slices a frame, three 3D textures (density, colour, normal + sky) per plant species against its own acceleration structure; far plants are then boxes in the rays and drawn from the volume. |
| [renderer:ProbeVolume](systems/renderer_ProbeVolume.md) |  | 12 | 1 | With ray tracing only: a brick of 65³ irradiance probes per lit chunk (pages of 8 bricks, 8 pages), traced in the compute commands within a ray budget a frame; the ambient light of every scene shader. |
| [renderer:RayScene](systems/renderer_RayScene.md) |  | 22 | 6 | With ray tracing only: builds the bottom-level acceleration structures (chunks, pass meshes, animals, the unit box of far plants) and every frame the top-level structure and geometry table the shaders trace. |
| [renderer:Renderer](systems/renderer_Renderer.md) |  | 6 | 4 | Owns the Vulkan context, both render targets, the lighting helpers and the scene passes; prepare() waits and acquires, render() updates every helper and pass on the main thread, submits transfer -> compute -> graphics and records both targets in parallel. |
| [renderer:SoilMaps](systems/renderer_SoilMaps.md) |  | 6 | 1 | Bakes the soil map (mud, stones, sand, grass height next to patches) of each meshed chunk into a layer of a 2D array image (set 0 binding 2) and publishes the chunk->layer table as the SoilLayers context variable. |
| [renderer:SunVisibility](systems/renderer_SunVisibility.md) |  | 0 | 0 | With ray tracing, one per target: the images the scene passes draw in (colour, sun, depth), the per-pixel sun rays filtered over time, and the composite into the image the target shows. Does not touch the registry. |
| [renderer:TreeShade](systems/renderer_TreeShade.md) |  | 5 | 0 | Splats the crown shadows of every Plant taller than 1.5 m as two soft discs on a 2048 m wrapping map seen from above (set 0 binding 1), following Plant signals and the sun direction. |
| [renderer:VRActions](systems/renderer_VRActions.md) |  | 1 | 1 | OpenXR action set for the controllers (pose, trigger, grip, thumbstick, primary button, stick click) and the head; writes them each frame into the VRInput context variable in stage space. |
| [renderer:VRRender](systems/renderer_VRRender.md) |  | 3 | 2 | The headset render target: OpenXR session events and frame loop, one view set and ViewUBO per eye placed by the VRRig, records the passes for both eyes, owns VRActions. |

## Components

| Type | Touched by (R / W / RW) | Summary |
|---|---|---|
| [`Animal`](components/Animal.md) | 2 / 2 / 6 | An animal of the library, next to a `Transform`: which species, which clip it plays and where in it, with a cross fade from the previous clip. |
| [`AnimalBotProxy`](components/AnimalBotProxy.md) | 2 / 1 / 0 | Host-side stand-in for the physical animal of a world: its Transform is the animal's model space at the trunk, with an AnimalPose of its joints. |
| [`AnimalGait`](components/AnimalGait.md) | 1 / 2 / 2 | On an animal that walks procedurally whenever it plays a walk, trot or run clip: the style of its walk and the state of its feet. |
| [`AnimalPose`](components/AnimalPose.md) | 7 / 2 / 2 | The pose of an animal this frame: its joints relative to their parents, in model space, and the skinning matrices. |
| [`AnimalShow`](components/AnimalShow.md) | 0 / 0 / 1 | On an animal of the lineup (scene `animals_test`): the clips it plays one after the other. |
| [`AnimalSpawn`](components/AnimalSpawn.md) | 1 / 0 / 0 | Scene entity asking the world for its physical animal: which body, params and ranges, and how it moves. |
| [`AnimalSteer`](components/AnimalSteer.md) | 3 / 2 / 0 | What someone (a rider) asks of an animal: a heading, a speed and whether to run. |
| [`AnimalWalker`](components/AnimalWalker.md) | 0 / 0 / 1 | An animal that walks a path of its own (straight, circle, figure of eight, weave, or free), moved over the ground by `stepWalker`. |
| [`BalanceState`](components/BalanceState.md) | 5 / 1 / 1 | GaitBalance's results: the solved pose's centre of mass, its velocity and extrapolation, the hips' crouch / lift / offset, the support polygon and capture metrics. |
| [`BodyDrive`](components/BodyDrive.md) | 0 / 2 / 2 | Drives a dynamic body to a pose relative to an anchor body with force-limited velocity motors (Unity's ConfigurableJoint drive as the hand uses it). |
| [`ChunkC`](components/ChunkC.md) | 10 / 0 / 2 | A marching cubes chunk: its integer chunk coordinates. |
| [`ChunkEmpty`](components/ChunkEmpty.md) | 1 / 2 / 0 | Every sample of the chunk is on the same side of the surface: nothing to mesh. |
| [`ChunkForest`](components/ChunkForest.md) | 1 / 1 / 1 | On a chunk: the plants Forest put on it; they are destroyed with the chunk. |
| [`ChunkGPU`](components/ChunkGPU.md) | 4 / 0 / 1 | GPU mesh slot of a chunk (vertex buffer + indirect draw command in TerrainBuffers). |
| [`ChunkPlants`](components/ChunkPlants.md) | 0 / 1 / 1 | On a chunk: the plants VegetationScatter scattered on it; destroyed with the chunk. |
| [`ChunkTriangles`](components/ChunkTriangles.md) | 1 / 1 / 0 | Triangle count of the chunk's mesh, read back from the GPU a few frames later (ray tracing only). |
| [`ChunkVolume`](components/ChunkVolume.md) | 5 / 1 / 1 | Density samples of a chunk that crosses the surface. |
| [`ControllersInput`](components/ControllersInput.md) | 6 / 1 / 1 | Unity's MultiControllerInput: a gamepad's sticks, triggers and buttons; a GenericPlayerInput. |
| [`GaitCommand`](components/GaitCommand.md) | 5 / 0 / 2 | What the kinematic walker is asked to do: speed, heading and starting point. |
| [`GaitParams`](components/GaitParams.md) | 5 / 0 / 1 | The kinematic walk's laws and shapes (stride, rockers, swing, pelvis, command following, slopes, balance, scrambling). |
| [`GaitReport`](components/GaitReport.md) | 1 / 0 / 2 | GaitChecks' measurements of the kinematic bodies: this tick's values and the worst since `settle` seconds (contact, penetration, slip, sole angle, limits, IK residuals, capture, hands). |
| [`GaitRoute`](components/GaitRoute.md) | 0 / 0 / 1 | The route the kinematic walker is recording (GaitRoutes): episode count, the drawn start and direction, and the recording window. |
| [`GaitState`](components/GaitState.md) | 2 / 0 / 5 | The kinematic walk's running state: clock, phase, followed speed and heading, reference point, this tick's gait laws, slope, both feet (FootState) and hands (HandState), scrambling. |
| [`Grabbed`](components/Grabbed.md) | 1 / 0 / 1 | On a dynamic body held by one or two VR hands: which hands. |
| [`Grabber`](components/Grabber.md) | 0 / 1 / 1 | Unity's Grabber and Thrower on a hand: locks onto what it touches while the grip is held, throws on release. |
| [`Ground`](components/Ground.md) | 3 / 1 / 1 | A flat static ground: a Jolt box whose top face is at top_y, on the STATIC layer. |
| [`Hand`](components/Hand.md) | 2 / 1 / 1 | Unity's Hand: a rigid body following a controller through a BodyDrive anchored on its player; teleported when more than `failsafe` away. |
| [`HeightField`](components/HeightField.md) | 0 / 0 / 1 | Rolling hills: a static Jolt height field centred on the origin, sampled from a sum of plane waves. |
| [`Held`](components/Held.md) | 1 / 0 / 1 | On the body a Holder holds: by whom. |
| [`HerdAnimal`](components/HerdAnimal.md) | 1 / 0 / 1 | On each animal of a herd: which herd kind and cell it belongs to, whether it is walking and how fast. |
| [`Holder`](components/Holder.md) | 0 / 1 / 1 | The FPS hold: picks up the dynamic body looked at and holds it in front of the eyes through a BodyDrive. |
| [`HumanBotSpawn`](components/HumanBotSpawn.md) | 8 / 0 / 0 | The scene entity asking for a HumanBot walker in its world; also the rig entity of the kinematic walk. |
| [`IKChain`](components/IKChain.md) | 2 / 1 / 3 | A chain of a rig's joints from root to tip, solved by Fabrik whenever it has enabled IKTargets; also carries the last solve's results. |
| [`IKTarget`](components/IKTarget.md) | 3 / 3 / 0 | What a system wants from an IKChain: a tip position, rotation and pole, with weight and priority. |
| [`LookTurn`](components/LookTurn.md) | 1 / 1 / 0 | Marks a player whose view axis turns its PlayerView (Unity's LookTurn). |
| [`ModelC`](components/ModelC.md) | 1 / 6 / 2 | GPU mesh of a loaded glTF file (or code mesh), on its own entity; instances point at that entity with ModelRenderable. |
| [`ModelRef`](components/ModelRef.md) | 1 / 5 / 0 | A glTF model (path under resources/) and colour to draw at the entity's Transform, in a form headless code can carry. |
| [`ModelRenderable`](components/ModelRenderable.md) | 2 / 8 / 2 | Draws the glTF model held by another entity (a `ModelManager` model entity with `ModelC`) at this entity's `Transform`, with a tint. |
| [`Mountable`](components/Mountable.md) | 2 / 0 / 2 | On an animal that can be ridden: its saddle, the joint carrying it, its trunk box, the speeds a rider asks, its rider and collider. |
| [`MountCollider`](components/MountCollider.md) | 1 / 1 / 0 | On the entity holding the kinematic box body of a Mountable. |
| [`MouseKeyboardInput`](components/MouseKeyboardInput.md) | 6 / 2 / 0 | Unity's KeyboardPlayerInput: state of W, A, S, D, space, left shift, E (physical keys), the mouse motion, buttons and wheel; a GenericPlayerInput. |
| [`PhysicsPose`](components/PhysicsPose.md) | 4 / 4 / 6 | Last two simulated poses of a dynamic body. |
| [`Plant`](components/Plant.md) | 7 / 3 / 0 | A plant of the vegetation library next to a Transform (uniform scale); drawn by VegetationPass. |
| [`PlantRayTransforms`](components/PlantRayTransforms.md) | 0 / 0 / 1 | Cached top-level instance transforms of a plant (its mesh, and its species box over its bounds); plants do not move. |
| [`PlayerLegs`](components/PlayerLegs.md) | 3 / 2 / 2 | Unity's GenericPlayer legs: the body floats at `height` over the ground, walks and jumps by forces of the form gain x speed error x mass / 10. |
| [`PlayerView`](components/PlayerView.md) | 4 / 2 / 1 | Where a player looks, world space; the walk follows its yaw. |
| [`PointLight`](components/PointLight.md) | 2 / 1 / 1 | A torch or a fire next to a Transform; the few nearest to the viewers light the scene. |
| [`PoseTrackPlayer`](components/PoseTrackPlayer.md) | 0 / 0 / 1 | Plays a baked pose track on the kinematic HumanBot's bodies (rig_anim, the track demo recorder). |
| [`Prop`](components/Prop.md) | 1 / 1 / 0 | A box to grab made by PlayerSpawn; the viewer gives it a box model of this colour. |
| [`PursuitDot`](components/PursuitDot.md) | 0 / 0 / 2 | A chaser or runner of the pursuit fixture, next to its AgentIO component. |
| [`Rider`](components/Rider.md) | 2 / 1 / 2 | On a player that can ride: gets on the animal it touches with a jump, steers it, is carried over its saddle. |
| [`Rig`](components/Rig.md) | 1 / 1 / 6 | The rig of a world: a shared RigModel (the body file's kinematic tree without Jolt) on the entity with HumanBotSpawn. |
| [`RigidBody`](components/RigidBody.md) | 20 / 8 / 1 | A Jolt body for the entity: shape, motion type and material; the Jolt body id once created. |
| [`RigPose`](components/RigPose.md) | 3 / 1 / 4 | A rig's pose as joint angles: the pelvis segment's world pose and one rotation per joint in its constraint frame (identity at rest). |
| [`SandboxAnimal`](components/SandboxAnimal.md) | 2 / 0 / 3 | An animal of the sandbox, on the entity of its AnimalBot (ragdoll) and, while it lives, its walker's AgentIO. |
| [`SandboxMind`](components/SandboxMind.md) | 1 / 0 / 2 | On the entity of an animal's mind (action agent), next to its AgentIO. |
| [`SandboxShape`](components/SandboxShape.md) | 1 / 0 / 2 | On the entity of a drawn body of a sandbox animal (draw mode), next to its Transform, WorldShape and ModelRef. |
| [`ScriptedInput`](components/ScriptedInput.md) | 6 / 0 / 0 | Plain input values written by a test or a script; a player with one listens to nothing else. |
| [`SphereAgent`](components/SphereAgent.md) | 1 / 0 / 5 | The sphere roller agent next to the sphere's Transform and RigidBody: the task settings (scene JSON) and the episode state. |
| [`SteeredWalk`](components/SteeredWalk.md) | 1 / 0 / 1 | The walk over the ground of a steered kinematic animal. |
| [`ThirdPerson`](components/ThirdPerson.md) | 1 / 1 / 0 | Puts the desktop camera behind and above a DesktopView player's eyes. |
| [`Transform`](components/Transform.md) | 20 / 18 / 16 | Position, rotation and scale of an entity in the world. |
| [`VRBody`](components/VRBody.md) | 4 / 1 / 1 | Unity's VRPlayer: the body under the head, the play-area yaw, and the pose-hold state. |
| [`VRPlayerInput`](components/VRPlayerInput.md) | 6 / 2 / 0 | Unity's VRPlayerInput: the headset controllers' sticks, buttons and triggers; a GenericPlayerInput. |
| [`VRTracking`](components/VRTracking.md) | 3 / 2 / 0 | Head and hands of a headset in stage space, for one VR player. |
| [`WalkRoutes`](components/WalkRoutes.md) | 3 / 0 / 0 | Where a walker's episodes go on uneven ground: spawn points and target directions are drawn until the ground along the path stays in a slope band. |
| [`WorldShape`](components/WorldShape.md) | 4 / 4 / 0 | One collision shape of a world's ragdoll segment, drawn by WorldView; its Transform and PhysicsPose follow the segment. |
| [`WorldViewLink`](components/WorldViewLink.md) | 0 / 1 / 0 | On a host entity drawn by WorldView: which world and which entity of that world it mirrors. |

## Tags

| Type | Touched by (R / W / RW) | Summary |
|---|---|---|
| [`AnimalSkin`](components/AnimalSkin.md) | 1 / 1 / 0 | Marks an `Animal` that is only the skin drawn over a world's ragdoll, not an animal to meet. |
| [`ChunkDestroying`](components/ChunkDestroying.md) | 6 / 1 / 1 | The chunk is out of view distance; destroyed once the GPU and the workers are done with it. |
| [`ChunkGenerated`](components/ChunkGenerated.md) | 2 / 1 / 1 | Generation is done: the chunk holds a ChunkVolume or a ChunkEmpty. |
| [`ChunkGenerating`](components/ChunkGenerating.md) | 1 / 0 / 1 | The chunk's densities are being computed on a worker thread. |
| [`ChunkLit`](components/ChunkLit.md) | 1 / 0 / 1 | Tag (ray tracing): the chunk's acceleration structure is in the scene the rays see, or the chunk has no triangle. |
| [`ChunkMeshPending`](components/ChunkMeshPending.md) | 1 / 1 / 1 | The chunk waits for a marching cubes dispatch. |
| [`ChunkReady`](components/ChunkReady.md) | 5 / 1 / 0 | The chunk's mesh was computed in a submitted compute batch: drawable. |
| [`DesktopView`](components/DesktopView.md) | 4 / 1 / 0 | The desktop camera sits at this player's eyes. |
| [`PlantInRays`](components/PlantInRays.md) | 0 / 0 / 1 | Tag (ray tracing): the plant is its leaves in the rays (within the tier's plant geometry range of a viewer, left at 1.15x). |
| [`Ungrabbable`](components/Ungrabbable.md) | 2 / 1 / 0 | Nothing grabs or picks up this entity. |

## Context variables (`reg.ctx()`)

| Type | Touched by (R / W / RW) | Summary |
|---|---|---|
| [`AgentEnvParams`](components/AgentEnvParams.md) | 6 / 0 / 0 | The resolved environment parameters of a world (name -> float), written by the training host between decision windows. |
| [`AgentIO`](components/AgentIO.md) | 6 / 1 / 18 | An agent as the training host sees it: behaviour, observation/action sizes, the action written by the host, and the observation, reward, done flags and stats written by the world. |
| [`AgentsReset`](components/AgentsReset.md) | 0 / 2 / 2 | World flag of worlds whose agents are components: the host asks every agent for a fresh start at the next Observe phase. |
| [`AnimalBot`](components/AnimalBot.md) | 3 / 1 / 13 | The physical animal of a world: its body, params, ranges, ragdoll parts, per-segment state, command, order, episode bookkeeping and recording state. |
| [`AnimalDemoChecks`](components/AnimalDemoChecks.md) | 0 / 0 / 1 | Quality measures of a recorded demonstration, accumulated by `AnimalChecks`. |
| [`AnimalLibrary`](components/AnimalLibrary.md) | 0 / 0 / 11 | Context variable: the index of the generated animal library (`resources/animals/library.json`) and a cache of the species loaded from it. |
| [`AnimalStats`](components/AnimalStats.md) | 2 / 1 / 0 | Context variable written by `AnimalPass` each frame: how many animals there are, drawn, their triangles and joints, species loaded and loading. |
| [`AnimalWalkState`](components/AnimalWalkState.md) | 1 / 0 / 1 | The procedural walk (and run) played on a kinematic animal for the demonstrations. |
| [`Camera`](components/Camera.md) | 13 / 8 / 5 | The free flying camera of the desktop window. |
| [`CameraWalk`](components/CameraWalk.md) | 0 / 0 / 1 | Where the CameraWalk system's walk is: its line, progress and whether it has started or finished. |
| [`ChunkMap`](components/ChunkMap.md) | 2 / 0 / 1 | Chunk coordinates to chunk entity, for the chunks currently loaded. |
| [`ContactRecorderHandle`](components/ContactRecorderHandle.md) | 0 / 0 / 1 | Owns the Jolt ContactImpulseListener that records the solved contacts of each step for EnergyFormulas. |
| [`Context`](components/Context.md) | 3 / 1 / 0 | The renderer's Vulkan/OpenXR/SDL context, stored in the registry context as a raw pointer `Context*`. |
| [`Executor`](components/Executor.md) | 8 / 0 / 0 | The Taskflow `tf::Executor` of the host registry: the worker pool for chunk generation, collider meshing, asset loading and parallel command recording. |
| [`FixedStepClock`](components/FixedStepClock.md) | 0 / 0 / 2 | The host's fixed 60 Hz step accumulator, shared by TerrainColliders (look-ahead) and Physics (steps). |
| [`FixedSteps`](components/FixedSteps.md) | 1 / 0 / 6 | Hooks the host's systems run at the physics rate, before and after each Jolt step of Physics. |
| [`ForestField`](components/ForestField.md) | 2 / 1 / 0 | Where the forests are: cover 0..1 and kind of forest (stand) over the world, from patch noise and the land's slope. |
| [`FrameClock`](components/FrameClock.md) | 2 / 0 / 0 | Frame time of the main loop, written before the systems tick. |
| [`GaitModels`](components/GaitModels.md) | 0 / 0 / 1 | Context variable: the gait models (`GaitModel`: legs, stance phases, speed, anchors) of the species' gait clips, analysed by `analyseGait` on first use. |
| [`GaitStyleOverride`](components/GaitStyleOverride.md) | 1 / 0 / 1 | Context variable: when `on`, every animal with an `AnimalGait` walks with this style (the debug menu's "One walk for all"). |
| [`Graphics`](components/Graphics.md) | 1 / 0 / 1 | The levels of resources/graphics.json and the one applied. |
| [`GroundField`](components/GroundField.md) | 10 / 2 / 7 | The ground as a density function and ray-down queries (`std::shared_ptr<GroundField>` world context variable): what the kinematic walk plants its feet on and what walker heights are measured from, with no collider. |
| [`HerdStats`](components/HerdStats.md) | 3 / 1 / 0 | Context variable written by `Herds` every tick: counts of herds and animals and a `HerdInfo` per herd. |
| [`HerdSys`](components/HerdSys.md) | 2 / 1 / 0 | Context variable `HerdSys*`: the scene's `Herds` system itself, so others can ask what herd a cell has without spawning it. |
| [`HumanBot`](components/HumanBot.md) | 10 / 1 / 11 | The HumanBot walker of a world: body and params, the Jolt ragdoll, its state, command, episode counters and the energy / DeVita / formula books. |
| [`Input`](components/Input.md) | 3 / 2 / 5 | The desktop window's keyboard, mouse and window state for the frame, written by the `Input` system from SDL events. |
| [`LightingStats`](components/LightingStats.md) | 2 / 2 / 1 | What the ray traced lighting is doing, for the debug menu and for captures, which wait for settled(). |
| [`ModelManager`](components/ModelManager.md) | 0 / 1 / 10 | Context variable caching loaded glTF files (and code meshes) by path/key, mapping each to the entity that holds its ModelC. |
| [`Parked`](components/Parked.md) | 0 / 11 / 0 | World flag: a killed agent waits for the end of its decision window; only Observe systems run. |
| [`PhysicsStats`](components/PhysicsStats.md) | 1 / 3 / 0 | Counters and timings of the host physics for the debug menu. |
| [`PhysicsWorld`](components/PhysicsWorld.md) | 6 / 0 / 27 | A Jolt physics system with its job system and temporary allocator. |
| [`PlantVolumeSet`](components/PlantVolumeSet.md) | 1 / 1 / 0 | Context variable (ray tracing): the baked volume of each vegetation species, for the pass that draws far plants from it. |
| [`PlayerCollision`](components/PlayerCollision.md) | 0 / 0 / 5 | Context variable: the Jolt group filter shared by every player's bodies and the next free group id. |
| [`PolicyHandle`](components/PolicyHandle.md) | 0 / 1 / 1 | World context variable: the policy the world's Policy system runs on its AgentIO. |
| [`PolicySources`](components/PolicySources.md) | 1 / 0 / 1 | Host context variable: what policy each world runs, written by ModelWatcher. |
| [`PursuitField`](components/PursuitField.md) | 0 / 0 / 2 | World context variable of the pursuit: its parameters and counters. |
| [`RayAnimals`](components/RayAnimals.md) | 1 / 1 / 0 | Context variable (ray tracing): the animals casting shadows this frame, their skinned positions in a GPU buffer. |
| [`RayBake`](components/RayBake.md) | 0 / 0 / 2 | Context variable (ray tracing): a mesh to put alone in this frame's top level, seen only by bake rays (PlantVolumes asks, RayScene answers). |
| [`RayMeshes`](components/RayMeshes.md) | 0 / 0 / 4 | Context variable (ray tracing): the meshes, plant volume boxes and alpha textures the passes give to the rays; ids are stable, nothing is removed. |
| [`RayPlantMeshes`](components/RayPlantMeshes.md) | 1 / 0 / 2 | Context variable (ray tracing): per vegetation species, its ray mesh, its volume box and its bounds. |
| [`RenderSettings`](components/RenderSettings.md) | 14 / 0 / 3 | Runtime toggles and quality values of the scene passes, edited from the debug menu and set from the graphics level. |
| [`RunArgs`](components/RunArgs.md) | 10 / 0 / 0 | Process arguments (scene, mode, capture, probe...) parsed from key=value pairs. |
| [`Sandbox`](components/Sandbox.md) | 2 / 0 / 3 | World context variable of the sandbox: rules of life, species, grass, the group map and world counters. |
| [`Settings`](components/Settings.md) | 4 / 0 / 1 | dynamical's settings, saved to ./config.7.json (Cereal JSON) and overridable with key=value arguments. |
| [`Sky`](components/Sky.md) | 1 / 0 / 3 | The time of day and the place on Earth; the sun, the moon and the sky light follow from it. |
| [`SoilLayers`](components/SoilLayers.md) | 2 / 0 / 1 | Where the passes find the soil map of a chunk (layer of a 2D array image) while they record. |
| [`TerrainBuffers`](components/TerrainBuffers.md) | 4 / 0 / 1 | GPU buffers of the chunk meshes, read by the terrain and grass passes. |
| [`TerrainColliders`](components/TerrainColliders.md) | 3 / 1 / 2 | Static Jolt mesh colliders of the marching cubes terrain, built on the CPU in 64 m cells where bodies are or are heading. |
| [`TerrainGenerator`](components/TerrainGenerator.md) | 16 / 2 / 1 | Density function of the marching cubes world: a FastNoise2 heightfield plus 3D noise for overhangs. |
| [`TerrainNeeds`](components/TerrainNeeds.md) | 0 / 0 / 2 | Boxes of the world that need terrain colliders this frame without a dynamic RigidBody in them. |
| [`TerrainUsers`](components/TerrainUsers.md) | 1 / 2 / 0 | Jolt bodies that are not RigidBody components (a ragdoll's segments) but need the terrain under them; read by WorldTerrain. |
| [`Time`](components/Time.md) | 0 / 0 / 1 | In-game calendar clock (integer seconds) advanced by the Time system with a speed factor. |
| [`VegetationLibrary`](components/VegetationLibrary.md) | 6 / 0 / 4 | Index of resources/vegetation (80 SpeedTree species): ids, names, categories, sizes, levels of detail. |
| [`VegetationPreload`](components/VegetationPreload.md) | 1 / 1 / 0 | Species the vegetation pass loads before any plant uses them. |
| [`VegetationStats`](components/VegetationStats.md) | 2 / 1 / 0 | Counters of VegetationPass for the debug menu and captures. |
| [`VRHands`](components/VRHands.md) | 0 / 0 / 1 | File-local (anonymous namespace) context variable of VRControl: the two hand entities that follow the controllers. |
| [`VRInput`](components/VRInput.md) | 10 / 0 / 2 | Headset and controller state written by the VR renderer after xrWaitFrame, in stage space. |
| [`VRRig`](components/VRRig.md) | 7 / 2 / 3 | Where the VR play area (OpenXR stage space) sits in the world. |
| [`WorldClock`](components/WorldClock.md) | 18 / 0 / 0 | A world's fixed tick and decision window. |
| [`WorldInfo`](components/WorldInfo.md) | 4 / 0 / 0 | Index, seed and template name of a world. |
| [`WorldRng`](components/WorldRng.md) | 0 / 0 / 18 | The world's random stream (mt19937_64 seeded worldSeed(base, index)) with its own portable distributions. |
| [`Worlds`](components/Worlds.md) | 10 / 0 / 1 | The worlds of a scene in dynamical (host context variable), stepped by WorldStepper and drawn by WorldView. |
| [`WorldStepperState`](components/WorldStepperState.md) | 4 / 0 / 1 | Where the drawn worlds are between their last two ticks (`alpha`), and the state of the Worlds panel (pause, single step, tick count). |

## Folders

| Folder | Summary |
|---|---|
| [`src/`](folders/src.md) | Root of the engine's sources: the two executables' entry points and the subsystem folders (logic, physics, scene, renderer, view, train, mlagents, onnx, util). |
| [`src/logic/`](folders/src__logic.md) | The simulation's ECS layer: plain-data components, the System base class and SystemSet, and the systems of every feature (terrain, sky, vegetation, grass, lighting data, agents, animals, players, sandbox, settings). |
| [`src/logic/agents/`](folders/src__logic__agents.md) | The physical agents of the training worlds: the HumanBot walker on Jolt (ragdoll, act / observe systems, rewards, energy books), the kinematic walk that records its demonstrations (procedural gait + FABRIK inverse kinematics on a ground field), walk routes on the marching cubes terrain, the shared agent interface with the training host (AgentIO), the ragdoll builder shared with the animals, and two small fixtures (sphere_roll, pursuit). Every system here is World scope: it runs in a world registry's fixed lane. |
| [`src/logic/animals/`](folders/src__logic__animals.md) | The animals of the Tautavel library in the engine, in two families. **Kinematic animals** (host registry): an `Animal` plays baked clips (`AnimalAnimation`), a procedural walk bends and plants them (`AnimalGait`), and scene systems place and move them (`Herds`, `HerdWatch`, `AnimalLineup`, `AnimalWalkers`, plus `SteeredWalk` for ridden animals); `AnimalPass` draws them. **Physical animals** (world registries, for training): any animal whose walk clip `analyseGait` can read gets a generated ragdoll body (`animal_body`), an RL agent `AnimalBot` with its systems (`animal_agent`), a walk command process shared with its demonstrations (`gait_walk`, `gait_dataset`), and a host proxy that riders can steer (`steer`). |
| [`src/logic/components/`](folders/src__logic__components.md) | Plain-data components and context variable types shared across the engine: transforms, rigid bodies and grounds, the desktop camera, VR state, render settings, frame clock, point lights, model references, lighting statistics. |
| [`src/logic/grass/`](folders/src__logic__grass.md) | The CPU side of the grass (in dynamical_sim, no registry access): plant tile models of ten kinds, the ray baker and its file format, the CPU mirror of the shader lookup, texture packing (BC1/BC4), the meadow height noise and the species choice and top-of-plants field. |
| [`src/logic/lighting/`](folders/src__logic__lighting.md) | The CPU part of the irradiance probes, without GPU or registry: probe constants, classification of a chunk's probes, the L1 probe light, Fibonacci directions and the brick atlas allocator. |
| [`src/logic/player/`](folders/src__logic__player.md) | The physical players ported from Unity Dynamical (GenericPlayer, FPSPlayer, VRPlayer, Hand, Grabber, Thrower, GenericPlayerInput) and riding: a player is an entity with a dynamic capsule RigidBody at its eyes whose abilities are components, each with one host system; systems only meet through components. Simulation library code, no window or headset dependency (the device systems for keyboard, mouse and gamepad live in src/view/player_input.*). |
| [`src/logic/sandbox/`](folders/src__logic__sandbox.md) | The sandbox of action agents (docs/action-agents.md): deer, wolves (and hunters) living in one physics world, each animal a ragdoll with a walker agent and a mind agent, under rules of life (energy, health, grass, carcasses, mating, birth, growth, old age) with rewards written as expressions in per-species files. |
| [`src/logic/settings/`](folders/src__logic__settings.md) | dynamical's persistent Settings (config.7.json, key=value overrides) and the graphics levels of resources/graphics.json. |
| [`src/logic/sky/`](folders/src__logic__sky.md) | Time of day and the light of the sky: the Sky context variable, the Sky and Torch systems, and the sun/moon/sky-light model mirrored by the shaders. |
| [`src/logic/systems/`](folders/src__logic__systems.md) | The System base class and SystemSet scheduler, plus the chunk streaming/generation systems and the BoxDrop world init system. |
| [`src/logic/terrain/`](folders/src__logic__terrain.md) | The marching cubes world on the CPU side: chunk layout and lifecycle tags, the TerrainGenerator density function, CPU marching cubes (colliders, tests), ground curvature, soil patches and ground relief baking. |
| [`src/logic/vegetation/`](folders/src__logic__vegetation.md) | The SpeedTree vegetation library and the systems that put plants in the world: forests from a world-anchored field (Forest), test scattering (VegetationScatter) and a side-by-side lineup (VegetationLineup). |
| [`src/mlagents/`](folders/src__mlagents.md) | The engine side of the ML-Agents protocol 1.5.0 (docs/physical-agents/mlagents-bridge.md): a gRPC client of the trainer's `UnityToExternalProto.Exchange` service and the side-channel codecs. Built as `dynamical_mlagents` with the vendored protos compiled by protoc / grpc_cpp_plugin. |
| [`src/mlagents/proto/`](folders/src__mlagents__proto.md) | Root of the vendored ML-Agents protobuf definitions, used as protoc's import directory (`IMPORT_DIRS`) so generated headers are included as `mlagents_envs/communicator_objects/*.pb.h`. |
| [`src/mlagents/proto/mlagents_envs/`](folders/src__mlagents__proto__mlagents_envs.md) | Package folder of the vendored protos, mirroring `mlagents_envs` of the Python trainer so the import paths match. |
| [`src/mlagents/proto/mlagents_envs/communicator_objects/`](folders/src__mlagents__proto__mlagents_envs__communicator_objects.md) | The ML-Agents communicator protobuf definitions (package `communicator_objects`), vendored unchanged; compiled to C++ messages and a gRPC stub for `UnityToExternalProto`. |
| [`src/onnx/`](folders/src__onnx.md) | ONNX Runtime inference of the policies the ML-Agents trainer exports (docs/physical-agents/inference-and-replay.md), and the systems that answer agents with them outside training: `Policy` (one agent per world), `Policies` (component agents by behaviour) and the viewer's `ModelWatcher` (hot-loads checkpoints). Built as the `dynamical_onnx` library (defines `DYNAMICAL_ONNX`) when ONNX Runtime is available. |
| [`src/physics/`](folders/src__physics.md) | Jolt Physics integration: the process-wide runtime, the per-registry PhysicsWorld, the RigidBody / TerrainColliders / Physics / PhysicsStep / WorldTerrain systems, marching cubes terrain colliders and height fields. |
| [`src/renderer/`](folders/src__renderer.md) | The Vulkan renderer: `Renderer` owns the context, two render targets (desktop window, OpenXR headset) recorded in parallel every frame, the lighting helpers and the scene passes. It reads the registry (components and context variables) on the main thread and only through const access while recording. |
| [`src/renderer/classic_render/`](folders/src__renderer__classic_render.md) | The desktop render target: swapchain render pass and framebuffers, per-frame command buffer and view set, Camera-driven ViewUBO, optional SunVisibility, GPU pass timings and captures. |
| [`src/renderer/context/`](folders/src__renderer__context.md) | The GPU and windowing context: OpenXR first (it chooses extensions and GPU), SDL window, Vulkan instance and device (+ VMA, ray query support), transfer and compute queues, swapchain, GPU profiler; gathered in `Context`, published as the `Context*` context variable. |
| [`src/renderer/lighting/`](folders/src__renderer__lighting.md) | The lighting on the GPU: the per-frame lights UBO, and with ray tracing the ray scene (acceleration structures), the irradiance probes, the baked plant volumes and the per-pixel sun visibility. |
| [`src/renderer/model/`](folders/src__renderer__model.md) | glTF models: loading through tinygltf into one GPU vertex/index buffer per file (ModelC on its own entity) and the ModelManager cache context variable. |
| [`src/renderer/passes/`](folders/src__renderer__passes.md) | The ScenePass implementations listed in a scene's `renderer.passes` (terrain, grass, vegetation, animals, model, ui) plus the sky pass every renderer draws first. |
| [`src/renderer/shaders/`](folders/src__renderer__shaders.md) | GLSL sources of every pipeline, compiled to SPIR-V by CMake with glslangValidator --target-env vulkan1.1 into resources/shaders/<name>.spv. Scene fragment shaders are compiled twice (plain and `.rt.spv` with -DRAY_TRACING); `*.rt.*.glsl` exist only with ray tracing. |
| [`src/renderer/shaders/include/`](folders/src__renderer__shaders__include.md) | GLSL headers shared by the scene and lighting shaders; never compiled on their own. |
| [`src/renderer/terrain/`](folders/src__renderer__terrain.md) | Terrain on the GPU: the `Terrain` system (TerrainSys) that turns chunk densities into meshes with the marching cubes compute shader and manages mesh slots, the soil maps of the chunks, and the chunk->layer tables shared with the grass height maps. |
| [`src/renderer/util/`](folders/src__renderer__util.md) | Vulkan/OpenXR helpers with no registry access: graphics pipeline creation, shader loading, texture decoding and upload, VMA buffer/image RAII wrappers, error checks. |
| [`src/renderer/vr_render/`](folders/src__renderer__vr_render.md) | The OpenXR headset render target and its controller input: session events, frame loop, per-eye views placed by VRRig, VRActions writing VRInput. |
| [`src/scene/`](folders/src__scene.md) | Scenes as data: the JSON scene loader, the system and component registries, worlds (independent registries with their own physics, clock and RNG), the headless scenario runner, run arguments and the behaviour probe. |
| [`src/train/`](folders/src__train.md) | The headless training host `dynamical_train` (output name `TrainingEnv`, `src/train_main.cpp`): connects to the ML-Agents trainer over gRPC, steps the scene's worlds as fast as the CPU allows, and exchanges observations, rewards and actions; also the bench, null, record-demo, eval and signals modes. |
| [`src/util/`](folders/src__util.md) | Small shared utilities: logging, profiling macros (Tracy), resource paths, primitive meshes, noise, a quad tree, EnTT helpers and ThreadSafe. |
| [`src/view/`](folders/src__view.md) | The `dynamical` executable's view layer: `Game` (window, renderer, scene, main loop, worlds, captures), the registration of the viewer-only systems and the `ModelRenderable` scene component, and the host systems that need a window or renderer: cameras that follow agents (SphereView, WalkerView, GaitView, AnimalAgentView, SandboxWatch, CameraWalk, FixedCamera), the world stepper and drawer (WorldStepper, WorldView), the sphere-riding players (VRRoller, DesktopRoller) and the device side of the physical players (MouseKeyboardInput, ControllersInput, PlayerModels). |
| [`src/view/components/`](folders/src__view__components.md) | Plain data types of the viewer: the `Input` and `Time` context variables and the `ModelRenderable` component. |
| [`src/view/systems/`](folders/src__view__systems.md) | The original desktop systems of `dynamical`: input and ImGui, the in-game clock, the free-fly camera, VR locomotion, the debug menu and the base demo scene's systems. |

