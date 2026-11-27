# PlayerModels

| | |
|---|---|
| Class | `dy::PlayerModelsSys` (`src/view/player_input.h`, `src/view/player_input.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after the systems that make hands and props (`PlayerSpawn`...); scenes `player_fps`, `player_vr`, `player_horse`, `player_deer` |

## Purpose

Gives a drawn box to the hands and props the player simulation creates without a model (the simulation library has
no renderer).

## Behaviour

- **tick** (returns without `ModelManager`):
  1. Collects entities with `Hand` and no `ModelRenderable` (colour blue for `VRInput::left`, red otherwise) and with
     `Prop` and no `ModelRenderable` (colour `Prop::color`).
  2. If any: loads `./resources/models/box.gltf` (returns if missing) and emplaces `ModelRenderable(box, colour)` on
     each. The box is a unit cube: the entity's `Transform` scale is its size.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `ModelManager` | context | RW | `ctx().find`: `load` |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `Hand` | component | R | `view` (excluding `ModelRenderable`): side |
| `Prop` | component | R | `view` (excluding `ModelRenderable`): colour |
| `ModelRenderable` | component | W | exclude in the views, `emplace` |

## Side effects

None besides the components.

## Interactions

- `ModelPass` then draws the hands and props at their `Transform`.

## Tests and scenes

Captures `tests/capture/player_fps.capture.json`, `player_vr.capture.json`, `player_horse.capture.json`, `player_deer.capture.json`.
