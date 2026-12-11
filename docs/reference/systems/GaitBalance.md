---
title: "GaitBalance"
kind: system
generated: tools/gen_reference.py
class: "GaitBalanceSys"
scope: "World"
---
# GaitBalance
Places the pelvis: as high as the legs reach (minus a crouch held through the stride) and where the solved pose's centre of mass sits on its target; leans the trunk for the planted hands; computes the support polygon and capture metrics.
| | |
|---|---|
| Kind | system |
| Class | `GaitBalanceSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/gait.h:314`](../../../src/logic/agents/gait.h#L314), [`src/logic/agents/gait.cpp:1126`](../../../src/logic/agents/gait.cpp#L1126) |

## Functionality

Runs once the feet are ready; get-or-emplaces `BalanceState`. The CoM target is GaitState's, pulled `hand_support x grip` toward each planted palm. Enabled hand targets become arm goals; the trunk's extra lean for the hands decays over `trunk_return`.

**Height.** The highest hip position both legs reach (`reach` from each leg target) is the limit; the height is min(limit, nominal - `bias`), where `bias` settles (over `crouch_time`) to what the last step lacked in reach at its worst, re-armed at each landing. Scrambling, the hips are also lifted so no knee folds past its stop (`fold`), no faster than 0.3 m/s and no higher than the reach left through the last step (`lift`, `lift_room`).

**Iterations** (up to `balance_iterations`, tolerance `balance_tolerance`): set the pelvis; lean the trunk (half per spine joint, up to `trunk_reach`) until every hand target is within `hand_reach` of its shoulder (6 passes); solve both legs and the arms on a copy (`solveChain` with the chains' limits and yield); compute the CoM; move the hips horizontally by the CoM error. The RigPose keeps the root position and spine joints chosen here; the legs/arms themselves are solved again by Fabrik. `crouch`, `offset`, `trunk_reach` and the hands' `deficit` are stored; a planted hand still out of reach releases.

**Metrics.** CoM velocity (low-passed over `velocity_smoothing`), extrapolated CoM `xcom = com + v / omega` on the ground, `lead` along the heading; the convex hull of the soles' current and next prints and planted palms (`support`), the CoM's distance outside it, the lateral margin to the stance foot's outer edge, and at a heel strike the capture error between the heel and `xcom - capture_offset`.

## Lifecycle

### `tick`

Writes RigPose root position and spine joints, BalanceState, GaitState::trunk_reach and hand deficits.

## Expected behaviour

- The CoM of the solved pose is within `balance_tolerance` of its target when the iterations converge.
- The hips never rise above what both legs reach.

## Ordering

After `GaitFootIK` and `GaitHandIK` (reads their targets), before `Fabrik` (which solves the limbs from the pelvis placed here). Templates `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [`RigPose`](../components/RigPose.md) | **RW** (readwrite) | get | root position, spine joints (trunk lean) |
| [`GaitCommand`](../components/GaitCommand.md) | **R** (read) | get_or_emplace | (through gaitRig) |
| [`GaitParams`](../components/GaitParams.md) | **R** (read) | get_or_emplace | balance, crouch, hand and trunk parameters |
| [`GaitState`](../components/GaitState.md) | **RW** (readwrite) | get_or_emplace | reads laws, feet, hands; writes `trunk_reach`, hand `deficit` / contact on release |
| [`BalanceState`](../components/BalanceState.md) | **RW** (readwrite) | get_or_emplace | all fields |
| [`IKTarget`](../components/IKTarget.md) | **R** (read) | get | leg and arm goals |
| [`IKChain`](../components/IKChain.md) | **R** (read) | get | joints, pole, limits, yield |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |

## Tests

- GAIT.* tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

