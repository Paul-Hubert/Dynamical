# SandboxHeuristic

`SandboxHeuristicSys` · [`src/logic/sandbox/sandbox.cpp`](../../../src/logic/sandbox/sandbox.cpp) · scope World · renderer no · folder [src/logic/sandbox](../folders/src/logic/sandbox/README.md)

An Act-phase system that answers the sandbox's minds with the scripted mind. It is meant for scenes with no policy for the minds. No scene in `resources/scenes` lists it: the sandbox scenes use the `Sandbox` system's `heuristic` param instead, which does the same work inside [Sandbox](Sandbox.md) after births and arrivals, so the newborns' minds are answered on the window they appear.

## Behaviour

For every entity with [SandboxMind](../components/SandboxMind.md) and [AgentIO](../components/AgentIO.md) that has `requested` set and is not `done`, and whose animal still has a [SandboxAnimal](../components/SandboxAnimal.md), it calls `sandboxHeuristic(species, io)`, then clears `requested` and `stats`.

`sandboxHeuristic` reads only the mind's observation:
- It starts from Move mode with zero actions.
- **Grazers** (not `predator`):
  - Flee a seen predator closer than 35% of sight at full speed.
  - Under 0.85 energy: feed (Feed mode, speed -1, head down) when there is more than 12 cm of grass under the muzzle. Otherwise walk at 0.45 toward the tallest of the 16 grass samples over 10 cm, or toward the centre of the arena when there is none.
- **Predators**, under 0.9 energy:
  - Feed on a seen carcass within 1.2 m, turning the head toward it, or walk to it at 0.6.
  - Otherwise chase a seen prey at full speed with the head on it, switching to Attack within 2.5 m.
  - Otherwise wander (turn 0.3, speed 0.5).
- **Fed:** an adult that is not pregnant, with more than `mate_energy + 0.1`, goes to the nearest seen animal of its species of the other sex. It switches to Mate within `0.8 x 1.5 x mate_reach` m. Otherwise the animal rests.
- Turning: the turn action is `1.5 x angle`. A turn sharper than 1 rad caps the speed at 0.4.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SandboxMind](../components/SandboxMind.md) | read | tick | The mind's animal |
| [AgentIO](../components/AgentIO.md) | readwrite | tick | Observation and `Interests` read; action, discrete written; `requested`, `stats` cleared |
| [SandboxAnimal](../components/SandboxAnimal.md) | read | tick | Species |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Sandbox](../components/Sandbox.md) | read | tick | Species life parameters |

## Side effects

None. No randomness.

## Order and dependencies

It should be listed as `SandboxHeuristic@act` before `Sandbox` (in the place of `TrainerActions@act`), so the actions it writes are turned into orders on the same tick. It needs the [Sandbox](Sandbox.md) context variable.

## Tests

The function `sandboxHeuristic` is exercised through the `heuristic` param in `SANDBOX.9` ([tests/unit/sandbox.cpp](../../../tests/unit/sandbox.cpp)). No test lists the system itself.
