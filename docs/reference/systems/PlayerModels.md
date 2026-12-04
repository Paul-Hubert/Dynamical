# PlayerModels

`PlayerModelsSys` · [`src/view/player_input.cpp`](../../../src/view/player_input.cpp) · scope Host · renderer yes · folder `src/view`

The simulation makes hands and props without models; this viewer system gives each of them the unit box model, coloured, so they are drawn.

## Behaviour

**tick.**
1. Finds the `ModelManager` context variable; without it, does nothing.
2. Collects every `Hand` without `ModelRenderable` (left blue (0.2, 0.4, 1), right red (1, 0.3, 0.2)) and every `Prop` without `ModelRenderable` (its `color`). None: returns.
3. Loads `./resources/models/box.gltf` (a unit cube; the `Transform`'s scale is the box size). When it fails, returns.
4. Emplaces a `ModelRenderable` (box, colour) on each.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Hand](../components/Hand.md) | read | tick | side: colour |
| [Prop](../components/Prop.md) | read | tick | colour |
| [ModelRenderable](../components/ModelRenderable.md) | create | tick | the box model |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [ModelManager](../components/ModelManager.md) | readwrite | tick | loads (and caches) the box |

## Side effects

- Loads `resources/models/box.gltf` once (cached by the `ModelManager`).

## Order and dependencies

- Any time after `PlayerSpawn`'s init; the scenes put it after `BodyDrives`.
- Registered in `src/view/register_view.cpp`, needs the renderer.
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Tests

None (stub in the tests). Captures `player_fps`, `player_vr` show the boxes.
