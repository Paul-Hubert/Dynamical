# PlayerSpawn

`PlayerSpawnSys` · [`src/logic/player/player_body.cpp`](../../../src/logic/player/player_body.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Makes the one physical player of a scene, FPS or VR, standing on the ground at a given place, and a row of boxes in front of it to pick up or grab. It can also lay a flat ground for scenes without a terrain.

## Behaviour

**Constructor.** Reads the parameters below. `position` is taken only when it is an array of two numbers.

**preinit.** With `"ground": true`, creates an entity with a `Ground` of size 1200 x 10 x 1200 m. This has to happen before `RigidBody`'s init, which makes the Jolt bodies of the grounds, so `PlayerSpawn` must come before `RigidBody` in the scene.

**init.**
1. The ground height is `TerrainGenerator::surfaceHeight(x, z)` when the registry has a `std::shared_ptr<TerrainGenerator>` context variable, else 0. The eyes are put 1.8 m above the ground at `(position.x, position.y)` (the second number is world Z).
2. `kind: "vr"` calls `makeVRPlayer(reg, eyes, yaw)`; anything else calls `makeFPSPlayer(reg, eyes, yaw)` and, when `third_person > 0`, adds a `ThirdPerson` with `distance = third_person`.
3. `props` boxes are placed on an arc from -50 to +50 degrees around the facing direction (turned by `yaw`), 0.9, 1.15 or 1.4 m out (`i % 3`). Size is `0.15 + 0.07 x (i % 4)` m; every fourth box (`i % 4 == 3`) weighs 40 kg and is grey, the others weigh `300 x size^3` kg and are orange. Each is dropped from `ground + 0.6 + size`. A box is `Transform` (scale = size) + `RigidBody` (box, half extent size / 2, dynamic) + `Prop` (colour). With one prop it goes straight ahead.

**tick.** Nothing.

What the makers put on the player:

| | FPS (`makeFPSPlayer`) | VR (`makeVRPlayer`) |
|---|---|---|
| `Transform` | at the eyes, identity rotation | same |
| `RigidBody` | capsule, half extent (0.108, 0.342), offset (0, -0.45, 0), 70 kg, `lock_rotation`, friction 0.2, restitution 0 | same |
| input | `MouseKeyboardInput`, `ControllersInput` | `VRPlayerInput` |
| look | `PlayerView` (yaw), `LookTurn`, `DesktopView` | `PlayerView` (yaw), `VRTracking`, `VRBody` (yaw, head = (0, 1.8, 0), hands) |
| other | `PlayerLegs`, `Holder`, `Rider` | `PlayerLegs` |
| hands | none | two entities: `Hand` (player, side, rest = (+-0.22, -0.45, -0.3)), `Transform` at the rest pose (scale 0.08 x 0.1 x 0.18), `RigidBody` box 1.5 kg restitution 0, `BodyDrive` anchored on the player at the rest pose, `Grabber` |

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `kind` | `"fps"` | `"vr"` makes a VR player, anything else an FPS player |
| `position` | `[0, 0]` | `[x, z]` of the player on the ground |
| `yaw` | `0` | rad, facing (0 looks toward -Z); also turns the arc of props |
| `props` | `8` | number of boxes |
| `ground` | `false` | a flat `Ground` at y = 0 for scenes without a terrain |
| `third_person` | `0` | m; > 0 adds a `ThirdPerson` at that distance (FPS only) |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Ground](../components/Ground.md) | create | preinit | flat ground when `ground` is set |
| [Transform](../components/Transform.md) | create | init | player, hands, props |
| [RigidBody](../components/RigidBody.md) | create | init | player capsule, hand boxes, prop boxes |
| [PlayerView](../components/PlayerView.md), [PlayerLegs](../components/PlayerLegs.md) | create | init | both kinds |
| [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [LookTurn](../components/LookTurn.md), [DesktopView](../components/DesktopView.md), [Holder](../components/Holder.md), [Rider](../components/Rider.md) | create | init | FPS player |
| [ThirdPerson](../components/ThirdPerson.md) | create | init | FPS player with `third_person` > 0 |
| [VRPlayerInput](../components/VRPlayerInput.md), [VRTracking](../components/VRTracking.md), [VRBody](../components/VRBody.md) | create | init | VR player |
| [Hand](../components/Hand.md), [BodyDrive](../components/BodyDrive.md), [Grabber](../components/Grabber.md) | create | init | VR hands |
| [Prop](../components/Prop.md) | create | init | the boxes |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | `std::shared_ptr<TerrainGenerator>`, found if present: ground height of the player and the props |

## Side effects

- Creates the player entity (plus two hand entities for VR) and `props` box entities. Their Jolt bodies are created later by `RigidBody`.
- With `ground`, creates one `Ground` entity in preinit.
- No randomness: the layout is fixed by the parameters.

## Order and dependencies

- Before `RigidBody` (the `Ground` must exist at its init; the bodies are made on its tick).
- With a terrain, after the systems that put the `TerrainGenerator` in the context (`ChunkManager` / `ChunkGenerator`), since it reads it in init.
- The player it makes needs the other player systems to do anything: `MouseKeyboardInput`, `ControllersInput`, `LookTurn`, `PlayerLegs`, `Hold`, `BodyDrives`, `PlayerViewpoint` for FPS; `VRPlayerInput`, `VRBody`, `PlayerLegs`, `VRHands`, `Grab`, `BodyDrives`, `PlayerViewpoint` for VR. `PlayerModels` gives the hands and props a model.
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer` (`ground: true`, `props: 0`).

## Tests

No unit test runs the system itself. `tests/unit/player.cpp` (`PLAYER.*`) and `tests/unit/mount.cpp` (`MOUNT.*`) build players with `makeFPSPlayer` / `makeVRPlayer`. Captures `tests/capture/player_fps.capture.json`, `player_vr.capture.json`, `player_horse.capture.json`, `player_deer.capture.json` run the scenes.
