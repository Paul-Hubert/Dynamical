# src/logic/player

The physical players, ported from Unity Dynamical's `GenericPlayer`, `FPSPlayer`, `VRPlayer`, `Hand`, `Grabber`, `Thrower` and input scripts, and riding animals. A player is an entity with a dynamic `RigidBody` (capsule, `lock_rotation`) at its eyes; what it can do is the components it carries, each with one system, and systems only meet through components. A VR hand and an object the FPS player holds are the same thing to the physics: a dynamic body with a `BodyDrive` anchored on the player. What acts on bodies runs in a `FixedSteps` step at the physics rate (Unity's `FixedUpdate`); the rest runs once a frame.

This folder is simulation only: no window, no headset. The devices of the window are in `src/view/player_input.{h,cpp}` (`MouseKeyboardInput`, `ControllersInput`, `PlayerModels`); the animal's side of a ride (`AnimalSteer`, `SteeredWalk`, `AnimalBotSteer`, `AnimalBotProxy`) is in `src/logic/animals/steer.{h,cpp}`.

## Files

| File | What it holds |
|---|---|
| [`player.h`](../../../../../../src/logic/player/player.h) | the player components (`PlayerView`, `LookTurn`, `DesktopView`, `ThirdPerson`, `PlayerLegs`, `BodyDrive`, `VRTracking`, `VRBody`, `Hand`, `Grabber`, `Grabbed`, `Ungrabbable`, `Holder`, `Held`, `Prop`), `makeFPSPlayer`, `makeVRPlayer`, `registerPlayer` |
| [`player_systems.h`](../../../../../../src/logic/player/player_systems.h) | the system classes, `PlayerGroups` sub groups, `PlayerCollision`, shared helpers (`playerBodyId`, `bodyEntity`, `bodyMass`, `playerCollision`, `setPlayerGroup`, `clearPlayerGroup`) |
| [`generic_input.h`](../../../../../../src/logic/player/generic_input.h) / [`.cpp`](../../../../../../src/logic/player/generic_input.cpp) | `GenericPlayerInput` interface and its components `MouseKeyboardInput`, `ControllersInput`, `VRPlayerInput`, `ScriptedInput`; `playerInput()` |
| [`player_body.cpp`](../../../../../../src/logic/player/player_body.cpp) | makers, `PlayerSpawn`, `LookTurn`, `PlayerLegs`, `PlayerViewpoint`, registration |
| [`vr_player.cpp`](../../../../../../src/logic/player/vr_player.cpp) | `VRPlayerInput`, `VRBody`, `VRHands` |
| [`grab.cpp`](../../../../../../src/logic/player/grab.cpp) | `Grab` (VR hands), `Hold` (FPS hold) |
| [`body_drive.cpp`](../../../../../../src/logic/player/body_drive.cpp) | shared helpers, the `PlayerCollision` filter, `BodyDrives` |
| [`mount.h`](../../../../../../src/logic/player/mount.h) / [`.cpp`](../../../../../../src/logic/player/mount.cpp) | riding: `Mountable`, `MountCollider`, `Rider`, `saddleOf`, `Mountables`, `Mounting`, `MountSteering`, `RiderSeat`, `MountSpawn` |

## Systems

All Host. In the scenes they sit in the pre list before `RigidBody`, `TerrainColliders` and `Physics`, with `PlayerViewpoint` after them.

| System | Lifecycle | What it does |
|---|---|---|
| [PlayerSpawn](../../../../systems/PlayerSpawn.md) | preinit, init | one FPS or VR player, props, optional flat ground |
| [VRPlayerInput](../../../../systems/VRPlayerInput.md) | tick | `VRInput` to `VRTracking` and `VRPlayerInput` |
| [LookTurn](../../../../systems/LookTurn.md) | tick | view axis to `PlayerView` |
| [VRBody](../../../../systems/VRBody.md) | tick | body follows the head, play area turns, poses held without focus |
| [PlayerLegs](../../../../systems/PlayerLegs.md) | tick, fixed | stand, walk, jump forces; terrain needs |
| [VRHands](../../../../systems/VRHands.md) | fixed | controller to hand drive, failsafe, legs' forces to the hands |
| [Grab](../../../../systems/Grab.md) | fixed | fixed constraint on what a hand touches, throw |
| [Hold](../../../../systems/Hold.md) | tick, fixed | FPS pick up, carry, drop, throw |
| [BodyDrives](../../../../systems/BodyDrives.md) | fixed | the six degrees of freedom motors |
| [PlayerViewpoint](../../../../systems/PlayerViewpoint.md) | tick | `Camera` and `VRRig` at the player, after `Physics` |
| [Mountables](../../../../systems/Mountables.md) | tick | `Mountable` on animals, kinematic colliders near riders |
| [Mounting](../../../../systems/Mounting.md) | tick | get on / off with jump |
| [MountSteering](../../../../systems/MountSteering.md) | tick | walk axis and view to `AnimalSteer` |
| [RiderSeat](../../../../systems/RiderSeat.md) | tick, fixed | spring force holding the rider over the saddle |
| [MountSpawn](../../../../systems/MountSpawn.md) | init | animals standing at the spawn |

