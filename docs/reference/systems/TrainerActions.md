# TrainerActions

| | |
|---|---|
| Class | `dy::TrainerActionsSys` (`src/logic/agents/sphere_roller.h`, `src/logic/agents/sphere_roller.cpp`) |
| Registered | `src/logic/agents/sphere_roller.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `TrainerActions@act` (first tick of each window), before the systems that read the action |

## Purpose

The action slot of training templates (`humanbot_world`, `sphere_world`, `pursuit_world`, ...). The training host writes
`AgentIO::action` (and `discrete`) itself between windows, so the system does nothing. Viewer and eval scenes replace the
slot with a system that writes actions (`Policy`, `Policies`, `SphereHeuristic`).

## Behaviour

`tick` is empty.

## Components and context variables

None.

## Side effects

None.

## Interactions

A placeholder: keeps the fixed lane identical between training and the scenes that put a policy in its place.

## Tests and scenes

Present in every training template; `tests/protocol/*` run them.
