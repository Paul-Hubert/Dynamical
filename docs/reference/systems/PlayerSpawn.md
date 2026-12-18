---
title: "PlayerSpawn"
kind: system
generated: tools/gen_reference.py
class: "PlayerSpawnSys"
scope: "Host"
---
# PlayerSpawn

Creates one physical player (FPS or VR) on the ground and a few boxes (props) in front of it, optionally a flat ground.

| | |
|---|---|
| Kind | system |
| Class | `PlayerSpawnSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:39`](../../../src/logic/player/player_systems.h#L39), [`src/logic/player/player_body.cpp:122`](../../../src/logic/player/player_body.cpp#L122), [`src/logic/player/player_body.cpp:133`](../../../src/logic/player/player_body.cpp#L133), [`src/logic/player/player_body.cpp:138`](../../../src/logic/player/player_body.cpp#L138), [`src/logic/player/player_body.cpp:45`](../../../src/logic/player/player_body.cpp#L45), [`src/logic/player/player_body.cpp:72`](../../../src/logic/player/player_body.cpp#L72) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `kind` | string | "fps" | `"vr"` makes a VR player (`makeVRPlayer`), anything else an FPS player (`makeFPSPlayer`) |
| `position` | [float, float] | [0, 0] | x and z of the player on the ground, metres (read only when an array of 2) |
| `yaw` | float | 0 | radians, initial heading of the view (and of the VR play area); also turns the arc of props |
| `props` | int | 8 | boxes spawned in an arc in front of the player |
| `ground` | bool | false | adds a flat `Ground` (1200 x 10 x 1200 m, top at y = 0) for scenes without terrain |
| `third_person` | float | 0 | metres; > 0 gives the FPS player a `ThirdPerson` at that distance (ignored for VR) |

## Functionality

A spawn system: all its work is done in `preinit` and `init`, its `tick` is empty (src/logic/player/player_systems.h:45).

In `preinit` (src/logic/player/player_body.cpp:133), with `ground: true`, it creates an entity with a `Ground` of 1200 x 10 x 1200 m; this has to happen before `RigidBody`'s `init`, which builds the ground bodies.

In `init` (src/logic/player/player_body.cpp:138) it looks for the `std::shared_ptr<TerrainGenerator>` context variable; the ground height is `surfaceHeight(x, z)` when there is one, 0 otherwise. The eyes go 1.8 m above the ground at `position`. `makeVRPlayer` or `makeFPSPlayer` is called:

- **`makeFPSPlayer`** (src/logic/player/player_body.cpp:45): an entity with a `Transform` at the eyes and a dynamic capsule `RigidBody` (half extents 0.108 x 0.342, offset -0.45 m so its top is at the eyes, 70 kg, `lock_rotation`, friction 0.2, restitution 0), `MouseKeyboardInput`, `ControllersInput`, `PlayerView` (yaw), `PlayerLegs`, `LookTurn`, `DesktopView`, `Holder` and `Rider`. With `third_person` > 0 the spawn adds a `ThirdPerson` whose `distance` is that value.
- **`makeVRPlayer`** (src/logic/player/player_body.cpp:72): the same body with `VRPlayerInput`, `PlayerView`, `PlayerLegs`, `VRTracking` and a `VRBody` (yaw, head at (0, 1.8, 0) of the stage), plus two hand entities: `Hand` (player, side, rest pose +-0.22, -0.45, -0.3 from the head), `Transform` (scale = the box), a 1.5 kg box `RigidBody` (half extents 0.04 x 0.05 x 0.09, gravity on), a `BodyDrive` anchored on the player at the rest pose, and a `Grabber`. Their entities are written to `VRBody::hands`.

Then `props` boxes are put on an arc from -50 to +50 degrees in front of the player, 0.9 to 1.4 m away, 0.6 m plus their size above the ground: size 0.15 + 0.07 x (i % 4) m, mass 300 x size^3 kg except every fourth one which is a 40 kg grey box (too heavy for the FPS hold). Each has a `Transform` (scale = size), a dynamic box `RigidBody` and a `Prop` with its colour (the viewer's `PlayerModels` gives it a box model).

## Lifecycle

### `preinit`

With `ground`: creates an entity with a `Ground` (1200 x 10 x 1200 m), before RigidBody's init makes the grounds.

### `init`

Creates the player (makeFPSPlayer / makeVRPlayer, plus ThirdPerson) at the terrain height + 1.8 m, and the prop boxes.

### `tick`

Nothing.

## Expected behaviour

- Exactly one player entity is created per PlayerSpawn, with its eyes 1.8 m above the terrain surface (or y = 1.8 without terrain).
- A VR player comes with two hand entities, each with Hand, Transform, RigidBody, BodyDrive and Grabber, referenced by VRBody::hands.
- Every fourth prop weighs 40 kg; the others weigh 300 x size^3 kg.
- Creates no RigidBody bodies itself: RigidBody (later in the scene) builds them.

## Ordering

First of the player systems in `pre`; `preinit` must come before `RigidBody`'s init (which makes the Ground body), `init` after the terrain generator context exists (ChunkGenerator / ChunkManager earlier in the list). Used by scenes `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Ground`](../components/Ground.md) | **W** (write) | create_entity, emplace | preinit, with `ground: true`: size 1200 x 10 x 1200 |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | player at the eyes, hands, props |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | player capsule (70 kg, lock_rotation), hand boxes (1.5 kg), prop boxes |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **W** (write) | emplace | FPS player |
| [`ControllersInput`](../components/ControllersInput.md) | **W** (write) | emplace | FPS player |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **W** (write) | emplace | VR player |
| [`PlayerView`](../components/PlayerView.md) | **W** (write) | emplace | yaw from the params |
| [`PlayerLegs`](../components/PlayerLegs.md) | **W** (write) | emplace | defaults |
| [`LookTurn`](../components/LookTurn.md) | **W** (write) | emplace | FPS player |
| [`DesktopView`](../components/DesktopView.md) | **W** (write) | emplace | FPS player |
| [`ThirdPerson`](../components/ThirdPerson.md) | **W** (write) | emplace | FPS player with `third_person` > 0: distance |
| [`Holder`](../components/Holder.md) | **W** (write) | emplace | FPS player |
| [`Rider`](../components/Rider.md) | **W** (write) | emplace | FPS player |
| [`VRTracking`](../components/VRTracking.md) | **W** (write) | emplace | VR player |
| [`VRBody`](../components/VRBody.md) | **W** (write) | emplace | VR player: yaw, head (0, 1.8, 0), hands |
| [`Hand`](../components/Hand.md) | **W** (write) | create_entity, emplace | VR hands: player, side, rest |
| [`BodyDrive`](../components/BodyDrive.md) | **W** (write) | emplace | VR hands, anchored on the player at the rest pose |
| [`Grabber`](../components/Grabber.md) | **W** (write) | emplace | VR hands |
| [`Prop`](../components/Prop.md) | **W** (write) | create_entity, emplace | colour of each box |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `find<std::shared_ptr<TerrainGenerator>>()` in init: `surfaceHeight(x, z)` for the player and the props; 0 when absent |

## Side effects

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |

## Tests

- PLAYER.* tests/unit/player.cpp (call makeFPSPlayer / makeVRPlayer directly)
- MOUNT.* tests/unit/mount.cpp

## See also

- [docs/players.md](../../players.md)

