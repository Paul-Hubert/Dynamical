# AnimalSoftGround

`AnimalSoftGroundSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Soft ground (mud, snow, sand) for the physical animal. The hard ground lies `soft_depth` under the surface; a body inside the layer is held by a drag on its velocity, full sideways, a part upwards and none downwards, so a foot sinks freely and is cheapest to pull straight up.

## Behaviour

**tick(h)**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built, is kinematic, or the episode's `soft_depth` is 0. For each segment: depth = `soft_depth` - (lowest point of its shapes over the hard ground); skipped when <= 0. Force `softGroundForce(params, mass of the segment, walk_speed, depth / soft_depth, linear velocity, h)`: `k = soft_resistance x m g x inside / walk_speed`; force = `-k v` on x and z, `-k x soft_lift x v.y` when moving up, 0 when moving down; on each axis never more than stops the body within the step. Added to the Jolt body.

## Parameters
None (`soft_resistance`, `soft_lift` from the params file and `AgentEnvParams`; `soft_depth` per episode from the ranges or the spawn).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | read | tick | soft depth, segment states, params, body |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | `AddForce` on the segment bodies |

## Side effects
- Adds forces to Jolt bodies every tick.

## Order and dependencies
Before `PhysicsStep`, after [AnimalDrive](AnimalDrive.md). Only template `animal_world` lists it (scenes `animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer`).

## Tests
`AA.9` (soft depth in the observation, the animal stands in it, the layer drags more sideways than upwards and nothing downwards) in `tests/unit/animal_agents.cpp`.
