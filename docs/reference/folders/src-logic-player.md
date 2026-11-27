# src/logic/player

Physical players (docs/players.md): Unity Dynamical's `GenericPlayer`, `FPSPlayer`, `VRPlayer`, `Hand`, `Grabber` and
`Thrower` ported to EnTT and Jolt, and riding (`mount.*`). A player is an entity with a dynamic, rotation-locked capsule
`RigidBody` whose `Transform` is its eyes; what it can do is the components it carries, each handled by one host system.
Systems only meet through components. What acts on bodies runs as a `FixedSteps` step (Unity's FixedUpdate) at the physics
rate; the rest once a frame.

## Files

| File | What |
|---|---|
| `player.h` | Player components (`PlayerView`, `LookTurn`, `DesktopView`, `ThirdPerson`, `PlayerLegs`, `BodyDrive`, `VRTracking`, `VRBody`, `Hand`, `Grabber`, `Grabbed`, `Ungrabbable`, `Holder`, `Held`, `Prop`), `makeFPSPlayer`, `makeVRPlayer`, `registerPlayer` |
| `player_systems.h` | The system classes, `PlayerGroups` (collision sub groups), the `PlayerCollision` context variable, shared helpers (`playerBodyId`, `bodyEntity`, `bodyMass`, `playerCollision`, `setPlayerGroup`, `clearPlayerGroup`) |
| `player_body.cpp` | `makeFPSPlayer`, `makeVRPlayer`, `PlayerSpawn`, `LookTurn`, `PlayerLegs`, `PlayerViewpoint`, and the registration of every player system |
| `vr_player.cpp` | `VRPlayerInput`, `VRBody`, `VRHands` |
| `grab.cpp` | `Grab` (hand locks on what it touches, throws) and `Hold` (FPS pick up, hold, drop, throw) |
| `body_drive.cpp` | The shared helpers and `BodyDrives` (SixDOFConstraint velocity motors) |
| `generic_input.h` | `GenericPlayerInput` interface and its device components `MouseKeyboardInput`, `ControllersInput`, `VRPlayerInput`, `ScriptedInput`; `playerInput()` |
| `generic_input.cpp` | Movement axes of the devices, the gamepad dead zone, `playerInput()` (scripted first, else the active device used last, else a null input) |
| `mount.h` | Riding: `Mountable`, `MountCollider`, `Rider`, `saddleOf`, the mount system classes, `registerMounts` |
| `mount.cpp` | `Mountables`, `Mounting`, `MountSteering`, `RiderSeat`, `MountSpawn` |

## Main types and entry points

- `makeFPSPlayer(reg, eyes, yaw)`: keyboard + mouse and gamepad, legs, look, desktop camera, hold, rider.
  `makeVRPlayer(reg, eyes, yaw)`: VR input, tracking, `VRBody`, two hand entities with `BodyDrive` and `Grabber`.
- Input: `playerInput(reg, entity)` returns a `const GenericPlayerInput&`; buttons are states, presses are tracked by who
  needs them (`Holder::was_interact`, `Rider::was_jump`). The mouse and gamepad components are written by the viewer's
  `MouseKeyboardInput` and `ControllersInput` systems (`src/view/`).
- Collisions: `PlayerCollision` holds one `JPH::GroupFilterTable`; each player gets a group (allocated by `PlayerLegs`) and
  its bodies sub groups (`body`, `left_hand`, `right_hand`, `held_*`, `mount`); body and hands, a hand and what it holds,
  the body and what it holds, a rider and its animal do not collide.
- `BodyDrive` is how hands and held bodies move: a target pose relative to an anchor, driven by `BodyDrives`.
- Riding: `Mountables` gives animals a saddle and a collider; `Mounting` gets on and off; `MountSteering` writes
  `AnimalSteer` (`src/logic/animals/steer.h`); `RiderSeat` carries the body.
- Order in a scene's host pre list: spawners, device inputs, `LookTurn` / `VRPlayerInput` / `VRBody`, `Mounting`,
  `MountSteering`, (`SteeredWalk`, `AnimalAnimation`, `AnimalGait`, `Mountables`), `PlayerLegs`, `RiderSeat`, `VRHands`,
  `Grab`, `Hold`, `BodyDrives`, then `RigidBody`, `TerrainColliders`, `Physics`, `PlayerViewpoint`. The fixed steps run in
  the order the systems registered them at preinit, which is this order.

## Systems

- [PlayerSpawn](../systems/PlayerSpawn.md)
- [VRPlayerInput](../systems/VRPlayerInput.md)
- [LookTurn](../systems/LookTurn.md)
- [VRBody](../systems/VRBody.md)
- [PlayerLegs](../systems/PlayerLegs.md)
- [VRHands](../systems/VRHands.md)
- [Grab](../systems/Grab.md)
- [Hold](../systems/Hold.md)
- [BodyDrives](../systems/BodyDrives.md)
- [PlayerViewpoint](../systems/PlayerViewpoint.md)
- [Mountables](../systems/Mountables.md)
- [Mounting](../systems/Mounting.md)
- [MountSteering](../systems/MountSteering.md)
- [RiderSeat](../systems/RiderSeat.md)
- [MountSpawn](../systems/MountSpawn.md)

Tests: `tests/unit/player.cpp` (PLAYER.1 to 9), `tests/unit/mount.cpp` (MOUNT.1 to 5). Scenes `player_fps`, `player_vr`,
`player_horse`, `player_deer`.
