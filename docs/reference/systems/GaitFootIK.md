---
title: "GaitFootIK"
kind: system
generated: tools/gen_reference.py
class: "GaitFootIKSys"
scope: "World"
---
# GaitFootIK
Plants the feet on the ground field: footsteps where the balance rule wants them, heel strike / flat / toe-off on prints fixed in the world, swing arcs that clear the ground; owns the legs' IKChain and IKTarget entities.
| | |
|---|---|
| Kind | system |
| Class | `GaitFootIKSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/gait.h:296`](../../../src/logic/agents/gait.h#L296), [`src/logic/agents/gait.cpp:552`](../../../src/logic/agents/gait.cpp#L552), [`src/logic/agents/gait.cpp:256`](../../../src/logic/agents/gait.cpp#L256), [`src/logic/agents/gait.cpp:306`](../../../src/logic/agents/gait.cpp#L306) |

## Functionality

Runs once GaitBase has started. **Setup** (first tick): for each foot fits a print beside the centre (`fitFootprint`, gait.cpp:256: the sole's four corners sampled on the ground, a plane through them, tilted no more than `max_print_tilt`, then raised onto the highest of nine samples; `gap` = unevenness), creates an `IKChain` entity (hip, knee, ankle; pole_rest -z; name 'left leg' / 'right leg') and an `IKTarget` entity (owner 'GaitFootIK'), and widens the ankle's IK limits by `ankle_roll_extra` / `ankle_yaw_extra` (the RigModel in `Rig` is mutated).

When the ground field's `version` changes (a tilted test plane), both prints are refitted.

**Per foot each tick.** Phase >= stance share -> toe-off: the swing starts from the foot's current pose. Phase back under it -> landing: `current = next`, `landed`. *Stance*: the sole pitch follows the rockers (`stancePitch`: heel strike angle easing to flat by `flat_start`, flat until `heel_off`, then the toe rocker to `toe_angle x amplitude`); a trailing foot whose ankle would be out of the leg's reach raises its heel (bisection, up to `max_heel_rise`), limited by the ankle's swing cone on side slopes; an ankle at its dorsiflexion stop (within `ankle_margin`) raises the heel too, and a heel raised more than the stride asks comes back down at `heel_drop_rate`. *Swing*: until `replan_until` of the swing the landing is replanned: the heel lands `capture_offset` behind where the extrapolated CoM (BalanceState `lead`) will be on the path turned toward the commanded heading, `step_width` apart, refitted closer when more than `max_print_rise` above/below the other foot; strike angle flatter uphill and no flatter than the ankle allows; lift chosen so every sole corner clears `swing_clearance` along the arc. The foot follows `swingPose` + lift x sin, rotated to respect the ankle stop and swing cone, raised again if that cost clearance.

Finally the knee pole (`kneePole`: between the pelvis' forward and the foot's toes) and the IK target (ankle anchor position, foot rotation, pole, enabled) are written, and the chain's `yield` = `yield_limits`. Trial IK solves (`solveChain` on copies of the pose moved by the last BalanceState offset) are used for the reach and stop checks; the RigPose itself is not written here.

## Lifecycle

### `tick`

Creates the leg chains/targets once; updates FootState and the leg IKTargets.

## Expected behaviour

- A planted print does not move in the world while the foot stands on it.
- Two IKChain + two IKTarget entities exist after the first tick.
- Sole corners clear the ground by `swing_clearance` in mid-swing.

## Ordering

After `GaitBase` (phase, centre, laws) and before `GaitHandIK`, `GaitBalance` (reads the leg targets) and `Fabrik`. Templates `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [`RigPose`](../components/RigPose.md) | **R** (read) | get | copied for trial solves |
| [`GaitCommand`](../components/GaitCommand.md) | **R** (read) | get_or_emplace | heading for landing planning |
| [`GaitParams`](../components/GaitParams.md) | **R** (read) | get_or_emplace |  |
| [`GaitState`](../components/GaitState.md) | **RW** (readwrite) | get_or_emplace | `foot[]` (FootState), `feet_ready`, `ground_version` |
| [`BalanceState`](../components/BalanceState.md) | **R** (read) | try_get | last pelvis offset, `lead` of the extrapolated CoM |
| [`IKChain`](../components/IKChain.md) | **RW** (readwrite) | create_entity, emplace, get | leg chains created once; `yield` set every tick |
| [`IKTarget`](../components/IKTarget.md) | **W** (write) | create_entity, emplace, get | leg targets: position, rotation, pole, enabled |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |

## Side effects

- Creates 2 chain and 2 target entities.
- Mutates the shared RigModel's ankle limits.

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

