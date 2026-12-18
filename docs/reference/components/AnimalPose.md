---
title: "AnimalPose"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/animal.h:182"
registered_as: ""
---
# AnimalPose

The pose of an animal this frame: its joints relative to their parents, in model space, and the skinning matrices.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/animal.h:182`](../../../src/logic/animals/animal.h#L182) |

## Description

Written by `AnimalAnimation` (`evaluate`: the clip blended with the one it comes from), then for walking animals the `world` and `skin` arrays are replaced by `AnimalGait` (body bent along the path, feet planted by leg IK); `local` stays the clip's. Model space: metres, Y up, the animal looks down -Z, feet around y = 0; the entity's `Transform` takes it to the world. All three arrays have one entry per joint of the species (parents before children). `skin[i] = world[i] * inverse_bind[i]`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `local` | `std::vector<JointPose>` | empty | per joint: translation, rotation, scale relative to the parent |
| `world` | `std::vector<glm::mat4>` | empty | per joint: model-space matrix; what attachments (saddle) use |
| `skin` | `std::vector<glm::mat4>` | empty | per joint: matrix taking a bind-pose vertex to the pose (uploaded by AnimalPass) |

## Lifecycle

Emplaced by `AnimalAnimation` on any `Animal` without one (also by `AnimalBotSteer` on proxies and by the animal viewer); destroyed with the entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [Herds](../systems/Herds.md), [Mountables](../systems/Mountables.md), [Mounting](../systems/Mounting.md), [RiderSeat](../systems/RiderSeat.md), [pass:animals](../systems/pass_animals.md) |
| **W** write | [AnimalAnimation](../systems/AnimalAnimation.md), [AnimalBotSteer](../systems/AnimalBotSteer.md) |
| **RW** readwrite | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalGait](../systems/AnimalGait.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **RW** | emplace, get | Host: `world` joint matrices and `skin` matrices written every frame. |
| [AnimalAnimation](../systems/AnimalAnimation.md) | system | Host | **W** | try_get, emplace | emplaced when missing; `local`, `world` and `skin` fully rewritten by `evaluate` |
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **W** | emplace, get, destroy_entity | `world`: the joints from the ragdoll's segments |
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **RW** | view | reads the clip pose `world`; rewrites `world` (bent, lowered, legs solved) and `skin`; `local` unchanged |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **R** |  | storage created in preinit only |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **R** |  | storage created in preinit only (AnimalAnimation fills it) |
| [Herds](../systems/Herds.md) | system | Host | **R** |  | storage created in preinit only |
| [Mountables](../systems/Mountables.md) | system | Host | **R** | all_of | whether a proxy has a skeleton |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | saddleOf (joint carrying the saddle) |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **R** | try_get | saddleOf: world matrix of the carrying joint |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | view | skin matrices copied to the joint buffer |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalAnimation](../systems/AnimalAnimation.md)

- Reads `resources/animals/library.json` (preinit) and each species' `species/<id>.json`, `.bin` (skeleton part) and `.anim` on first use, on the main thread
- Logs the library size, or a warning when there is no library; logs an error once per species that fails to load
- Runs a taskflow on the shared executor (waited for)

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/animal_pass.cpp:390`](../../../src/renderer/passes/animal_pass.cpp#L390) | **R** | skinning matrices copied to the frame's storage buffer |
| [`src/view/animal_view.cpp:78`](../../../src/view/animal_view.cpp#L78) | **W** | pose of a ragdoll's skin written from its segments |

