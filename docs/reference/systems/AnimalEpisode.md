# AnimalEpisode

| | |
|---|---|
| Class | `dy::AnimalEpisodeSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (the spawn's `recording_decisions`, 300) |
| Runs | world fixed lane, `@observe`, last of the observe systems |

## Purpose

Tells the trainer whether the episode is over and prepares the next one.

## Behaviour

- **tick**: nothing when the bot is not built.
  1. Right after a reset (`fresh`): `done` and `truncated` false, `fresh` cleared, return.
  2. A recording truncates the walk once `recorded >= recording_decisions`.
  3. `AgentIO::done = killed || truncated`, `truncated = truncated && !killed`.
  4. When done: the episode summary (ticks, fell, cause, segment, mean heading error per decision) is closed, pushed to
     `episodes` when `view_truncate` (eval), `pending_reset` is set (the next `AnimalRewards` resets) and the world is
     parked.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get |
| `AgentIO` | context | W | done, truncated |
| `Parked` | context | W | ctx find: true at the end |

## Side effects

None.

## Interactions

After `AnimalRewards` and `AnimalObservation`; the reset itself happens in the next observe phase's `AnimalRewards`.
`src/train/animal_host.cpp` reads `episodes` in eval.

## Tests and scenes

`AA.4`, `AA.5`, `AA.6` (`tests/unit/animal_agents.cpp`).