Viewer systems in `src/view/player_input.cpp`: [MouseKeyboardInput](../../../../systems/MouseKeyboardInput.md), [ControllersInput](../../../../systems/ControllersInput.md), [PlayerModels](../../../../systems/PlayerModels.md).

Fixed steps run in the order the systems were preinitialised, i.e. the scene's list: `PlayerLegs`, `RiderSeat`, `VRHands`, `Grab`, `Hold`, `BodyDrives`.

## Components and context variables

Components: [PlayerView](../../../../components/PlayerView.md), [LookTurn](../../../../components/LookTurn.md), [DesktopView](../../../../components/DesktopView.md), [ThirdPerson](../../../../components/ThirdPerson.md), [PlayerLegs](../../../../components/PlayerLegs.md), [BodyDrive](../../../../components/BodyDrive.md), [VRTracking](../../../../components/VRTracking.md), [VRBody](../../../../components/VRBody.md), [Hand](../../../../components/Hand.md), [Grabber](../../../../components/Grabber.md), [Grabbed](../../../../components/Grabbed.md), [Ungrabbable](../../../../components/Ungrabbable.md), [Holder](../../../../components/Holder.md), [Held](../../../../components/Held.md), [Prop](../../../../components/Prop.md), [MouseKeyboardInput](../../../../components/MouseKeyboardInput.md), [ControllersInput](../../../../components/ControllersInput.md), [VRPlayerInput](../../../../components/VRPlayerInput.md), [ScriptedInput](../../../../components/ScriptedInput.md), [Mountable](../../../../components/Mountable.md), [MountCollider](../../../../components/MountCollider.md), [Rider](../../../../components/Rider.md).

Context variable: [PlayerCollision](../../../../components/PlayerCollision.md), the Jolt group filter: one group per player (given by `PlayerLegs`), a sub group per role (`body`, `left_hand`, `right_hand`, `held_left`, `held_right`, `held_both`, `held_body`, `mount`). A player's body does not collide with its hands, a hand not with what it holds, the FPS body not with what it holds, a rider and its hands not with the animal it rides.

None of these components is registered with `registerComponent`: scenes cannot declare them; `PlayerSpawn`, `MountSpawn`, `Mountables` and the tests make them.

## Around it

- `src/physics/`: `RigidBody` makes the bodies (and stores the entity in the Jolt body's user data, read by `bodyEntity`), `Physics` runs the `FixedSteps` and interpolates `Transform`s, `TerrainColliders` meshes the ground in the `TerrainNeeds` boxes.
- `src/logic/animals/`: `AnimalLibrary`, `Animal`, `AnimalPose`, `AnimalGait` (the saddle's joint, the walk analysed for the hips), `steer.{h,cpp}` (`AnimalSteer`, `SteeredWalk`, `AnimalBotSteer`, `AnimalBotProxy`), `HerdSys` (lets go of a steered member).
- `src/view/`: devices (`player_input.*`), `PlayerControl` (idle while a `DesktopView` exists), `spawnBox` in `spawn.{h,cpp}` (a dynamic box with the box model, used by `BaseScene`, `DebugMenu`, `VRControl`; not part of the players).
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer`. Tests: `PLAYER.*` (`tests/unit/player.cpp`), `MOUNT.*` (`tests/unit/mount.cpp`), `HERD.2`. Captures `tests/capture/player_*.capture.json`.

Design doc: [docs/players.md](../../../../../players.md).
