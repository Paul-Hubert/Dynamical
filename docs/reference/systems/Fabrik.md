# Fabrik

`FabrikSys` · [`src/logic/agents/ik.cpp`](../../../src/logic/agents/ik.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Generic inverse kinematics. Any system describes what it wants as `IKTarget` entities on `IKChain` entities; `Fabrik` solves every chain that has enabled targets, in one batch, and writes joint angles into the rig's `RigPose`. It knows nothing of gaits or ground.

## Behaviour

Only `tick`.

1. Calls `ensureRig()`: on the first `HumanBotSpawn` entity, once the `HumanBot` has a body, it emplaces `Rig` and `RigPose` (spawn pose). This makes the rig exist even without gait systems.
2. Groups the `IKTarget`s by chain: only those `enabled`, with `weight` > 0 and a valid `chain` entity.
3. For every `IKChain`: `solved` = false. Skipped when it has no wanted target, its `rig` is invalid, or the rig entity lacks `Rig` or `RigPose`.
4. **Blending targets.** The highest `priority` among the chain's targets wins; targets of that priority blend by weight: position and pole are weighted means (pole normalised), rotations are summed with signs aligned to the first and normalised (`use_rotation` if any target uses it).
5. **Solve** with `solveChain(model, pose, joints, pole_rest, goal, limits, yield)` (below). If the total weight is under 1, each joint is slerped from its previous rotation toward the solution by the total weight.
6. Writes `solved` = true, `iterations`, `position_error`, `rotation_error`, `limit_excess`, `yielded` on the chain.

**`solveChain`** (also called directly by `GaitFootIK`, `GaitHandIK` and `GaitBalance` on copies of the pose):
- Forward kinematics of the pose; the chain's points are the joints' anchors, segment lengths from the rest anchors.
- The pole: the target's pole, or the chain's `pole_rest` carried by the root's parent segment; none when `pole_rest` is zero.
- `fabrik()` on the points: if the target is out of reach the chain stretches straight at it (error = distance − length). Otherwise a straight chain is first bent slightly toward the pole, then backward/forward passes run until the tip is within 1e-5 m or 1024 iterations; finally each inner point turns about the line through its neighbours onto the pole's side.
- Bone rotations, root first: with a pole and 3+ joints, each bone takes a frame from its direction and the plane of the chain (the line from root to tip × pole), compared with the same at rest, so roll is held by the plane. Otherwise the shortest turn from where the bone is. Each joint rotation is converted into the joint's constraint frame and, with `limits`, clamped to the `RigModel` limits (twist range, elliptical swing cone); the clamped rotation is what the next joint builds on.
- With `use_rotation`, the tip joint is set so its child segment takes the goal rotation (clamped too).
- Residuals: tip anchor to goal, tip segment to goal rotation.
- **Yield**: with `limits` and `yield`, it first solves with limits; if the tip misses by more than 0.5 mm or 0.2° (`ik_yield_position`, `ik_yield_rotation`), it restores the joints and solves again without limits, keeping the limited solve's `limit_excess` and setting `yielded`.

## Parameters

None. Per chain: `IKChain::limits` (true), `IKChain::yield` (false), `pole_rest`. Per target: `weight` (1), `priority` (0), `enabled` (true), `use_rotation` (true), `pole`.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig` |
| [Rig](../components/Rig.md) | create, read | tick | `ensureRig`; the chain rig's `RigModel` |
| [RigPose](../components/RigPose.md) | create, readwrite | tick | `ensureRig`; the chain's joint rotations are overwritten |
| [IKTarget](../components/IKTarget.md) | read | tick | goals grouped per chain |
| [IKChain](../components/IKChain.md) | readwrite | tick | reads joints and settings; writes the solve results |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `ensureRig`: the body file |

## Side effects

None beyond the components above.

## Order and dependencies

After every system that writes targets ([GaitFootIK](GaitFootIK.md), [GaitHandIK](GaitHandIK.md)) and after [GaitBalance](GaitBalance.md) has placed the hips and the spine; before [RigPoseApply](RigPoseApply.md). Scenes: templates `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`).

## Tests

`tests/unit/ik_gait.cpp`: IK.1 to IK.3 (`fabrik`: law of cosines knee on the pole's side, out of reach, longer chains), IK.4 (joint limits), IK.6 (a leg chain reaches its target inside the limits), GAIT.7 and GAIT.10 (yielding and holding limits on steep ground).
