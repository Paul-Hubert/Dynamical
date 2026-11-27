# SphereObserve

| | |
|---|---|
| Class | `dy::SphereObserveSys` (`src/logic/agents/sphere_roller.h`, `src/logic/agents/sphere_roller.cpp`) |
| Registered | `src/logic/agents/sphere_roller.cpp` — scope World, needs renderer no |
| Params | none (`SphereAgent`) |
| Runs | world fixed lane, `SphereObserve@observe` (last tick of each window), after `SphereTask` |

## Purpose

The sphere roller's Observe phase: the window's reward and end of episode, then the observation of the live target, which
becomes the decision target of the next window.

## Behaviour

1. Trainer RESET (`AgentIO::reset_requested`): cleared, `resetSphereEpisode` (see `SphereControl`), and with `stagger` the
   decision counter starts at a random point of the episode, so worlds do not all end (and rebuild their ground) together.
2. Otherwise, unless a reset is pending: reward = mean per-tick reward of the window; stat `Sphere/Speed error`;
   `decisions++`; unless steered, `max_decisions` ends the episode. Every end is a truncation (the policy sees neither the
   clock nor its position): `done = truncated = ended`; at the end stat `Sphere/Out of bounds`, `pending_reset = true`, the
   world un-parked. Window sums cleared.
3. Observation (16 floats, every vector in the goal frame of the live target): ground normal below, `probe_distance` ahead
   along the horizontal velocity, and ahead along the target direction (zero where there is no ground: off the field);
   velocity; angular velocity; target speed.
4. `decision_target` = live target velocity, `decision_heading` = live heading, `has_decision = !ended`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentIO` | context | RW | reset_requested, reward, stats, done, truncated, observation |
| `SphereAgent` | component | RW | view, get |
| `Transform` | component | RW | read; written on RESET |
| `RigidBody` | component | R | body id, half_extent |
| `PhysicsPose` | component | W | on RESET |
| `PhysicsWorld` | context | RW | velocities, groundBelow probes; teleport on RESET |
| `WorldRng` | context | RW | stagger and RESET draws |
| `WorldInfo`, `WorldClock` | context | R | on RESET |
| `TerrainColliders` | context | RW | on RESET (require) |
| `Parked` | context | W | un-parked |

## Side effects

Ground ray probes in Jolt; on RESET, as `resetSphereEpisode`.

## Interactions

`SphereControl` performs the pending reset at the start of the next window and converts the next action in the frame of
this observation.

## Tests and scenes

`tests/unit/sphere_roller.cpp` (SR.5 observations, SR.7 episode ends, SR.12 RESET stagger), `tests/protocol/sphere_env.cpp`.
