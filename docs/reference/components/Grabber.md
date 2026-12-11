---
title: "Grabber"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:168"
registered_as: ""
---
# Grabber

Unity's Grabber and Thrower on a hand: locks onto what it touches while the grip is held, throws on release.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:168`](../../../src/logic/player/player.h#L168) |

## Description

A grabbed body or the world is locked where they touch; a released body leaves with the player's velocity plus the controller's.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `grip_threshold` | `float` | 0.5 | grip above it grabs |
| `touch` | `float` | 0.02 | m, how near counts as touching |
| `velocity_multiplier` | `float` | 1 | on the throw velocity |
| `angular_velocity_multiplier` | `float` | 1 | on the thrown body's angular velocity |
| `collision_delay` | `float` | 0.1 | s before the hand and what it let go collide again |
| `grabbing` | `bool` | false | written: grip held |
| `grabbed` | `bool` | false | written: a grip constraint exists |
| `object` | `entt::entity` | null | written: entity held; null with grabbed = the world or a body without entity |

## Lifecycle

Emplaced on VR hands by makeVRPlayer.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [Grab](../systems/Grab.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **RW** | view, try_get | thresholds read; grabbing, grabbed, object written |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | VR hands |

## Side effects of those systems

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

