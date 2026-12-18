---
title: "WorldViewLink"
kind: component
generated: tools/gen_reference.py
header: "src/view/world_view.h:16"
registered_as: ""
---
# WorldViewLink

On a host entity drawn by WorldView: which world and which entity of that world it mirrors.

| | |
|---|---|
| Kind | component |
| Header | [`src/view/world_view.h:16`](../../../src/view/world_view.h#L16) |

## Description

Bookkeeping tag-like component on the host entities WorldView creates (with `Transform` and `ModelRenderable`). WorldView keeps its own map from (world, entity) to host entity; the component lets other code tell those entities apart.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `world` | `uint32_t` | (set at creation) | Index of the world in `Worlds`. |
| `entity` | `entt::entity` | (set at creation) | The mirrored entity in that world's registry (a `RigidBody`, `Ground` or `WorldShape` holder). |

## Lifecycle

Emplaced by WorldView when it first sees a world body; destroyed with its host entity when the body disappears or at WorldView's finish. No other reader.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [WorldView](../systems/WorldView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [WorldView](../systems/WorldView.md) | system | Host | **W** | emplace, destroy_entity, create_entity | Host entities: source world and entity. |

## Side effects of those systems

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

