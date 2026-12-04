# AnimalObservation

`AnimalObservationSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Observe phase: writes the walker's observation for the next decision, and fixes the command and order that the next window is rated against.

## Behaviour

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built.
1. Snapshot for the next window: trunk position, command direction and speed, mode, head offsets.
2. With orders and a sensor: `observeOrder()` writes `sensors[0]` (`nogail_order`): head yaw / 1 rad, head pitch / 1.1 rad, and the mode as a one-hot of 5.
3. Recording: `io.recordable` = warm-up over and no restart pending. The first recordable decision of a walk clears the previous frame (a recorded walk starts on an empty stack); each recordable decision counts `recorded`.
4. `observeAnimal()`: header of 7 (command in the trunk's heading frame in walk speeds, the difference between command and trunk velocity, turn x length, `1 - trunk height / standing height` clamped, soft depth in heights), then per segment 9 values (forward axis, up axis, origin velocity in walk speeds, all in the trunk's heading frame). Non-finite values become 0. `io.observation` = previous frame then current frame; the current frame becomes the previous.

## Parameters
None.

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | snapshot, previous_frame, recorded |
| [AgentIO](../components/AgentIO.md) | create, readwrite | tick | observation, order sensor, recordable |

## Side effects
None.

## Order and dependencies
`@observe`, after [AnimalRewards](AnimalRewards.md) (which uses the old snapshot) and before [AnimalEpisode](AnimalEpisode.md). All five animal world templates.

## Tests
`AA.3` (layout: header, nine values a body, stacked twice), `AA.9` (soft depth in the observation) in `tests/unit/animal_agents.cpp`.
