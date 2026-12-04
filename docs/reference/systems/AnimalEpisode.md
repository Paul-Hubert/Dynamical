# AnimalEpisode

`AnimalEpisodeSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Observe phase: tells the trainer whether the episode is over, closes its summary and asks for a reset.

## Behaviour

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built.
1. First observe of an episode (`fresh`): clears `fresh`, `done = truncated = false`, returns.
2. A recording ends its walk once `recorded >= recording_decisions` (truncated).
3. `io.done = killed or truncated`; `io.truncated = truncated and not killed`.
4. When done: the episode summary gets ticks, fell, cause, segment, and the mean heading error per decision; with `view_truncate` it is pushed to `episodes` (eval). `pending_reset = true` ([AnimalRewards](AnimalRewards.md) resets at the next observe) and the world is parked.

## Parameters
None (`recording_decisions` from the `AnimalSpawn`).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | fresh, truncated, episode, episodes, pending_reset |
| [AgentIO](../components/AgentIO.md) | create, write | tick | done, truncated |
| [Parked](../components/Parked.md) | write | tick | parks the world at the end of an episode |

## Side effects
None beyond the above.

## Order and dependencies
Last of the `@observe` systems, after [AnimalRewards](AnimalRewards.md) and [AnimalObservation](AnimalObservation.md). All five animal world templates. `src/train/animal_host.cpp` reads `episodes` for eval summaries.

## Tests
`AA.4`, `AA.5`, `AA.6` in `tests/unit/animal_agents.cpp`.
