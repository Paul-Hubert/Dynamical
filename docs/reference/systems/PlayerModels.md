---
title: "PlayerModels"
kind: system
generated: tools/gen_reference.py
class: "PlayerModelsSys"
scope: "Host"
---
# PlayerModels

Gives a box `ModelRenderable` to every player `Hand` and `Prop` the simulation created without one.

| | |
|---|---|
| Kind | system |
| Class | `PlayerModelsSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/player_input.h:46`](../../../src/view/player_input.h#L46), [`src/view/player_input.cpp:127`](../../../src/view/player_input.cpp#L127) |

## Functionality

`tick` (`player_input.cpp:127`): with a `ModelManager`, collects the entities with `Hand` but no `ModelRenderable` (blue for the left hand, red for the right, by `Hand::side`) and with `Prop` but no `ModelRenderable` (tint `Prop::color`); if any, loads `resources/models/box.gltf` (a unit cube: the entity's `Transform` scale is the box) and emplaces a `ModelRenderable` on each. Headless runs never get models; this is the viewer's side of the players.

## Lifecycle

### `tick`

Adds box models to bare hands and props.

## Expected behaviour

- Every `Hand` and `Prop` has a `ModelRenderable` after this system's tick (if the box model loads).

## Ordering

Anywhere after the systems that create hands/props; scenes `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Hand`](../components/Hand.md) | **R** (read) | view | `side` for the colour; exclude `ModelRenderable`. |
| [`Prop`](../components/Prop.md) | **R** (read) | view | `color`; exclude `ModelRenderable`. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | view, emplace | Exclude filter, then emplaced. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | find | Loads the box model; `load` adds the model to its cache (and creates its model entity) on first use. |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |

## See also

- [docs/players.md](../../players.md)

