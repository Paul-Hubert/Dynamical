---
title: "src/view/components"
kind: folder
generated: tools/gen_reference.py
---
# `src/view/components/`

Plain data types of the viewer: the `Input` and `Time` context variables and the `ModelRenderable` component.

## How it fits together

- `Input` (context variable) is written by the `Input` system from SDL events and filtered by `UI`; every interactive system reads it, and `Game` watches its EXIT bit.
- `Time` (context variable) is the old in-game calendar of the Time system, with the `Date` helper.
- `ModelRenderable` (component, scene-registered in `register_view.cpp`) points an instance entity with a `Transform` at a model entity of `ModelManager`; the `model` render pass and the ray scene draw it.

## Files

| File | Role |
|---|---|
| [`input.h`](../../../src/view/components/input.h) | `Input` context variable: action bits, mouse, text, window state. |
| [`model_renderable.h`](../../../src/view/components/model_renderable.h) | `ModelRenderable` component (model entity, tint). |
| [`time.h`](../../../src/view/components/time.h) | `Time` context variable and the `Date` calendar helper. |

## Components and context types defined here

- [`Input`](../components/Input.md) (context): The desktop window's keyboard, mouse and window state for the frame, written by the `Input` system from SDL events.
- [`ModelRenderable`](../components/ModelRenderable.md) (component): Draws the glTF model held by another entity (a `ModelManager` model entity with `ModelC`) at this entity's `Transform`, with a tint.
- [`Time`](../components/Time.md) (context): In-game calendar clock (integer seconds) advanced by the Time system with a speed factor.

