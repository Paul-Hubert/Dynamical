# GaitBalance

| | |
|---|---|
| Class | `dy::GaitBalanceSys` (`src/logic/agents/gait.h`, `src/logic/agents/gait.cpp`) |
| Registered | `src/logic/agents/gait.cpp` — scope World, needs renderer no |
| Params | none (`GaitParams`: `balance_iterations`, `balance_tolerance`, `crouch_time`, `velocity_smoothing`, `hand_support`, `trunk_reach`, `trunk_return`, `hand_reach`) |
| Runs | world fixed lane, every tick, after `GaitFootIK` and `GaitHandIK` (needs their targets), before `Fabrik` |

## Purpose

Places the pelvis: as high as both legs reach, and horizontally where the centre of mass of the solved pose sits on its
target. Leans the trunk as far as planted hands need. Writes `BalanceState`, which the gait reads on the next tick.

## Behaviour

Returns until the feet are set up. `get_or_emplace<BalanceState>`.
1. Arms: each enabled hand target joins the solve; the centre of mass target moves `hand_support x grip` of the way to
   each held palm. The trunk lean for the hands decays with `trunk_return` when no hand asks.
2. Height: at a heel strike (or standing) the crouch `bias` aims at 1.05 x the worst reach deficit of the last step
   (+2 mm), approached over `crouch_time`, so the hips do not dip at the same moment of every step. `height(hip)` = the
   lowest of the heights at which each hip joint reaches its ankle target (`reach`), and no higher than nominal - bias.
   Scrambling, the hips are lifted (`lift`, at most 0.3 m/s, no higher than the legs reached through the last step) so an
   ankle is no nearer than the knee folds.
3. Up to `balance_iterations` times: the pelvis at that height; with hands, the trunk leans (6 passes) so the shoulders
   come within `hand_reach` of the hand targets, capped at `trunk_reach`; legs and arms solved on a copy (`solveChain`);
   centre of mass of the solved pose; the hip moves by the horizontal error; stops under `balance_tolerance`.
4. Writes `crouch`, `offset` (from GaitBase's hip centre), the lift room, `GaitState::trunk_reach`, each hand's `deficit`;
   a planted palm out of reach whatever the trunk does is released (Releasing).
5. Centre of mass velocity (smoothed over `velocity_smoothing`), ground height under it, extrapolated centre of mass
   (com + v / omega), its lead along the heading; support polygon = convex hull of the soles' current and planned prints
   and the planted palms; distance outside it; lateral margin to the stance foot's outer edge; on a heel strike the
   capture error (heel against xcom - capture offset, corrected for the time since the strike).

The pose written to `RigPose` is the unsolved one with the new root position and spine lean; `Fabrik` then solves the
chains on it.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot`, `HumanBotSpawn` | context, component | R | ensureRig |
| `Rig` | component | RW | ensureRig emplace; model read |
| `RigPose` | component | RW | root position, spine joints |
| `GaitCommand`, `GaitParams` | component | RW | get_or_emplace; read |
| `GaitState` | component | RW | trunk_reach, hand contact / deficit / wait |
| `BalanceState` | component | RW | get_or_emplace; every field |
| `IKTarget` | component | R | get (legs, arms) |
| `IKChain` | component | R | get |
| `GroundField` | context | RW | groundField() |

## Side effects

None outside the registry.

## Interactions

Reads the targets `GaitFootIK` and `GaitHandIK` wrote this tick; `GaitBase`, `GaitFootIK`, `GaitHandIK` use its
`BalanceState` on the next tick; `GaitChecks` reports its errors.

## Tests and scenes

`tests/unit/ik_gait.cpp` (GAIT.1 to GAIT.4: centre of mass inside the support, capture error; GAIT.12 to 14).
