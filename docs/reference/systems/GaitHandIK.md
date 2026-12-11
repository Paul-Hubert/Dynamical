---
title: "GaitHandIK"
kind: system
generated: tools/gen_reference.py
class: "GaitHandIKSys"
scope: "World"
---
# GaitHandIK
Scrambling (`GaitParams::scramble`): a hand within reach of the ground takes a hold, palm flat, keeps it while the arm reaches, then moves on; owns the arms' IKChain and IKTarget entities.
| | |
|---|---|
| Kind | system |
| Class | `GaitHandIKSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/gait.h:305`](../../../src/logic/agents/gait.h#L305), [`src/logic/agents/gait.cpp:856`](../../../src/logic/agents/gait.cpp#L856), [`src/logic/agents/gait.cpp:202`](../../../src/logic/agents/gait.cpp#L202) |

## Functionality

Does nothing until GaitBase has started, nor while `scramble` is off and the hands were never set up. **Setup**: hand geometries (`handGeometry`: the hand box as a palm, shoulder/elbow/wrist joints, arm reach), one `IKChain` ('left arm' / 'right arm', pole_rest from the geometry) and one disabled `IKTarget` (owner 'GaitHandIK') per arm.

The pose is taken where GaitBase left it, moved by the last BalanceState offset. `elbowPole` tries 12 poles around the shoulder-wrist line and keeps the one with the least limit excess (biased toward a relaxed elbow and the previous pole). `findHold` searches a 6 x 3 grid ahead of / beside the shoulder for a ground point where a palm print (`fitFootprint`, no steeper than `hand_max_tilt`) is within `hand_plant_reach` of the arm, facing the shoulder; it prefers the furthest ahead when moving, then turns the fingers to reduce the arm's limit excess.

State machine per hand (`HandContact`): **Free/Releasing** -> Reaching when a hold is found (and `wait` elapsed). **Planted** -> holds; when out of reach (`deficit` from GaitBalance > 5 mm, or wrist beyond reach + 0.3 m) it reaches for another hold or releases (a hold that lasted < 0.25 s sets `wait` 0.6 s); while moving, after `hand_hold` s, a hand that is `hand_behind` behind its shoulder or `hand_over` outside its limits moves to a better hold ahead, one hand at a time. **Reaching**: a hold gone out of reach is replaced or released; otherwise the hand moves over `hand_time` s with `hand_lift`, then plants (`planted_now`). **Releasing**: back to the free swing over `hand_time`. `grip` eases to 1 when planted.

The target is enabled unless Free; position = wrist anchor, rotation = hand rotation, pole = the best elbow pole, turned at most at an arm's rate. Chain `yield` = `yield_limits`.

## Lifecycle

### `tick`

Creates the arm chains/targets once; updates HandState and the arm IKTargets.

## Expected behaviour

- No effect and no entities when `scramble` is false.
- At most one hand moves to a new hold at a time while walking.

## Ordering

After `GaitFootIK`, before `GaitBalance` (which leans the trunk for the planted hands and may release them). Template `ik_world` only (scene variable `scramble`): ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [`RigPose`](../components/RigPose.md) | **R** (read) | get | copied for forward kinematics and trial solves |
| [`GaitCommand`](../components/GaitCommand.md) | **R** (read) | get_or_emplace |  |
| [`GaitParams`](../components/GaitParams.md) | **R** (read) | get_or_emplace | scramble and hand_* parameters |
| [`GaitState`](../components/GaitState.md) | **RW** (readwrite) | get_or_emplace | `hand[]` (HandState), `hands_ready` |
| [`BalanceState`](../components/BalanceState.md) | **R** (read) | try_get | last pelvis offset |
| [`IKChain`](../components/IKChain.md) | **RW** (readwrite) | create_entity, emplace, get | arm chains; `yield` set |
| [`IKTarget`](../components/IKTarget.md) | **W** (write) | create_entity, emplace, get | arm targets |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |

## Side effects

- Creates 2 chain and 2 target entities on first use.
- Throws AssetError when the body has no Arm/ForeArm/Hand joints or a hand without a box.

## Scenes

| Scene | Lane |
|---|---|
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |

## Tests

- GAIT.12, GAIT.13, GAIT.14 tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

