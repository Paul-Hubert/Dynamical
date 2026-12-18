---
title: "GaitChecks"
kind: system
generated: tools/gen_reference.py
class: "GaitChecksSys"
scope: "World"
---
# GaitChecks

After BodySync: measures the kinematic bodies against the ground, the footprints, the joint limits and the IK residuals, keeping this tick's values and the worst since `settle` seconds in GaitReport.

| | |
|---|---|
| Kind | system |
| Class | `GaitChecksSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/gait.h:322`](../../../src/logic/agents/gait.h#L322), [`src/logic/agents/gait.cpp:1366`](../../../src/logic/agents/gait.cpp#L1366) |

## Functionality

Runs once the feet are ready and the HumanBot is built; get-or-emplaces `GaitReport`. From the bodies' poses (`bot.state`, i.e. what Jolt has): per sole corner, the distance to the ground (penetration; contact error for corners that should be planted given the FootContact), slip of planted corners since they were planted (re-planted at each landing), sole angle against a flat print, and steps (landings). Per joint, the excess outside the IK limits and the body file's limits (worst joint). Per leg chain: IK position/rotation residuals (stance and swing apart), limit excess, the most heel relief asked; capture error from BalanceState. With hands: palm corner contact error, penetration, slip, arm IK residuals, ticks planted and holds taken, arm limit excess.

The largest unevenness (`gap`) of a standing foot's print is kept as `max_gap`. `ticks` counts every call; once `state.time >= settle` (2 s) the maxima are updated, `yielded` counts ticks where a leg's limits gave way, the settle CoM/time are recorded and `mean_speed` is the CoM's horizontal displacement since then over the elapsed time. Planted marks are cleared when the ground version changed.

## Lifecycle

### `tick`

Updates GaitReport.

## Expected behaviour

- Pure measurement: changes nothing the walk reads (GaitReport is read by tests, `ik_check` and the gait view).

## Ordering

After `BodySync` (reads the bodies' state) at the end of the gait lane. Templates `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [`RigPose`](../components/RigPose.md) | **R** (read) | get | (through gaitRig) |
| [`GaitCommand`](../components/GaitCommand.md) | **R** (read) | get_or_emplace | (through gaitRig) |
| [`GaitParams`](../components/GaitParams.md) | **R** (read) | get_or_emplace | (through gaitRig) |
| [`GaitState`](../components/GaitState.md) | **R** (read) | get_or_emplace | feet, hands, time, low, ground_version |
| [`BalanceState`](../components/BalanceState.md) | **R** (read) | try_get | capture, CoM error, outside, margins, offset |
| [`GaitReport`](../components/GaitReport.md) | **RW** (readwrite) | get_or_emplace | all fields |
| [`IKChain`](../components/IKChain.md) | **R** (read) | get | residuals, limit excess, yielded |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body; `state`: the bodies' poses |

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

- IK.*, GAIT.* tests/unit/ik_gait.cpp
- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../physical-agents/ik-gait.md)

