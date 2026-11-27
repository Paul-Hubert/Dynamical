# SandboxHeuristic

| | |
|---|---|
| Class | `dy::SandboxHeuristicSys` (`src/logic/sandbox/sandbox.h`, `src/logic/sandbox/sandbox.cpp`) |
| Registered | `src/logic/sandbox/sandbox.cpp` (`registerSandbox`) — scope World, needs renderer no |
| Params | none |
| Runs | meant for the world fixed lane `@act`, after `SandboxObserve` asked and before `Sandbox` reads the actions |

## Purpose

Answers every mind that asked for a decision with the scripted mind `sandboxHeuristic`, for scenes without a policy for the
minds. No shipped scene lists it: the scenes use the `Sandbox` param `heuristic`, which does the same inside `Sandbox`'s
window start.

## Behaviour

For each `SandboxMind` + `AgentIO` that is `requested` and not `done`, with a valid animal: `sandboxHeuristic(species, io)`,
then `requested = false` and the stats cleared (so the host does not also send it).

`sandboxHeuristic` reads only the observation: deer flee a predator within 35 % of their sight, feed when energy < 0.85 and
grass under the muzzle is over 0.12 m, else go to the tallest grass of the 16 samples or to the middle; wolves under 0.9
energy feed on a carcass within 1.2 m or go to it, else chase the nearest prey (Attack within 2.5 m, head toward it), else
wander. Fed adults look for a mate of the other sex and enter Mate mode near it; otherwise Rest.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Sandbox` | context | R | ctx |
| `SandboxMind` | component | R | view |
| `SandboxAnimal` | component | R | try_get |
| `AgentIO` | component | RW | view |

## Side effects

None.

## Interactions

Must not run in a world whose minds the trainer answers: it clears `requested`, so `WorldsEnvironment` never sees them.

## Tests and scenes

The function is covered by SANDBOX.9 (`tests/unit/sandbox.cpp`, through the `heuristic` param); the system itself by no test
or scene.
