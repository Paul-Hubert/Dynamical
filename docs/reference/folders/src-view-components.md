# src/view/components

Plain data of the viewer, header only.

## Files

| File | What it holds |
|---|---|
| `input.h` | `Input` (context variable): action bits by key scancode, mouse buttons / clicks / motion / wheel, text, window focus and visibility. Written by `Input`, filtered by `UI` |
| `model_renderable.h` | `ModelRenderable` (component): the model entity (`ModelC`, from `ModelManager`) and a tint, drawn by `ModelPass` at the entity's `Transform` |
| `time.h` | `Time` (context variable): the legacy game calendar; `Date`: splits seconds into minutes, hours, 28-day months, 4 seasons, years; `dy::time_t` = `uint64_t` |

## Main types and entry points

- `Input` — emplaced by the [Input](../systems/Input.md) system, read by nearly every desktop system and by `Game::start`
  (`on[EXIT]`).
- `ModelRenderable` — also a scene component (`"ModelRenderable": { "path": ..., "tint": [...] }`, factory in
  `src/view/register_view.cpp`, needs the renderer's `ModelManager`).
- `Time` — emplaced and advanced by [Time](../systems/Time.md); nothing else reads it.

No systems are defined here.
