---
title: "HumanBotSpawn"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/humanbot.h:44"
registered_as: "HumanBotSpawn"
---
# HumanBotSpawn

The scene entity asking for a HumanBot walker in its world; also the rig entity of the kinematic walk.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/humanbot.h:44`](../../../src/logic/agents/humanbot.h#L44) |
| Scene name | `HumanBotSpawn` |

## Description

Scene JSON: `{ "body": <file under resources/>, "params": <file>, "motion": "dynamic"|"kinematic", "recording", "draw", "max_recording_ticks", "view", "view_speed", "view_truncate" }`; `body` and `params` are required. `AgentFactory` builds the walker from the first entity with one. The same entity becomes the rig entity (`ensureRig`): `Rig`, `RigPose`, `GaitCommand`, `GaitParams`, `GaitState`, `BalanceState`, `GaitReport`, `GaitRoute`, `WalkRoutes` all sit on it.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `body` | `std::string` | "" | body file, e.g. agents/bodies/heidelbot_notoes.body.json |
| `params` | `std::string` | "" | params file, e.g. agents/params/walker.params.json |
| `kinematic` | `bool` | false | JSON `motion: kinematic`: kinematic bodies and no constraints (rig_anim, the demo recorders, the IK walk) |
| `recording` | `bool` | false | Unity's p.recording: command header zeroed, no randomisation or death, episodes of `max_recording_ticks` |
| `draw` | `bool` | false | WorldShape entities for WorldView |
| `view` | `bool` | false | walker_view: no randomisation, a fixed command speed |
| `view_truncate` | `bool` | false | ... with episodes truncated as in training (eval); also turns on EnergyFormulas, DeVita stats and walk legs |
| `view_speed` | `float` | 1.36 | m/s, the command speed in view mode |
| `max_recording_ticks` | `int` | 1000 | episode length while recording, ticks |

## Lifecycle

Created by the scene loader; never removed. Read once by AgentFactory::init; looked up by ensureRig every tick of the gait / IK systems.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [Fabrik](../systems/Fabrik.md), [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | view, get | first entity: body/params files and flags |
| [Fabrik](../systems/Fabrik.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitBase](../systems/GaitBase.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | view | ensureRig: the rig entity |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **R** | view | ensureRig: the rig entity |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [Fabrik](../systems/Fabrik.md)

_None._

### [GaitBalance](../systems/GaitBalance.md)

_None._

### [GaitBase](../systems/GaitBase.md)

- Throws AssetError when the body has no UpLeg/Leg/Foot joints or a foot without a box.

### [GaitChecks](../systems/GaitChecks.md)

_None._

### [GaitFootIK](../systems/GaitFootIK.md)

- Creates 2 chain and 2 target entities.
- Mutates the shared RigModel's ankle limits.

### [GaitHandIK](../systems/GaitHandIK.md)

- Creates 2 chain and 2 target entities on first use.
- Throws AssetError when the body has no Arm/ForeArm/Hand joints or a hand without a box.

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

