---
title: "src/logic/player"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/player/`

The physical players ported from Unity Dynamical (GenericPlayer, FPSPlayer, VRPlayer, Hand, Grabber, Thrower, GenericPlayerInput) and riding: a player is an entity with a dynamic capsule RigidBody at its eyes whose abilities are components, each with one host system; systems only meet through components. Simulation library code, no window or headset dependency (the device systems for keyboard, mouse and gamepad live in src/view/player_input.*).

## How it fits together

**Entry points.** `registerPlayer()` (src/logic/player/player_body.cpp:325, called from src/scene/system_registry.cpp:195) registers PlayerSpawn, VRPlayerInput, LookTurn, VRBody, PlayerLegs, VRHands, Grab, Hold, BodyDrives, PlayerViewpoint and, through `registerMounts()` (src/logic/player/mount.cpp:534), Mountables, Mounting, MountSteering, RiderSeat, MountSpawn; all Host scope. `makeFPSPlayer` / `makeVRPlayer` build a player as a list of components (used by PlayerSpawn and tests). No component of this folder is registered for scene files.

**Data flow per frame.** Device systems write the input components (MouseKeyboardInput, ControllersInput in the viewer; VRPlayerInput here from the `VRInput` context). Every consumer asks `playerInput(reg, entity)` (generic_input.cpp) for the active device used last (or a ScriptedInput) and calls its getters; presses are detected against stored states (`Holder::was_interact`, `Rider::was_jump`). LookTurn / VRBody write `PlayerView`; Mounting / MountSteering turn input into a ride and an `AnimalSteer`; Mountables gives animals a `Mountable` and a kinematic collider. Then, at the physics rate, the steps registered in `FixedSteps::before` run in scene order: PlayerLegs (stand / walk / jump forces, `applied_force`), RiderSeat (seat force), VRHands (hand drive targets, failsafe), Grab (FixedConstraints), Hold (held drive target), BodyDrives (SixDOFConstraint motors). PlayerLegs also posts `TerrainNeeds` boxes so TerrainColliders meshes the ground under the legs. After Physics, PlayerViewpoint writes the `Camera` and `VRRig` contexts.

**Collision.** `PlayerCollision` (context) holds one Jolt GroupFilterTable; each player gets a group id (`PlayerLegs::group`), its parts a sub group (`PlayerGroups`), so a player's body, hands, held objects and ridden animal do not collide with each other. Shared helpers in body_drive.cpp: `playerBodyId`, `bodyEntity` (Jolt user data -> entity, validated), `bodyMass`, `playerCollision`, `setPlayerGroup`, `clearPlayerGroup`.

**Riding.** Rider (player) and Mountable (animal) meet in Mounting, MountSteering and RiderSeat; the animal only sees `AnimalSteer` (src/logic/animals/steer.h), followed by SteeredWalk (kinematic animals) or AnimalBotSteer (the physical one through AnimalBotProxy).

Scenes: player_fps, player_vr, player_horse, player_deer. Tests PLAYER.* (tests/unit/player.cpp), MOUNT.* (tests/unit/mount.cpp). Docs: docs/players.md.

## Files

| File | Role |
|---|---|
| [`body_drive.cpp`](../../../src/logic/player/body_drive.cpp) | Shared helpers (playerBodyId, bodyEntity, bodyMass, playerCollision, setPlayerGroup, clearPlayerGroup) and BodyDrives (SixDOFConstraint velocity motors) |
| [`generic_input.cpp`](../../../src/logic/player/generic_input.cpp) | Movement / view axis logic of the devices, stick dead zone, playerInput() device selection |
| [`generic_input.h`](../../../src/logic/player/generic_input.h) | GenericPlayerInput interface and its components MouseKeyboardInput, ControllersInput, VRPlayerInput, ScriptedInput; playerInput() |
| [`grab.cpp`](../../../src/logic/player/grab.cpp) | Grab (VR hands' FixedConstraints and throws) and Hold (FPS pick up / drop / throw) |
| [`mount.cpp`](../../../src/logic/player/mount.cpp) | Riding systems: measuring a species' saddle and trunk, colliders, getting on and off, steering, the seat force, the spawn row of animals |
| [`mount.h`](../../../src/logic/player/mount.h) | Riding: Mountable, MountCollider, Rider components, saddleOf, Mountables / Mounting / MountSteering / RiderSeat / MountSpawn classes, registerMounts |
| [`player.h`](../../../src/logic/player/player.h) | Components of the player (PlayerView, LookTurn, DesktopView, ThirdPerson, PlayerLegs, BodyDrive, VRTracking, VRBody, Hand, Grabber, Grabbed, Ungrabbable, Holder, Held, Prop), makeFPSPlayer / makeVRPlayer, registerPlayer |
| [`player_body.cpp`](../../../src/logic/player/player_body.cpp) | makeFPSPlayer, makeVRPlayer, PlayerSpawn, LookTurn, PlayerLegs, PlayerViewpoint, registerPlayer |
| [`player_systems.h`](../../../src/logic/player/player_systems.h) | System classes (PlayerSpawnSys ... PlayerViewpointSys), PlayerGroups sub groups, the PlayerCollision context variable, shared physics helpers' declarations |
| [`vr_player.cpp`](../../../src/logic/player/vr_player.cpp) | VRPlayerInput, VRBody, VRHands |

## Systems implemented here

- [BodyDrives](../systems/BodyDrives.md): Owns one Jolt SixDOFConstraint with force-limited velocity motors per `BodyDrive`, and each physics step sets its target velocities to bring the body to its pose relative to the anchor.
- [Grab](../systems/Grab.md): Unity's Grabber and Thrower: while a hand's grip is held, locks it with a Jolt FixedConstraint to what it touches (a body or the world), and on release throws a body with the player's and controller's velocity.
- [Hold](../systems/Hold.md): The FPS hold: interact picks up the dynamic body looked at (a BodyDrive anchored on the player brings it in front of the eyes), interact again drops it, primary throws it, the control axis changes the distance.
- [LookTurn](../systems/LookTurn.md): Turns the `PlayerView` of players with a `LookTurn` by the view axis of their input (mouse motion, or a stick at a rate).
- [MountSpawn](../systems/MountSpawn.md): Places a row of kinematic animals of one species on the ground at the start, to be ridden.
- [MountSteering](../systems/MountSteering.md): For a riding player, turns its walk axis along the view's yaw into the heading and speed of the animal's `AnimalSteer`.
- [Mountables](../systems/Mountables.md): Gives the animals of the listed species a `Mountable` measured once per species on its skin (saddle, carrying joint, trunk box, speeds), and a kinematic collider body while a rider is around.
- [Mounting](../systems/Mounting.md): On a press of jump, a Rider gets on the free Mountable its body touches (legs limp, AnimalSteer on the animal) or off the one it rides; also gets off when the animal is gone or the seat is lost.
- [PlayerLegs](../systems/PlayerLegs.md): Unity's GenericPlayer legs: at the physics rate, stands the body over the ground with a capped upward force, walks it along the view's yaw and jumps, all as forces on its dynamic body; asks for terrain colliders under the legs.
- [PlayerSpawn](../systems/PlayerSpawn.md): Creates one physical player (FPS or VR) on the ground and a few boxes (props) in front of it, optionally a flat ground.
- [PlayerViewpoint](../systems/PlayerViewpoint.md): After Physics, puts the desktop `Camera` at the eyes of the `DesktopView` player (or behind it with `ThirdPerson`) and the `VRRig` so that the tracked head sits on the `VRBody`.
- [RiderSeat](../systems/RiderSeat.md): Holds a rider's body over the saddle with a force that cancels gravity and pulls toward the saddle like a critically damped spring, eased in over `settle` and capped at `max_acceleration`.
- [VRBody](../systems/VRBody.md): Unity's VRPlayer: moves the player's body with the head's motion in the room, turns the play area with the view axis, sets the legs' height from the head and the view from the head's gaze, and holds poses while the session is not focused.
- [VRHands](../systems/VRHands.md): At the physics rate, turns each VR hand's last trusted controller state into its `BodyDrive` target, teleports a hand too far from its target, and passes the legs' forces on to the hands.
- [VRPlayerInput](../systems/VRPlayerInput.md): Copies the headset state of the `VRInput` context variable into the `VRTracking` and `VRPlayerInput` components of every VR player.

## Components and context types defined here

- [`BodyDrive`](../components/BodyDrive.md) (component): Drives a dynamic body to a pose relative to an anchor body with force-limited velocity motors (Unity's ConfigurableJoint drive as the hand uses it).
- [`ControllersInput`](../components/ControllersInput.md) (component): Unity's MultiControllerInput: a gamepad's sticks, triggers and buttons; a GenericPlayerInput.
- [`DesktopView`](../components/DesktopView.md) (tag): The desktop camera sits at this player's eyes.
- [`Grabbed`](../components/Grabbed.md) (component): On a dynamic body held by one or two VR hands: which hands.
- [`Grabber`](../components/Grabber.md) (component): Unity's Grabber and Thrower on a hand: locks onto what it touches while the grip is held, throws on release.
- [`Hand`](../components/Hand.md) (component): Unity's Hand: a rigid body following a controller through a BodyDrive anchored on its player; teleported when more than `failsafe` away.
- [`Held`](../components/Held.md) (component): On the body a Holder holds: by whom.
- [`Holder`](../components/Holder.md) (component): The FPS hold: picks up the dynamic body looked at and holds it in front of the eyes through a BodyDrive.
- [`LookTurn`](../components/LookTurn.md) (component): Marks a player whose view axis turns its PlayerView (Unity's LookTurn).
- [`MountCollider`](../components/MountCollider.md) (component): On the entity holding the kinematic box body of a Mountable.
- [`Mountable`](../components/Mountable.md) (component): On an animal that can be ridden: its saddle, the joint carrying it, its trunk box, the speeds a rider asks, its rider and collider.
- [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) (component): Unity's KeyboardPlayerInput: state of W, A, S, D, space, left shift, E (physical keys), the mouse motion, buttons and wheel; a GenericPlayerInput.
- [`PlayerCollision`](../components/PlayerCollision.md) (context): Context variable: the Jolt group filter shared by every player's bodies and the next free group id.
- [`PlayerLegs`](../components/PlayerLegs.md) (component): Unity's GenericPlayer legs: the body floats at `height` over the ground, walks and jumps by forces of the form gain x speed error x mass / 10.
- [`PlayerView`](../components/PlayerView.md) (component): Where a player looks, world space; the walk follows its yaw.
- [`Prop`](../components/Prop.md) (component): A box to grab made by PlayerSpawn; the viewer gives it a box model of this colour.
- [`Rider`](../components/Rider.md) (component): On a player that can ride: gets on the animal it touches with a jump, steers it, is carried over its saddle.
- [`ScriptedInput`](../components/ScriptedInput.md) (component): Plain input values written by a test or a script; a player with one listens to nothing else.
- [`ThirdPerson`](../components/ThirdPerson.md) (component): Puts the desktop camera behind and above a DesktopView player's eyes.
- [`Ungrabbable`](../components/Ungrabbable.md) (tag): Nothing grabs or picks up this entity.
- [`VRBody`](../components/VRBody.md) (component): Unity's VRPlayer: the body under the head, the play-area yaw, and the pose-hold state.
- [`VRPlayerInput`](../components/VRPlayerInput.md) (component): Unity's VRPlayerInput: the headset controllers' sticks, buttons and triggers; a GenericPlayerInput.
- [`VRTracking`](../components/VRTracking.md) (component): Head and hands of a headset in stage space, for one VR player.

