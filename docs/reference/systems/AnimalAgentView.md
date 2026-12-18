---
title: "AnimalAgentView"
kind: system
generated: tools/gen_reference.py
class: "AnimalAgentViewSys"
scope: "Host"
---
# AnimalAgentView

Draws the library's skinned mesh over each world's physical animal ragdoll, optionally replaces the walk command draws by scripted orders, lays a chequer on the ground, logs a CSV, follows one animal with the camera and shows an `Animal` panel.

| | |
|---|---|
| Kind | system |
| Class | `AnimalAgentViewSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/animal_view.h:33`](../../../src/view/animal_view.h#L33), [`src/view/animal_view.cpp:23`](../../../src/view/animal_view.cpp#L23), [`src/view/animal_view.cpp:40`](../../../src/view/animal_view.cpp#L40), [`src/view/animal_view.cpp:47`](../../../src/view/animal_view.cpp#L47) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | World whose animal is viewed (camera, panel, orders, marks, log). |
| `distance` | float | 2.4 | Camera distance in sizes (max of length, height) of the animal. |
| `height` | float | 0.5 | Camera height in heights of the animal. |
| `azimuth` | float | 70 | Degrees from behind the commanded heading. |
| `camera` | bool | true | Drive the desktop camera. |
| `mesh` | bool | true | Draw the skinned meshes. |
| `spacing` | float | 0 | World grid spacing, as WorldView's (offset of the skins). |
| `orders` | [[seconds, speed, radius], ...] or string | none | Scripted commands: speed in walk-clip speeds (0: back to the draws), radius of the turn in body lengths (> 0 left, < 0 right, 0 straight). |
| `marks` | float | 0 | Size (m) of a ground chequer around the animal; 0: none. |
| `log` | string | "" | CSV file written every frame. |

## Functionality

Host viewer of the physical animals (docs/physical-agents/reports/animal-agents.md). The scene lists the `animals` render pass but no `AnimalAnimation`: this system writes the poses.

**Constructor** (`animal_view.cpp:23`): params; `orders` is a JSON list of `[seconds, speed, radius]` or the same list as a string (scene variables are strings; an empty string is no orders).

**preinit** (`animal_view.cpp:40`): creates the host storages of `Animal`, `AnimalPose`, `Transform` (so the renderer's const views exist before any animal) and calls `animalLibrary(reg)`, which emplaces and loads the `AnimalLibrary` context variable from `resources/animals` if needed (logging the count, or a warning without a library).

**tick** (`animal_view.cpp:47`):

1. **Skins** (when `mesh`): for every world whose registry context has a built `AnimalBot`, the first time it finds the body's species in the library (else marks the world failed for good), binds body to skeleton (`animalBodyBind`) and creates a host entity with `Transform`, `Animal` (species index), `AnimalPose` and the `AnimalSkin` tag (a ragdoll's drawn skin, not animated by AnimalAnimation). Every frame the joints come from the ragdoll's segments (`skeletonFromSegments` with `AnimalBot::position`/`rotation`), are stored in `AnimalPose::world` relative to the trunk, and `skinMatrices` fills `AnimalPose::skin`; the entity's `Transform` is the trunk position plus `WorldViewSys::gridOffset(world, count, spacing)`, identity rotation.
2. For the viewed `world` (returns if missing or not built):
   - **Orders** (`animal_view.cpp:101`): a tour clock advances by the growth of `WalkCommand::time` (so it continues through a fall/new episode); the current order is the one whose cumulative seconds contain it (the last one after the end). A positive speed sets `wanted_speed = speed * body.walk_speed`, `wanted_turn = sign(radius) / (|radius| * body.length)` (0 for radius 0) and `until = FLT_MAX`, and at the start of an episode (`time < 0.05`) also `speed`/`turn` directly. Speed 0 hands back to the draws by setting `until = time` once.
   - **Marks** (when `marks` > 0): creates once 800 host tile entities (`Transform` + `ModelRenderable` of the box primitive, grey-green) and lays them every frame as a 40 x 40 chequer of `marks`-metre cells, fixed to the world, around the animal on the ground height under the trunk (`AnimalBot::groundUnder`).
   - **Log** (when `log` is set): opens the file once, writes a CSV header then one flushed line per frame: frame (`FrameClock`), tick, command time/order/speed/turn/wanted/yaw, trunk x/z and velocity, trunk height ratio, walk speed, length (read by `tools/animal_orders_video.py`).
   - **Camera** (when `camera`): focus eases toward the trunk (rate 6/s, snapping when farther than 3 sizes + 3 m), the view heading eases toward `WalkCommand::yaw` (0.6/s); the eye is behind the heading swung `azimuth` degrees, at `distance * size + 0.5` m and `height * body height + 0.1` m above a point half the body height above the ground.
   - **Panel** `Animal`: species, bodies, mass, tick, decisions, command, speed, trunk height ratio and fall threshold, reward (`AgentIO`, required in the world context) and episode return.

## Lifecycle

### `preinit`

Creates the Animal/AnimalPose/Transform storages, loads the animal library.

### `tick`

Skin entities from the ragdolls, scripted orders, ground chequer, CSV log, camera, panel.

## Expected behaviour

- One host skin entity per world with a built `AnimalBot` whose species is in the library.
- With `orders`, the viewed animal's `WalkCommand` follows them in sequence across episodes.
- With `camera` false the desktop camera is not touched.

## Ordering

After `WorldStepper` (this frame's ticks) and `PlayerControl`; the `animals` render pass draws the skins. Scenes: `animal_view`, `animal_terrain_view`, `animal_demo_view`, `player_deer` (`camera` false, `marks`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | emplace, get, create_entity | Host: skin entities and chequer tiles created and placed every frame. |
| [`Animal`](../components/Animal.md) | **W** (write) | emplace | Host skin entity: species index. |
| [`AnimalPose`](../components/AnimalPose.md) | **RW** (readwrite) | emplace, get | Host: `world` joint matrices and `skin` matrices written every frame. |
| [`AnimalSkin`](../components/AnimalSkin.md) | **W** (write) | emplace | Host tag: the Animal is a ragdoll's drawn skin. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Host chequer tiles (box primitive). |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | Every world (skins), the viewed one. |
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | find | World context: `built`, `body`, segment `position`/`rotation`, `origin_velocity`, `tick`, `decisions`, `params.fall_height`, `cumulative_reward`, `groundUnder`, `trunkHeight`; `command` (WalkCommand) written by the orders. |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | get | World context of the viewed world: `reward`. |
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | emplace, find | Via `animalLibrary(reg)`: emplaced and loaded once; species lookup and `skinMatrices`. |
| [`FrameClock`](../components/FrameClock.md) | **R** (read) | find | Frame number for the CSV log. |
| [`Camera`](../components/Camera.md) | **W** (write) | get | Position, yaw, pitch when `camera`. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Box primitive for the chequer; `load` adds the model to its cache (and creates its model entity) on first use. |

## Side effects

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `player_deer` | host.pre |

## Tests

- `AA.*` (`tests/unit/animal_agents.cpp`) cover the bodies and agents; the view is used by `tools/animal_video.py`, `tools/animal_orders_video.py`.

## See also

- [docs/physical-agents/reports/animal-agents.md](../../physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../animals.md)

