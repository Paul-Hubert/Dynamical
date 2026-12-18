---
title: "Transform"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/transform.h:11"
registered_as: "Transform"
---
# Transform

Position, rotation and scale of an entity in the world.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/transform.h:11`](../../../src/logic/components/transform.h#L11) |
| Scene name | `Transform` |

## Description

World space, Y up, -Z forward, metres. `matrix()` = translate * rotate * scale. For physics bodies the Transform is the body's pose (dynamic bodies: written by `Physics` (interpolated) or `PhysicsStep`; kinematic bodies: read by them as the target). A zero `scale.x` hides a kinematic body and keeps `Physics` from moving it. Scene JSON: `{ "position": [x,y,z], "rotation": [x,y,z,w], "scale": [x,y,z] }` (unknown keys rejected).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `position` | `glm::vec3` | (0, 0, 0) | world position, metres |
| `rotation` | `glm::quat` | identity | orientation; JSON order [x, y, z, w] |
| `scale` | `glm::vec3` | (1, 1, 1) | per-axis scale; plants use a uniform scale; 0 hides |

## Lifecycle

Created by scene entities, prefabs and many systems (BoxDrop, Torch, Forest, VegetationScatter, players, agents...). Removed with its entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalGait](../systems/AnimalGait.md), [CameraWalk](../systems/CameraWalk.md), [DesktopRoller](../systems/DesktopRoller.md), [HerdWatch](../systems/HerdWatch.md), [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [PlayerViewpoint](../systems/PlayerViewpoint.md), [RiderSeat](../systems/RiderSeat.md), [RigidBody](../systems/RigidBody.md), [SphereTask](../systems/SphereTask.md), [VRHands](../systems/VRHands.md), [VRRoller](../systems/VRRoller.md), [pass:animals](../systems/pass_animals.md), [pass:model](../systems/pass_model.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:Lights](../systems/renderer_Lights.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:TreeShade](../systems/renderer_TreeShade.md) |
| **W** write | [AgentFactory](../systems/AgentFactory.md), [AnimalBotSteer](../systems/AnimalBotSteer.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalSync](../systems/AnimalSync.md), [BodySync](../systems/BodySync.md), [BoxDrop](../systems/BoxDrop.md), [BoxThrower](../systems/BoxThrower.md), [DebugMenu](../systems/DebugMenu.md), [Forest](../systems/Forest.md), [ModelLineup](../systems/ModelLineup.md), [MountSpawn](../systems/MountSpawn.md), [PlayerSpawn](../systems/PlayerSpawn.md), [Sandbox](../systems/Sandbox.md), [SandboxLife](../systems/SandboxLife.md), [SandboxObserve](../systems/SandboxObserve.md), [VegetationLineup](../systems/VegetationLineup.md), [VegetationScatter](../systems/VegetationScatter.md) |
| **RW** readwrite | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalWalkers](../systems/AnimalWalkers.md), [BoxRing](../systems/BoxRing.md), [GaitView](../systems/GaitView.md), [Herds](../systems/Herds.md), [Mountables](../systems/Mountables.md), [Physics](../systems/Physics.md), [PhysicsStep](../systems/PhysicsStep.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [SphereView](../systems/SphereView.md), [SteeredWalk](../systems/SteeredWalk.md), [Torch](../systems/Torch.md), [VRBody](../systems/VRBody.md), [VRControl](../systems/VRControl.md), [WorldView](../systems/WorldView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | create_entity, emplace | on the WorldShape entities when `draw` |
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **RW** | emplace, get, create_entity | Host: skin entities and chequer tiles created and placed every frame. |
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **W** | emplace, get, destroy_entity | the animal's model space |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | create_entity, emplace | only with `draw`: one entity per collision shape |
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **R** | view | position, rotation (heading, speed and turn measured from its change) and `scale.y` (animal size) |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **W** | create_entity, emplace | position on the ground and yaw at init |
| [AnimalSync](../systems/AnimalSync.md) | system | World | **W** | view | with `draw`: the shape's world pose |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **RW** | create_entity, emplace, view, get | emplaced at init; position and rotation written each tick, rotation read on the first step, `scale.y` read; read for the followed walker |
| [BodySync](../systems/BodySync.md) | system | World | **W** | view | world pose of the drawn shape |
| [BoxDrop](../systems/BoxDrop.md) | system | World | **W** | create_entity, emplace | drop position and random orientation |
| [BoxRing](../systems/BoxRing.md) | system | Host | **RW** | emplace, get | Created by `spawnBox`, rotation then set. |
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **W** | emplace | Through `spawnBox`. |
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Plants' positions, rotations (yaw) and scales for routing. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **W** | emplace | Position of a new torch; boxes from `spawnBox`. |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | view, get | World: sphere position. |
| [Forest](../systems/Forest.md) | system | Host | **W** | create_entity, emplace, destroy_entity | plant position, yaw and scale; plants of a destroyed chunk are destroyed |
| [GaitView](../systems/GaitView.md) | system | Host | **RW** | emplace, get, create_entity, destroy_entity | Host marker entities. |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | view | positions and scale of plants |
| [Herds](../systems/Herds.md) | system | Host | **RW** | create_entity, emplace, get, view, destroy_entity | emplaced at spawn; written each tick for free members, read for steered ones; read with `Plant` for trunks |
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **W** | emplace | Position and scale of each lined-up model. |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **W** | create_entity, emplace | on the ground |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | scale.y of the animal |
| [Mountables](../systems/Mountables.md) | system | Host | **RW** | view, get, create_entity, emplace, destroy_entity | animal and rider transforms read; collider transforms emplaced and written every frame; collider entities destroyed when no rider is near |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | view, try_get, get, all_of | player's eyes; animal's rotation (heading) and saddle |
| [Physics](../systems/Physics.md) | system | Host | **RW** | view, destroy_entity | read for kinematic bodies (`position`, `rotation`, `scale.x`); written (interpolated) for entities with a `PhysicsPose`; entities whose interpolated position is below -1000 m are destroyed with every component they hold |
| [PhysicsStep](../systems/PhysicsStep.md) | system | World | **RW** | view | read for kinematic bodies; written for dynamic bodies with a `PhysicsPose` |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | view | eyes position for the TerrainNeeds box |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | create_entity, emplace | player at the eyes, hands, props |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | view | eyes |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **R** | all_of, get | saddleOf |
| [RigidBody](../systems/RigidBody.md) | system | Both | **R** | view | initial position and rotation of a new body (rotation normalised) |
| [Sandbox](../systems/Sandbox.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: shape and grass tile entities (shapes destroyed with their animal or replaced when it grows) |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **W** | view | draw: pose of a shape |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | view, get | position and rotation set on reset |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | view, get | position for the probes; written by a reset |
| [SphereTask](../systems/SphereTask.md) | system | World | **R** | view, get | position for bounds and home distance |
| [SphereView](../systems/SphereView.md) | system | Host | **RW** | view, get, emplace, create_entity, destroy_entity | World: sphere pose (read). Host: marker entities created and positioned. |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **RW** | view, get | starting pose; moved by `stepWalker` |
| [Torch](../systems/Torch.md) | system | Host | **RW** | create_entity, emplace, get, destroy_entity | the torch's position, rewritten each tick when carried |
| [VRBody](../systems/VRBody.md) | system | Host | **RW** | view | position += head delta |
| [VRControl](../systems/VRControl.md) | system | Host | **RW** | emplace, get | Hand entities: created in init, position/rotation/scale written each tick; thrown boxes via `spawnBox`. |
| [VRHands](../systems/VRHands.md) | system | Host | **R** | view | view filter only |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | view, get | World: sphere position. |
| [VegetationLineup](../systems/VegetationLineup.md) | system | Host | **W** | create_entity, emplace | position on the ground (no rotation, scale 1) |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **W** | create_entity, emplace, destroy_entity | plant position, yaw, scale; plants of a destroyed chunk are destroyed |
| [WorldView](../systems/WorldView.md) | system | Host | **RW** | view, emplace, get, create_entity, destroy_entity | World: source poses (read). Host: created and written. |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | view | position, rotation, scale.y, matrix |
| [pass:model](../systems/pass_model.md) | pass |  | **R** | view | instance matrix |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | view | position, scale.y (height, radius), matrix |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | view | position of the point light |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view | plant and point light positions |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view, get | plant and model matrices |
| [renderer:TreeShade](../systems/renderer_TreeShade.md) | renderer |  | **R** | try_get | root position and scale.y of the plant at construction |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalSync](../systems/AnimalSync.md)

_None._

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [BodySync](../systems/BodySync.md)

- Emplaces PhysicsPose on drawn shape entities.

### [BoxDrop](../systems/BoxDrop.md)

- Creates `count` entities at init
- Consumes the world RNG stream

### [BoxRing](../systems/BoxRing.md)

- Creates 12 entities with dynamic Jolt bodies.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).
- Logs an error (ModelManager) for each glTF that fails to load.

### [MountSpawn](../systems/MountSpawn.md)

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

### [MountSteering](../systems/MountSteering.md)

_None._

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [PhysicsStep](../systems/PhysicsStep.md)

- Steps the world's Jolt system (JobSystemSingleThreaded with `threads: 1`)
- Tracy zone `Jolt update`

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [SphereTask](../systems/SphereTask.md)

- Parks the world (stops `Every`-phase systems) when the sphere leaves the field

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

### [Torch](../systems/Torch.md)

- Creates one entity at init, destroys it at finish

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [VegetationLineup](../systems/VegetationLineup.md)

- Creates plant entities at init
- Logs every plant position
- Reads the vegetation library index on first use

### [VegetationScatter](../systems/VegetationScatter.md)

- Creates and destroys plant entities
- Reads `resources/vegetation/library.json` on first use
- Logs the selected species, warnings for unknown ids

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

### [pass:model](../systems/pass_model.md)

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction
- Descriptor set writes (one combined image sampler per material)
- Records one indexed draw per model part per instance into each target's command buffer

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

### [renderer:Lights](../systems/renderer_Lights.md)

- Writes a host-visible uniform buffer each frame

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

### [renderer:TreeShade](../systems/renderer_TreeShade.md)

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:44`](../../../src/scene/system_registry.cpp#L44) | **RW** | JSON emplace and save |
| [`src/scene/probe.cpp:15`](../../../src/scene/probe.cpp#L15) | **R** | behaviour probe rows (position and rotation) |
| [`src/renderer/lighting/lights.cpp:78`](../../../src/renderer/lighting/lights.cpp#L78) | **R** | positions of the point lights |
| [`src/renderer/tree_shade.cpp`](../../../src/renderer/tree_shade.cpp) | **R** | plant positions for the crown shadow map |

