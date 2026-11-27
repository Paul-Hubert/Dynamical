# PlayerSpawn

| | |
|---|---|
| Class | `dy::PlayerSpawnSys` (`src/logic/player/player_systems.h`, `src/logic/player/player_body.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | `kind` (string, `"fps"`): `"vr"` makes a VR player, anything else an FPS one; `position` ([x, z], [0, 0]): where on the ground; `yaw` (float, 0): rad, 0 looks toward -Z; `props` (int, 8): boxes in front of the player; `ground` (bool, false): a flat `Ground` at y = 0 for scenes without terrain; `third_person` (float, 0): m, FPS only, a `ThirdPerson` camera this far behind |
| Runs | host pre; `tick` is empty, all the work is in `preinit` and `init`. Its preinit must come before `RigidBody`'s init (which builds the grounds), its init before the player systems tick |

## Purpose

Creates the physical player of the `player_*` scenes (docs/players.md) through `makeFPSPlayer` or `makeVRPlayer`, and a few
props to pick up or throw.

## Behaviour

- **Constructor**: reads the params above; `position` is used only when it is a 2-element array.
- **preinit**: when `ground` is true, creates an entity with a `Ground` of size 1200 x 10 x 1200 m (the physics builds it as a
  static box at y = 0).
- **init**:
  1. The ground height at (x, z) is `TerrainGenerator::surfaceHeight` when the `std::shared_ptr<TerrainGenerator>` context
     variable exists, else 0.
  2. The eyes are put 1.8 m over the ground at `position`.
  3. VR: `makeVRPlayer(reg, eyes, yaw)`. FPS: `makeFPSPlayer(reg, eyes, yaw)`, plus `ThirdPerson { distance = third_person }`
     when `third_person > 0`.
  4. `props` boxes in an arc from -50° to +50° around the yaw, 0.9 to 1.4 m away (by `i % 3`), side 0.15 to 0.36 m (by
     `i % 4`), dropped from 0.6 m + size over the ground. Every fourth box is grey and 40 kg ("a heavy one that weighs on the
     arm"), the others orange with mass 300 x size³.
- `makeFPSPlayer`: entity with `Transform` at the eyes, a dynamic capsule `RigidBody` (half extents 0.108 / 0.342, offset
  -0.45 m so its top is at the eyes, 70 kg, `lock_rotation`, friction 0.2, restitution 0), `MouseKeyboardInput`,
  `ControllersInput`, `PlayerView` (yaw), `PlayerLegs`, `LookTurn`, `DesktopView`, `Holder`, `Rider`.
- `makeVRPlayer`: the same body, with `VRPlayerInput`, `PlayerView`, `PlayerLegs`, `VRTracking`, `VRBody` (yaw, head at 1.8 m);
  two hand entities (`Hand` with `rest` ±0.22, -0.45, -0.3 m from the head, `Transform`, a 1.5 kg dynamic box `RigidBody`
  0.08 x 0.1 x 0.18 m, `BodyDrive` anchored on the player at the rest pose, `Grabber`), stored in `VRBody::hands`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Ground` | component | W | create, emplace (preinit, `ground`) |
| `TerrainGenerator` | context | R | ctx find (`std::shared_ptr`) |
| `Transform`, `RigidBody` | component | W | emplace on player, hands, props |
| `MouseKeyboardInput`, `ControllersInput`, `LookTurn`, `DesktopView`, `Holder`, `Rider`, `ThirdPerson` | component / tag | W | emplace (FPS) |
| `VRPlayerInput`, `VRTracking`, `VRBody`, `Hand`, `BodyDrive`, `Grabber` | component | W | emplace (VR) |
| `PlayerView`, `PlayerLegs` | component | W | emplace |
| `Prop` | component | W | emplace on props |

## Side effects

- Creates 1 (FPS) or 3 (VR) entities plus `props` prop entities; their Jolt bodies are made later by `RigidBody`.
- Optionally creates a `Ground` entity.

## Interactions

- `RigidBody` (after it in the pre list) gives the bodies; `PlayerModels` (viewer) gives props and hands a model.
- Every other player system works on what it creates.

## Tests and scenes

Used by `player_fps`, `player_vr`, `player_horse`, `player_deer`; captures `tests/capture/player_*.capture.json`. The unit
tests (`tests/unit/player.cpp`, `tests/unit/mount.cpp`) call `makeFPSPlayer` / `makeVRPlayer` directly.
