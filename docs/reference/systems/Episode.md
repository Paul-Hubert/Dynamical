# Episode

`EpisodeSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Last of the HumanBot walker's Observe phase systems: tells the host whether the observation just written ends the episode.

## Behaviour

Only `tick`, as `Episode@observe`. Returns when the walker is not built.
- On the first observation of an episode (`fresh`): `fresh = false`, `AgentIO::done` and `truncated` false.
- Otherwise `done` = killed or truncated, `truncated` = truncated and not killed. When done, `pending_reset = true` and `Parked` is set true: the world waits, and `Rewards` resets it at the next Observe phase.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | reads `killed`, `truncated`; writes `fresh`, `pending_reset` |
| [AgentIO](../components/AgentIO.md) | write | tick | `done`, `truncated` |
| [Parked](../components/Parked.md) | write | tick | set true when done |

## Side effects

None.

## Order and dependencies

After `Termination` (flags) and `Rewards@observe`, `Observation@observe`. Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world`.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) S4.3 (kills, resets, ids stable); [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.6.
