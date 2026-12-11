---
title: "DeVitaStepStat"
kind: system
generated: tools/gen_reference.py
class: "DeVitaStepStatSys"
scope: "World"
---
# DeVitaStepStat
DeVita's protocol: per stance of each foot, sagittal positive and negative work of its hip, knee and ankle; counts steps and sums accepted stances for the episode's negative/positive work ratio.
| | |
|---|---|
| Kind | system |
| Class | `DeVitaStepStatSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:386`](../../../src/logic/agents/humanbot.h#L386), [`src/logic/agents/humanbot_energy.cpp:136`](../../../src/logic/agents/humanbot_energy.cpp#L136), [`src/logic/agents/humanbot.h:105`](../../../src/logic/agents/humanbot.h#L105) |

## Functionality

Runs for a built dynamic bot with valid Energy books, when the energy reward is on (`energy_weight > 0`) or in eval (`view_truncate`). A foot is loaded when the vertical contact impulse on its segment / dt is >= 5% of the body weight. The sagittal axis is the medio-lateral axis `up x forward` (forward = horizontal direction to the target); each joint's sagittal work this tick is `(torque . ml)(omega . ml) dt`, split by sign and summed over the limb's three joints.

`StanceWindow::step` (humanbot.h:105) runs a 3-tick debounce: a stance opens at the first loaded tick of a debounced run and closes at the last; it is dropped if longer than 2 s. A closed stance of >= 0.15 s counts as a step (`devita.strikes`, used by eval legs) and, if it started after `stats_settle_seconds`, adds its work to `sum_pos`, `sum_neg` and `stances`. The ratio and per-stance means are published as stats by the next reset.

## Lifecycle

### `tick`

Updates `HumanBot::devita`.

## Expected behaviour

- Stances shorter than 0.15 s or starting before the settle time are not counted.
- No effect without energy reward unless in eval.

## Ordering

After `Energy` (reads `books.contact_impulse` and `books.joints`) and `Termination`; before `Rewards@observe`. Templates `humanbot_world`, `humanbot_terrain_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | writes `devita` (DeVitaBooks); reads books, state, target, params, joint indices |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## See also

- [docs/physical-agents/energy-formulas.md](../../../docs/physical-agents/energy-formulas.md)

