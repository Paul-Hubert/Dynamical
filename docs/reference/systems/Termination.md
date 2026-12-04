# Termination

`TerminationSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Decides when a HumanBot episode ends: killed by a fall, or truncated by a limit. A kill parks the world until the decision window ends (docs/physical-agents/simulation.md, parking).

## Behaviour

Only `tick`, every physics tick. Returns when the walker is not built.
1. `dying` = `currentHeight() < dying_height_factor × est0` (head over the lower foot; each measured over the ground under it when there is a ground field).
2. Recording: `truncated` once `tick >= recording_ticks`; nothing else.
3. Otherwise, when dying and `die_on_fall`: `dying_ticks` counts up; past `max_dying_frames` (0 by default: killed on the first dying tick) the walker is `killed`, the eval leg closes as a fall, `Parked` is set true, and it returns. When not dying and `reset_on_alive`, `dying_ticks` goes back to 0.
4. `truncated` when `tick >=` the episode length (`max_frames_60hz` scaled to the clock; unlimited in view mode without `view_truncate`) or when `route_lost`. A truncation closes the eval leg.

While parked, the fixed lane runs only the Observe phase systems; `Episode` reports the end and `Rewards` starts the next episode one window later.

## Parameters

None. From `HumanBot::params`: `dying_height_factor` (0.7), `die_on_fall` (true), `max_dying_frames` (0), `reset_on_alive` (true), `max_frames_60hz` (2000).

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | `dying`, `dying_ticks`, `killed`, `truncated`, `legs` |
| [WorldClock](../components/WorldClock.md) | read | tick | `dt` for the episode length |
| [Parked](../components/Parked.md) | write | tick | set true on a kill |

## Side effects

Ground field look-ups for the height on a terrain.

## Order and dependencies

After `BodySync` and `Task`, before the Observe phase (`Rewards`, `Observation`, `Episode`). Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world`.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) S4.3 (kills and resets); [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.4, TW.6, TW.7 (height and kills on a terrain); [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S8.4.
