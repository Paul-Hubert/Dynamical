---
title: "PursuitDot"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/pursuit.h:44"
registered_as: ""
---
# PursuitDot

A chaser or runner of the pursuit fixture, next to its AgentIO component.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/pursuit.h:44`](../../../src/logic/agents/pursuit.h#L44) |

## Description

A point on the pursuit field (x, z), with its held action and episode bookkeeping. Headings are yaws about +y; 0 looks down -z, positive to the left; `forward()` = (-sin yaw, -cos yaw), `left()` = (-cos yaw, sin yaw) in (x, z).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `chaser` | `bool` | false | a chaser (behaviour `Chaser`) or a runner (`Runner`) |
| `position` | `glm::vec2` | 0 | x, z in metres, within [-field, field] |
| `velocity` | `glm::vec2` | 0 | m/s, the last tick's displacement over dt |
| `yaw` | `float` | 0 | rad, [0, 2 pi) |
| `stamina` | `float` | 1 | 0..1, drains while sprinting |
| `speed` | `float` | 0 | held speed action mapped to 0..1 |
| `turn` | `float` | 0 | held turn action, -1..1 |
| `sprint` | `bool` | false | held discrete choice 1 |
| `phase` | `int` | 0 | a runner decides on windows where (window + phase) % runner_every == 0 |
| `decisions` | `int` | 0 | decisions in this episode |
| `reward` | `double` | 0 | accumulated since the last decision (catches) |
| `nearest` | `float` | -1 | a chaser: distance to the nearest runner at its last decision, < 0 none |
| `catches` | `int` | 0 | a chaser's catches since its last decision |
| `fresh` | `bool` | true | no observation of this episode went out yet |
| `caught` | `bool` | false | a runner that was caught: stops moving, ends at its next observation |
| `ended` | `bool` | false | its terminal step went out: leaves (runner) or starts again (chaser) at the next window |

## Lifecycle

Created with its AgentIO by `spawn` (Pursuit init, a runner's replacement, a RESET); a runner's entity is destroyed at the window after its terminal step; all are destroyed and recreated on a RESET.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [Pursuit](../systems/Pursuit.md), [PursuitObserve](../systems/PursuitObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Pursuit](../systems/Pursuit.md) | system | World | **RW** | view, get, emplace, destroy_entity, create_entity | position, yaw, velocity, stamina, held action, rewards, catches, caught / ended flags; created by `spawn`, destroyed with an ended runner |
| [PursuitObserve](../systems/PursuitObserve.md) | system | World | **RW** | view, get, create_entity, emplace, destroy_entity | decisions, reward, catches, nearest, fresh, ended; populate on reset destroys and recreates dots |

## Side effects of those systems

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [PursuitObserve](../systems/PursuitObserve.md)

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

