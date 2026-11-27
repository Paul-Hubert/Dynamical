# Hold

| | |
|---|---|
| Class | `dy::HoldSys` (`src/logic/player/player_systems.h`, `src/logic/player/grab.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `LookTurn` and `PlayerLegs` (group), before `BodyDrives` (which drives the held body). Its target update is a `FixedSteps::before` step |

## Purpose

The FPS player's hold (Unity's weapon follow): `interact` picks up the dynamic body looked at, which then follows a point in
front of the eyes through a `BodyDrive` (it lags, collides and weighs on the player); `interact` again drops it, `primary`
throws it, the control axis (wheel) brings it nearer or further.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; registers `step`. **finish** removes it.
- **tick**, for each `Holder` + `PlayerView`:
  1. Presses are edges against `was_interact` / `was_primary`.
  2. A `held` entity that lost `RigidBody`, `BodyDrive` or `Held` is forgotten.
  3. `distance = clamp(distance + control * wheel_step, min_distance, max_distance)`.
  4. Interact pressed: drop when holding, else `pick`. Primary pressed while holding: drop with velocity `forward *
     throw_speed + player velocity`.
- **pick**: ray cast from the eyes along the view for `reach`, ignoring the player's own bodies. The hit must be a dynamic body
  of an entity without `Ungrabbable`, `Held`, `Grabbed` or `BodyDrive`. Emplaces `BodyDrive` (anchor = player, target = where
  it is now, `max_force` / `max_torque` from the Holder) and `Held { by }`; `held_rotation` = its rotation in the view frame;
  collision sub group `held_body` (no collision with the player's body).
- **drop**: removes `BodyDrive` and `Held`, clears its collision group, sets the throw velocity if any.
- **step**: for a valid held body: when the drive's error is over `break_distance` (stuck), drop; else target `forward *
  distance` and rotation `view * held_rotation`. The held body is not given the legs' forces: its weight has to load the
  drive, so what is over `max_force` stays on the ground.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `FixedSteps` | context | RW | ctx |
| `Holder` | component | RW | view |
| `PlayerView` | component | R | view, get |
| `BodyDrive` | component | RW | emplace, get, remove |
| `Held` | component | RW | emplace, remove, all_of |
| `Ungrabbable` | tag | R | any_of |
| `Grabbed` | component | R | any_of |
| `PlayerLegs` | component | R | try_get (group) |
| `RigidBody` | component | R | try_get |
| `PlayerCollision` | context | RW | ctx |
| input components | component | R | try_get |

## Side effects

Collision group of the held body; linear velocity of a thrown body; the `BodyDrive` it emplaces makes `BodyDrives` create a
Jolt constraint.

## Interactions

`BodyDrives` does the physics. `MountSteering`/`Mounting` share the same input; `Holder` is on every FPS player.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.8 (picks up, follows the view, thrown), PLAYER.9 (too heavy stays on the ground). Scenes
`player_fps`, `player_horse`, `player_deer`.
