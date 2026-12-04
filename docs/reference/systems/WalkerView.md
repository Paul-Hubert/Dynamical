# WalkerView

`WalkerViewSys` · [`src/view/walker_view.cpp`](../../../src/view/walker_view.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The view of the physical human walker scenes: a camera following one world's `HumanBot` and a "Walker" panel (tick, decisions, target speed, speed, head height, reward, slope). On a ground field (walker_terrain_view) the camera follows as GaitView's does: from behind the walker, swung to its side, from the first place where the ground hides neither its feet nor its body.

## Behaviour

**tick** (nothing without `Worlds`, with `world` out of range, or while the world's `HumanBot` is missing or not built):
1. Pelvis = position of the spine segment; heading toward the bot's target.
2. The focus jumps to the pelvis on the first frame or when it is more than 6 m away (a new episode somewhere else), the eye is reset far above; then eases after the pelvis (6/s).
3. With `camera` and a ground field on the bot (`HumanBot::ground`): the view heading eases after the heading (1/s). Nine candidate places, tried in order: each side at the azimuth, the same 1.5 m higher, 60° further round and 2 m higher, 3.5 m higher, then 100° round and 4 m higher. A place is clear when 15 points on the lines from it to both feet (5 cm up) and to the focus are above the ground (`below`). The current choice is kept while clear; it returns to the first place as soon as that is clear. The eye is lifted 0.4 m over the ground, jumps when far, else eases (2.5/s); it looks 25 cm under the focus.
4. With `camera` and no ground field: the eye is at the focus + (`distance` x `side`, `height`, 0.35 x `distance`), looking 10 cm over the focus.
5. Window "Walker": tick and decisions, target speed, horizontal speed of the spine, head height and the kill height (`dying_height_factor x est0`), reward (`AgentIO`, required) and episode return; on a ground field, the slope along and across the heading under the pelvis.

The header comment mentions a target marker; the code draws none.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world followed |
| `distance` | 4 | metres from the walker |
| `height` | 1.2 | metres up (the ground-field camera uses height - 1 + the place's lift) |
| `side` | 1 | side factor (sign and scale of the swing) |
| `azimuth` | 75 | degrees from behind, on a ground field |
| `camera` | true | follow with the desktop camera |

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | |
| [HumanBot](../components/HumanBot.md) | read | tick | world: state, target, body, ground, episode numbers |
| [GroundField](../components/GroundField.md) | read | tick | through `HumanBot::ground`: visibility, eye height, slope |
| [AgentIO](../components/AgentIO.md) | read | tick | world, required: reward |
| [Camera](../components/Camera.md) | write | tick | with camera |

## Side effects

ImGui window "Walker".

## Order and dependencies

After `WorldStepper` and `PlayerControl`; `WorldView` (post) draws the walker's bodies. Scenes: walker_view, walker_terrain_view, rig_anim, devita_view.

## Tests

None.
