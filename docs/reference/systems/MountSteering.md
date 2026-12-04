# MountSteering

`MountSteeringSys` · [`src/logic/player/mount.cpp`](../../../src/logic/player/mount.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

While a player rides, its walk axis turned by its view is what the animal is asked: the direction is the heading, the length the speed (the walk's, or the run's with the run button). The animal only knows its `AnimalSteer`.

## Behaviour

**tick.** For each entity with `Rider` and `PlayerView` whose `mount` is valid and has `AnimalSteer`, `Mountable` and `Transform`:

1. `move` = the movement axis (`playerInput()`), `amount = min(|move|, 1)`.
2. Under 0.1: `speed = 0`; the heading stays the last one asked and `run` is left as it was.
3. Otherwise, as the legs walk: `direction = move.x x right + move.y x forward` on the view's yaw; `AnimalSteer::yaw = atan2(-direction.x, -direction.z)`; `speed` = (`max(run_speed, walk_speed)` with the run button, else `walk_speed`) x the animal's `scale.y` x `amount`; `run` = the run button.

## Parameters

None. Speeds are the `Mountable`'s (`Mountables` sets them).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Rider](../components/Rider.md) | read | tick | `mount` |
| [PlayerView](../components/PlayerView.md) | read | tick | yaw |
| [AnimalSteer](../components/AnimalSteer.md) | write | tick | yaw, speed, run |
| [Mountable](../components/Mountable.md) | read | tick | walk and run speeds |
| [Transform](../components/Transform.md) | read | tick | the animal's scale |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | tick | movement axis, run button |

## Context variables

None.

## Side effects

None.

## Order and dependencies

- After the input systems, `LookTurn` and `Mounting`; before `SteeredWalk` (kinematic animals) or with `AnimalBotSteer` reading it (the physical deer).
- Scenes: `player_horse`, `player_deer`.

## Tests

`MOUNT.3` in `tests/unit/mount.cpp`: the walk axis along the view steers the animal, run asks for its run, the rider stays on the saddle.
