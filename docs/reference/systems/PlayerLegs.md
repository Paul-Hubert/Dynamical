# PlayerLegs

`PlayerLegsSys` · [`src/logic/player/player_body.cpp`](../../../src/logic/player/player_body.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Unity's `GenericPlayer`: a player's body is a capsule at its eyes that floats at `height` over the ground. At the physics rate a stand force asks for a vertical speed toward that height, a walk force asks for a horizontal speed along the view, and a jump adds an upward one. Once a frame it asks for the terrain colliders under each player.

## Behaviour

**preinit.** Keeps the `PhysicsWorld` and adds its step to `FixedSteps::before`.

**tick (once a frame).** For each entity with `PlayerLegs` and `Transform`, adds a box to the `TerrainNeeds` context variable (emplaced if missing): from `position - (1.5, height + reach + 1.5, 1.5)` to `position + (1.5, 0, 1.5)`. `TerrainColliders` then meshes the ground under the legs, which have no body of their own.

**fixed step (before each Jolt step, `h` = step length).** For each entity with `PlayerLegs`, `PlayerView` and `RigidBody`:

1. Reads the input (`playerInput()`): movement axis, jump button. When jump is up, `jump_locked` is cleared.
2. Skips players whose body is not created yet. The first time, gives the player a collision group (`PlayerCollision::next_group++`) and puts its body in sub group `body`. This group is what `Grab`, `Hold`, `VRHands` and `Mounting` use to recognise the player's bodies.
3. Resets `applied_force`, `standing`, `walking`, `ground`, `ground_velocity`. When `limp` (riding), stops here.
4. Activates the body. Reads mass, eye position and velocity. `height = max(PlayerLegs::height, 0.3)`.
5. **Stand.** Casts a ray from the eyes straight down, `height + reach` long, ignoring sensors and every body of the player's group (its hands, what it holds). On a hit: `standing`, `ground_distance`, `ground` (the entity, through `bodyEntity`), and `ground_velocity` (the point velocity of a non-static ground). Force = `min(stand_force x (stand_speed x 2 x min(0.5, height - ground_distance) + ground_velocity.y - velocity.y), leg_force)`; when finite and positive, `(0, force x mass / 10, 0)` is added.
6. **Walk.** `axe = move.x x right + move.y x forward` on the view's yaw, clamped to length 1. The velocity relative to the ground has its component against `axe` removed (a player going faster the other way is not braked by asking). Force = `walk_force x (axe x speed - relative)` with `speed` = `sprint_speed` when the run button is held, else `walk_speed`; times `air_walk` off the ground. The horizontal part x mass / 10 is added: with no input it brakes the body to the ground's speed. `walking = standing && |axe|^2 > 0.001`.
7. **Jump.** When standing, jump held and not `jump_locked`: force = `min(jump_force x (jump_speed + ground_velocity.y - velocity.y), leg_force)`, `(0, force x mass / 10, 0)` added. Holding jump keeps pushing while the ray still finds ground.
8. All forces added this step are summed in `applied_force`; `VRHands` gives the hands their share.

**finish.** Removes its step from `FixedSteps`.

## Parameters

None. Per player, on `PlayerLegs`: `height` 1.8, `leg_force` 1000, `stand_force` 1000, `stand_speed` 0.5, `jump_force` 500, `jump_speed` 5, `walk_force` 500, `walk_speed` 2, `sprint_speed` 4, `air_walk` 0, `reach` 0.2.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [PlayerLegs](../components/PlayerLegs.md) | readwrite | fixed | settings, `limp`, `jump_locked`; writes the ground state, `applied_force`, `group` |
| [PlayerView](../components/PlayerView.md) | read | fixed | walk heading |
| [RigidBody](../components/RigidBody.md) | read | fixed | the body id; the ground's entity |
| [Transform](../components/Transform.md) | read | tick | the box asked of `TerrainNeeds` |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | fixed | movement, jump, run, through `playerInput()` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies, narrow phase query |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | registers / removes its step |
| [TerrainNeeds](../components/TerrainNeeds.md) | create, readwrite | tick | boxes needing terrain colliders |
| [PlayerCollision](../components/PlayerCollision.md) | create, readwrite | fixed | emplaced on first use; gives out groups |

## Side effects

- Sets the collision group of each player's body once.
- One ray cast per player per step.
- Adds forces to the players' Jolt bodies and activates them.

## Order and dependencies

- Its fixed step runs in the order of `preinit`, i.e. the scene list: after `Mounting` (which sets `limp` and `jump_locked` in tick), before `RiderSeat`, `VRHands` (reads `applied_force` of the same step), `Grab`, `Hold`, `BodyDrives`.
- Before `RigidBody`, `TerrainColliders`, `Physics` in the scene: `TerrainColliders` reads the `TerrainNeeds` boxes the same frame; `Physics` runs the steps.
- After `LookTurn` / `VRBody` (view and height).
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Tests

`PLAYER.1` (stands at its height, a little under where stand force meets weight), `PLAYER.2` (walk and sprint speeds along the view, stop on release), `PLAYER.3` (jump and land) in `tests/unit/player.cpp`; `MOUNT.2` (a jump away from an animal is a jump), `MOUNT.4`, `MOUNT.5` (back on its legs) in `tests/unit/mount.cpp`.
