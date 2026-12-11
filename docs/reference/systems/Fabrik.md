---
title: "Fabrik"
kind: system
generated: tools/gen_reference.py
class: "FabrikSys"
scope: "World"
---
# Fabrik
Solves every IKChain that has enabled IKTargets in one batch (FABRIK with pole, joint limits, optional yielding) and writes the joint angles into the rig's RigPose.
| | |
|---|---|
| Kind | system |
| Class | `FabrikSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/ik.h:87`](../../../src/logic/agents/ik.h#L87), [`src/logic/agents/ik.cpp:220`](../../../src/logic/agents/ik.cpp#L220), [`src/logic/agents/ik.cpp:118`](../../../src/logic/agents/ik.cpp#L118), [`src/logic/agents/ik.cpp:53`](../../../src/logic/agents/ik.cpp#L53), [`src/logic/agents/rig_pose.cpp:159`](../../../src/logic/agents/rig_pose.cpp#L159) |

## Functionality

First calls `ensureRig(reg)` (rig_pose.cpp:159): when the world has a HumanBot with a body, the first `HumanBotSpawn` entity gets `Rig` (a `RigModel` of the body) and `RigPose` (the spawn pose) if it has no Rig yet.

Gathers the enabled `IKTarget`s with weight > 0 and a valid chain, grouped by chain. For each `IKChain` (its `solved` flag first cleared) with targets and a rig entity holding `Rig` and `RigPose`: only the targets of the highest priority count; their positions and poles are averaged by weight, rotations blended (sign-aligned weighted sum, normalised) among those using rotation. `solveChain` (ik.cpp:118) then: runs forward kinematics, takes the joints' anchors as points and the rest-pose distances as lengths, gets the pole (the target's, or the chain's `pole_rest` carried by the root's parent), runs `fabrik` (ik.cpp:53: out of reach -> straight at the target; else a straight chain is bent toward the pole, alternating backward/forward passes up to 1024 iterations or 1e-5 m, then inner points turned to the pole's side), then converts the points to joint rotations root first (holding the roll in the plane of the chain and pole when it can, else the shortest turn), clamping each to the RigModel's limits when `limits`; the tip joint gets the target rotation (clamped). With `yield`, a solve within limits that misses by more than 0.5 mm / 0.2 degrees is redone without limits (`yielded`).

When the total weight is < 1 the solution is slerped from the previous joint angles by that weight. The chain's result fields (`solved`, `iterations`, `position_error`, `rotation_error`, `limit_excess`, `yielded`) are written.

## Lifecycle

### `tick`

ensureRig, then solve every chain with targets.

## Expected behaviour

- Chains without enabled targets are left unsolved (`solved` false) and their joints untouched.
- Fabrik knows nothing of gaits: any system can post IKTargets.
- Highest priority wins; equal priorities blend by weight.

## Ordering

After the systems that post targets (`GaitFootIK`, `GaitHandIK`, `GaitBalance`, which places the pelvis), before `RigPoseApply`. Template `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`IKTarget`](../components/IKTarget.md) | **R** (read) | view | goals per chain |
| [`IKChain`](../components/IKChain.md) | **RW** (readwrite) | view | joints, pole, limits, yield read; result fields written |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | try_get, all_of, emplace | the RigModel; emplaced by ensureRig on the HumanBotSpawn entity |
| [`RigPose`](../components/RigPose.md) | **RW** (readwrite) | try_get, emplace_or_replace | joint angles written; emplaced (spawn pose) by ensureRig |
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body |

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

- IK.* tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

