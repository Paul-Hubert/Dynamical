# GaitHandIK

`GaitHandIKSys` · [`src/logic/agents/gait.cpp`](../../../src/logic/agents/gait.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Scrambling (`GaitParams::scramble`, docs/physical-agents/ik-gait.md "Scrambling"). On steep ground, when `GaitBase` has brought the trunk down, a hand that comes within reach of the ground takes a hold on it with the palm flat, keeps it while the arm reaches, moves on to a hold ahead, and lets go when the hold is out of reach. It owns the arms' `IKChain` and `IKTarget`.

## Behaviour

Only `tick`. It runs `gaitRig()` (see [GaitBase](GaitBase.md)), returns until `GaitState::started`, and returns while `scramble` is false and the hands were never set up. Once set up, it keeps running with scramble off so that held hands let go.

**First scrambling tick (`hands_ready` false).** For each hand, `handGeometry` reads the arm joints `LeftArm`/`LeftForeArm`/`LeftHand` (and right) and the hand segment's box: the palm is one of the two widest faces (the one toward the thigh at rest), the fingers run along the longest side away from the wrist; `reach` = upper arm + forearm; `pole_rest` = the side away from the elbow's flexion. Throws `AssetError` when a joint or the box is missing. Creates an [IKChain](../components/IKChain.md) entity (`"left arm"` / `"right arm"`, joints shoulder, elbow, wrist, that `pole_rest`) and an [IKTarget](../components/IKTarget.md) entity on it, owner `"GaitHandIK"`, disabled.

**Trial pose.** The `RigPose` as `GaitBase` left it, the hips moved by `BalanceState::offset` from the last tick, arms swinging. Shoulders and the free hand pose come from it.

**Elbow pole (`elbowPole`).** Tries 12 directions around the shoulder–wrist line, starting from a relaxed "out and back" direction; for each it solves the arm without limits and measures the worst limit excess. Cost = excess + 0.1 × (away from relaxed) + 0.2 × (away from the last pole, when there is one). Returns the best pole and its excess.

**Finding a hold (`findHold`).** Candidate points relative to the shoulder: 6 distances ahead (0.54 m down to −0.06 m, only those ≥ a minimum) × 3 distances out to the side (0.06, 0.18, 0.3 m). Score: the furthest ahead when moving, nearest 0.18 m ahead when standing, less 0.3 × side distance. A candidate is kept when the ground below is within reach, the palm fitted there (`fitFootprint`, fingers ahead and up the slope by 0.8 × `low`, tilt limited to `hand_max_tilt`) puts the wrist between 0.3 × reach and `hand_plant_reach` × reach from the shoulder, and the palm faces the ground from the shoulder's side (at least 8 cm). Then the fingers try turning 0.5, 1, 1.5 rad inward and 0.5 outward; a turn that reduces the arm's limit excess by more than 0.02 rad wins.

**Contact cycle per hand** (`Free` → `Reaching` → `Planted` → `Releasing` → `Free`):
- `wait` counts down. `Free` or `Releasing`: with scramble on and no wait, a hold found starts `Reaching` from the current hand pose.
- `Planted`: `held` += dt. It is out when scramble is off, when `GaitBalance` reported a reach deficit over 5 mm last tick, or when the wrist is more than reach + 0.3 m from the shoulder. Out: a hold that lasted under 0.25 s sets `wait` = 0.6 s; it reaches for a new hold if one is found, else releases. Otherwise, while moving, when the other hand is not reaching and it has held for `hand_hold`: if the wrist is more than `hand_behind` behind the shoulder, or the arm is more than `hand_over` outside its limits, and a hold at least 0.15 m ahead exists (and, if not behind, is at least 0.2 rad better), it moves on to it.
- `Reaching`: if the target hold went beyond the mean of `hand_plant_reach` and `hand_reach` of the arm, it looks for another, else it releases with `wait` = 0.6 s. Otherwise `t` advances by dt / `hand_time`; the hand follows a smoothstep blend to the palm pose with an arc of `hand_lift` × sin(π·t) along the ground normal; at t = 1 it is `Planted` (`planted_now`, `held` = 0, `deficit` = 0).
- `Planted` pose: the palm on its print, fixed in the world. `Releasing`: blends back to the free swinging hand over `hand_time`, then `Free`.
- `grip` goes toward 1 when planted, 0 otherwise, over 0.25 s (`GaitBalance` uses it).

**Output.** The chain's `yield` = `yield_limits`. The target is enabled unless the hand is `Free` (a free hand's pole is cleared). Its position is the wrist anchor, rotation the hand segment's, pole = the best `elbowPole`, followed with a 0.12 s filter and kept perpendicular to the shoulder–wrist line.

## Parameters

No system parameters. `GaitParams` fields used (defaults): `scramble` false, `hand_plant_reach` 0.86, `hand_reach` 0.97, `hand_behind` 0.12 m, `hand_over` 0.35 rad, `hand_hold` 0.4 s, `hand_time` 0.3 s, `hand_lift` 0.05 m, `hand_max_tilt` 1.48 rad, `yield_limits` true. See [GaitParams](../components/GaitParams.md).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig` |
| [Rig](../components/Rig.md) | create, read | tick | arm joints, limits, anchors |
| [RigPose](../components/RigPose.md) | create, read | tick | copied into a trial pose; never written |
| [GaitCommand](../components/GaitCommand.md) | create | tick | only `gaitRig`'s `get_or_emplace` |
| [GaitParams](../components/GaitParams.md) | create, read | tick | `scramble`, `hand_*` |
| [GaitState](../components/GaitState.md) | create, readwrite | tick | `hand[]`, `hands_ready`; reads heading, uphill, low, moving |
| [BalanceState](../components/BalanceState.md) | read | tick | `offset` of the hips last tick |
| [IKChain](../components/IKChain.md) | create, readwrite | tick | one per arm; `yield` |
| [IKTarget](../components/IKTarget.md) | create, readwrite | tick | one per arm; enabled, position, rotation, pole |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `ensureRig` |
| [GroundField](../components/GroundField.md) | create, read | tick | ground below candidate holds, palm prints; `groundField()` emplaces a level plane if none |

## Side effects

- Creates four entities per walker the first time scrambling is on (an `IKChain` and an `IKTarget` per arm); never destroys them.
- Throws `AssetError` if the body lacks the arm joints or a hand box.

## Order and dependencies

After [GaitFootIK](GaitFootIK.md), before [GaitBalance](GaitBalance.md) (which solves the enabled arms with the legs, leans the trunk for them and may release a palm) and [Fabrik](Fabrik.md). Uses `BalanceState` and the hands' `deficit` from the previous tick's `GaitBalance`. Scenes: template `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`; scene variable `scramble`). Not in `ik_demo_world`.

## Tests

`tests/unit/ik_gait.cpp`: GAIT.12 (on steep planes the trunk comes down and palms lie flat where they were put), GAIT.13 (no change where the ground is not steep), GAIT.14 (scrambling on the marching cubes terrain and back to walking).
