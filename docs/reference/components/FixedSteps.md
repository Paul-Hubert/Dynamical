---
title: "FixedSteps"
kind: context
generated: tools/gen_reference.py
header: "src/physics/physics_sys.h:45"
registered_as: ""
---
# FixedSteps

Hooks the host's systems run at the physics rate, before and after each Jolt step of Physics.

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/physics_sys.h:45`](../../../src/physics/physics_sys.h#L45) |

## Description

`before` / `after` lists of `{owner, run(h)}`, called in registration order (the scene order of the systems). A system adds its step in preinit and removes it with `remove(this)` in finish. `fixedSteps(reg)` gets or creates it.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `before` | `std::vector<FixedSteps::Step>` | empty | run before each Jolt step (forces, motor targets) |
| `after` | `std::vector<FixedSteps::Step>` | empty | run after it, poses of the step read |

## Lifecycle

Created on demand (`fixedSteps(reg)`, `src/physics/physics_sys.cpp:71`) by player systems (PlayerLegs, Grab, Hold, RiderSeat, BodyDrives...).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Physics](../systems/Physics.md) |
| **RW** readwrite | [BodyDrives](../systems/BodyDrives.md), [Grab](../systems/Grab.md), [Hold](../systems/Hold.md), [PlayerLegs](../systems/PlayerLegs.md), [RiderSeat](../systems/RiderSeat.md), [VRHands](../systems/VRHands.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [BodyDrives](../systems/BodyDrives.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [Grab](../systems/Grab.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [Hold](../systems/Hold.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [Physics](../systems/Physics.md) | system | Host | **R** | find | hooks run around each step (the hooks themselves write components) |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [VRHands](../systems/VRHands.md) | system | Host | **RW** | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |

## Side effects of those systems

### [BodyDrives](../systems/BodyDrives.md)

- Adds and removes Jolt SixDOFConstraints; sets their motor targets and limits
- Activates bodies

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/grab.cpp:68`](../../../src/logic/player/grab.cpp#L68) | **W** | adds/removes its step |
| [`src/logic/player/mount.cpp:418`](../../../src/logic/player/mount.cpp#L418) | **W** | adds/removes its step |

