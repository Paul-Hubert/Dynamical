---
title: "SandboxHeuristic"
kind: system
generated: tools/gen_reference.py
class: "SandboxHeuristicSys"
scope: "World"
---
# SandboxHeuristic
Act phase: the scripted mind `sandboxHeuristic` answers every mind agent that asked for a decision.
| | |
|---|---|
| Kind | system |
| Class | `SandboxHeuristicSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/sandbox/sandbox.h:265`](../../../src/logic/sandbox/sandbox.h#L265), [`src/logic/sandbox/sandbox.cpp:1410`](../../../src/logic/sandbox/sandbox.cpp#L1410) |

## Functionality

For every entity with `SandboxMind` and `AgentIO` that has `requested` and is not `done`, writes the action of `sandboxHeuristic` (sandbox.cpp:606) from its observation alone, then clears `requested` and the stats (as the host would). The scripted minds: deer flee a predator seen within 35% of their sight, graze when hungry (energy < 0.85) where there is grass over 12 cm, otherwise walk to the tallest grass around or to the arena's middle; wolves when hungry (< 0.9) go to and feed on a seen carcass, else chase a seen prey and switch to Attack within 2.5 m; a fed adult (not pregnant) looks for a seen adult of the other sex and goes to Mate mode close to it; otherwise Rest.

No scene lists it: scenes use the `heuristic` param of `Sandbox` instead, which does the same at the window start for the minds nothing answered (so it can sit behind `Policies`). Kept for tests and custom scenes.

## Lifecycle

### `tick`

Answers the minds that asked.

## Expected behaviour

- Never answers a done mind; leaves the walkers alone.

## Ordering

Act phase, before `Sandbox` turns the minds' actions into orders.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SandboxMind`](../components/SandboxMind.md) | **R** (read) | view | the mind's animal |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | view | observation in; action, discrete out; requested and stats cleared |
| [`SandboxAnimal`](../components/SandboxAnimal.md) | **R** (read) | try_get | species of the mind's animal |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sandbox`](../components/Sandbox.md) | **R** (read) | get | species life params |

## Side effects

_None._

## Tests

- SANDBOX.* tests/unit/sandbox.cpp
- LIFE.* tests/unit/sandbox.cpp
- EXPR.* tests/unit/sandbox.cpp

## See also

- [docs/action-agents.md](../../../docs/action-agents.md)

