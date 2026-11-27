# LookTurn

| | |
|---|---|
| Class | `dy::LookTurnSys` (`src/logic/player/player_systems.h`, `src/logic/player/player_body.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after the input device systems (`MouseKeyboardInput`, `ControllersInput`), before `PlayerLegs`, `Hold`, `MountSteering` (they read `PlayerView`) |

## Purpose

Unity's LookTurn: the view axis of the player's input turns its `PlayerView`.

## Behaviour

For every entity with `LookTurn` and `PlayerView`:

1. `input = playerInput(reg, entity)`: the `ScriptedInput` if any, else the active device (`MouseKeyboardInput`,
   `ControllersInput`, `VRPlayerInput`) with the latest `last_action`, else a null input.
2. `turn = getViewAxis()` when `viewIsDelta()` (a mouse: radians this frame), else `getViewAxis() * stick_speed * dt`.
3. `yaw -= turn.x`; `pitch = clamp(pitch + turn.y, -1.55, 1.55)`.

VR players have no `LookTurn`: `VRBody` turns them.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `LookTurn` | component | R | view |
| `PlayerView` | component | RW | view |
| `ScriptedInput`, `MouseKeyboardInput`, `ControllersInput`, `VRPlayerInput` | component | R | try_get (`playerInput`) |

## Side effects

None.

## Interactions

Feeds `PlayerLegs` (walk heading), `Hold` (pick ray, hold point), `MountSteering` (riding heading), `PlayerViewpoint`.

## Tests and scenes

`tests/unit/player.cpp` (PLAYER.2, PLAYER.8), `tests/unit/mount.cpp` (MOUNT.1 to MOUNT.5). Scenes `player_fps`,
`player_horse`, `player_deer`.
