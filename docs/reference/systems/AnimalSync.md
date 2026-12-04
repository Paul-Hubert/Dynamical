# AnimalSync

`AnimalSyncSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

After each physics step, reads the ragdoll's state back from Jolt into the [`AnimalBot`](../components/AnimalBot.md), and moves the drawn shapes with it.

## Behaviour

**tick(h)**: returns when the bot is not built. `syncAnimalBot()`:
1. For every segment, position, rotation, linear and angular velocity from Jolt.
2. Origin velocity = (position - previous position) / h when the history is valid (it is not right after a teleport), else 0; stores the position as previous.
3. `tick++`, `window_ticks++`.

With `draw`: every entity with [`WorldShape`](../components/WorldShape.md) and `Transform` gets the world pose of its shape on its segment; a [`PhysicsPose`](../components/PhysicsPose.md) is emplaced if missing, its previous pose shifted and the current one written (for interpolation by the viewer), and the `Transform` set.

## Parameters
None.

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [WorldShape](../components/WorldShape.md) | read | tick | segment and local pose of a drawn shape |
| [Transform](../components/Transform.md) | write | tick | of the shape entities |
| [PhysicsPose](../components/PhysicsPose.md) | create, readwrite | tick | previous and current pose of the shapes |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | segment states, counters |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | body positions and velocities |

## Side effects
None beyond the above.

## Order and dependencies
Right after `PhysicsStep` in every animal world template; before [AnimalTask](AnimalTask.md), [AnimalTermination](AnimalTermination.md), [AnimalChecks](AnimalChecks.md) and the observe phase, which all read the state it fills.

## Tests
Exercised by every `AA.*` scene test in `tests/unit/animal_agents.cpp`.
