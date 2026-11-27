# Fabrik

| | |
|---|---|
| Class | `dy::FabrikSys` (`src/logic/agents/ik.h`, `src/logic/agents/ik.cpp`) |
| Registered | `src/logic/agents/ik.cpp` (`registerIK`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, every tick, after every system that posts `IKTarget`s (`GaitFootIK`, `GaitHandIK`, `GaitBalance`), before `RigPoseApply` |

## Purpose

The inverse kinematics of the engine (docs/physical-agents/ik-gait.md): any system describes what it wants of a chain as
`IKTarget` components, and Fabrik solves every chain that has targets in one batch, writing joint angles into the rig's
`RigPose`. It knows nothing of gaits or terrain.

## Behaviour

1. `ensureRig(reg)`: when the world has a `HumanBot` and a `HumanBotSpawn` entity without a `Rig`, emplaces `Rig` (a
   `RigModel` of the body file) and `RigPose` (the spawn pose) on it.
2. Groups the targets by chain: only enabled ones with weight > 0 and a valid chain entity.
3. For each `IKChain` (`solved = false` first) that has targets and a rig entity with `Rig` and `RigPose`:
   - keeps the targets of the highest priority; their positions and poles are averaged by weight, their rotations
     (sign-aligned with the first) blended by weight and normalised; `use_rotation` when any of them uses it;
   - `solveChain(model, pose, joints, pole_rest, goal, limits, yield)`:
     - points = the joints' anchors in the current pose; segment lengths from the rest pose;
     - pole = the goal's, else `pole_rest` carried by the root's parent segment;
     - `fabrik()`: out of reach the chain stretches straight at the target; else a straight chain is bent slightly
       toward the pole, then backward / forward passes (up to 1024, tolerance 1e-5 m), then each inner point is turned
       about its neighbours' line onto the pole's side;
     - bone rotations root first: with a pole and 3 or more joints, each bone keeps the plane of root, tip and pole (no
       roll drift); else the shortest turn from where the bone was. Each joint rotation is clamped to the model's limits
       when `limits` (the next bone sees the clamped result). With a rotation goal the tip joint takes the target rotation,
       clamped;
     - with `limits` and `yield`: solved once with limits; if the tip misses by more than 0.5 mm or 0.2 degrees, solved
       again from the same start without limits, `yielded = true`, `limit_excess` from the limited solve;
   - a total weight under 1 slerps the solution with the pose before by that weight;
   - writes `solved`, `iterations`, `position_error`, `rotation_error`, `limit_excess`, `yielded` back into the chain.

Targets are not consumed: their owners update them every tick and disable them (`enabled = false`) when unused.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | find (ensureRig) |
| `HumanBotSpawn` | component | R | view (ensureRig) |
| `Rig` | component | RW | emplace (ensureRig, once), try_get |
| `RigPose` | component | RW | emplace (ensureRig, once), try_get; joint rotations written |
| `IKTarget` | component | R | view |
| `IKChain` | component | RW | view; results written |

## Side effects

None outside the registry.

## Interactions

Before `RigPoseApply`, which moves the bodies to the solved pose. `GaitBalance` calls `solveChain` itself on a copy of the
pose for its centre of mass search; the final leg and arm solve is this system's.

## Tests and scenes

`tests/unit/ik_gait.cpp` (IK.1 to IK.6: law of cosines knee, out of reach, long chains, limits, a leg on its target;
GAIT.7, GAIT.10: limits that yield or hold).
