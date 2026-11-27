# AnimalObservation

| | |
|---|---|
| Class | `dy::AnimalObservationSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `@observe`, after `AnimalRewards` (which rates against the snapshot this replaces), before `AnimalEpisode` |

## Purpose

The observation of the physical animal for the next decision: two stacked frames of `7 + 9 x segments` values, and
with orders the order sensor.

## Behaviour

- **tick**: nothing when the bot is not built.
  1. Snapshot for the next window: trunk position, command direction and speed, mode, head offsets.
  2. With orders and a sensor: `observeOrder` writes the head yaw over its limit (1 rad), pitch over 1.1 rad, and the
     mode one-hot into `sensors[0]` (`nogail_order`).
  3. Recording: `recordable` once the warm-up is over and no restart is pending; the first recorded decision of a walk
     starts on an empty stack; `recorded++`.
  4. `observeAnimal`: header, in the trunk's heading frame and in walk speeds: the command's forward and side speed,
     its turn times the body length, the difference between command and trunk velocity (forward, side), the height
     error `1 - trunk height / standing height` (clamped to [-1, 1]), the soft depth in heights; then per segment its
     forward axis (-z), up axis (+y) and origin velocity, in the heading frame. Non finite values become 0.
  5. `AgentIO::observation` = previous frame, then the current one; the current one is kept as previous.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get: snapshot, previous_frame, recorded |
| `AgentIO` | context | W | observation, sensors[0], recordable |

## Side effects

None.

## Interactions

Its observation is sent by the host after the observe phase; `AnimalChecks` computes the same frame for its jump
checks.

## Tests and scenes

`AA.3` (layout), `AA.9` (soft depth in the observation) in `tests/unit/animal_agents.cpp`.
