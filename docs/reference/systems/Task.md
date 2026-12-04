# Task

`HumanBotTaskSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Moves the HumanBot walker's target during an episode (Unity's ArcUpdate), so that the policy learns to turn and to change speed.

## Behaviour

Only `tick`, every physics tick. Returns when the walker is not built or is recording. `arc_ticks` counts up; when it reaches `arc_frames_60hz × (1 / dt) / 60` (rounded; 400 frames at 60 Hz by default, `arcFrames` env key), it is reset and:
1. The open eval leg is closed (`view_truncate` only).
2. The target is placed again: on a terrain with routes, 1000 m away along a new direction from `drawDirection` (from the spine's point on the ground); if no direction stays in the slope band, `route_lost` is set (and `Termination` truncates the episode). On flat ground: 20 to 30 m away in a random direction when randomising with `randomTarget`, else 1000 m along -Z.
3. Outside continuous speed mode, the speed is drawn again (one of `speeds` when randomising with `randomSpeed`; unchanged otherwise).
4. A new eval leg opens.

## Parameters

None. From `HumanBot::params`: `arc_frames_60hz`, `randomize`, `random_target`, `random_speed`, `speeds`, `continuous_speed`.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | `arc_ticks`, `target`, `target_speed`, `route_lost`, `legs` |
| [WorldClock](../components/WorldClock.md) | read | tick | `dt` for the arc in ticks |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | target, speed and direction draws |

## Side effects

Random draws; ground field samples along candidate paths on a terrain.

## Order and dependencies

After `BodySync` (it reads the head and spine positions). Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world` (where it returns at once: the rig records).

## Tests

[tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.5 (target on a path in the band), TW.11 (one eval leg per target).
