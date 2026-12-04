# AnimalAgentView

`AnimalAgentViewSys` · [`src/view/animal_view.cpp`](../../../src/view/animal_view.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The view of the physical animals (docs/physical-agents/reports/animal-agents.md): the library's skinned mesh follows the ragdoll of each world (joints that are bodies take their body's pose, the others ride on it as the animal stands), a camera follows one animal, and a panel shows its command, speed and episode. It can replace the viewed animal's drawn commands by scripted orders, lay a chequer on the ground to see it move, and log a CSV line per frame for `tools/animal_orders_video.py`. The scene lists the `animals` pass and no `AnimalAnimation`: this system writes the poses.

## Behaviour

**Constructor**: reads the parameters. `orders` is a JSON array of `[seconds, speed, radius]` or the same as a string (a scene variable); an empty string means none.

**preinit**: makes sure the host storages of `Animal`, `AnimalPose` and `Transform` exist, and calls `animalLibrary(reg)`, which emplaces and loads the `AnimalLibrary` (logs how many animals, or a warning when the library is missing).

**tick** (nothing without `Worlds`):
1. With `mesh`: for each world whose `AnimalBot` (world context variable) is built, the first time: finds the species of `body.species` in the library (if absent, the world is marked failed and never tried again), binds the body to the skeleton (`animalBodyBind`), and creates a host entity with `Transform`, `Animal` (species index), `AnimalPose` and `AnimalSkin`. Every frame: the joint matrices from the ragdoll's segment positions and rotations (`skeletonFromSegments`), moved to the trunk's origin, skin matrices from the species; `Transform` at the trunk + the world's grid offset (`WorldViewSys::gridOffset` with `spacing`).
2. The rest concerns world `world` (nothing if out of range or its bot is not built).
3. Orders: the tour time advances with `command.time` (it keeps running across a fall: the next episode picks up where it was). The current order is the one whose cumulated seconds contain it (the last one holds). Speed > 0: `wanted_speed` = speed x body walk speed, `wanted_turn` = ±1 / (|radius| x body length) (0 for radius 0, > 0 left), `until` = never; at an episode's start (`command.time` < 0.05) `speed` and `turn` jump to them. Speed 0: `until` = now, so the task draws a command as in training.
4. `marks` > 0: 800 tile entities (`Transform`, `ModelRenderable` box, grey-green) made once; every frame they are laid as a chequer of `marks`-metre squares, 40 x 40 cells, fixed to the world, around the trunk at the ground height under it.
5. `log`: opens the file once (truncated) with a header `frame,tick,time,order,speed,turn,wanted_speed,wanted_turn,yaw,x,z,vx,vz,trunk,walk_speed,length`, then one flushed line per frame (frame from `FrameClock`).
6. `camera`: the focus eases after the trunk (6/s; jumps when it is more than 3 sizes + 3 m away), the view heading after `command.yaw` (0.6/s); eye `distance` x size + 0.5 m from the aim point, swung `azimuth` degrees from behind the heading, `height` x body height + 0.1 m above it; the aim point is half a body height over the ground under the trunk.
7. Window "Animal": species, bodies, mass, tick and decisions, command speed (and as a share of the walk speed), turn, actual speed, trunk height (and the fall height), reward from the world's `AgentIO` and episode return.

Entities it creates are never destroyed (no finish).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world followed and commanded |
| `distance` | 2.4 | camera distance, in sizes of the animal (max of length and height) |
| `height` | 0.5 | camera height, in body heights |
| `azimuth` | 70 | degrees from behind the commanded heading |
| `camera` | true | follow with the desktop camera |
| `mesh` | true | draw the skinned meshes |
| `spacing` | 0 | world grid spacing, as WorldView's |
| `orders` | none | `[[seconds, speed, radius], ...]` or a string of it: speed in walk speeds, radius in body lengths (> 0 left, < 0 right, 0 straight); speed 0: drawn as in training |
| `marks` | 0 | metres: a chequer on the ground around the animal |
| `log` | "" | CSV file, one line per frame |

## Components

Host registry.

| Component | Access | When | What for |
|---|---|---|---|
| [Animal](../components/Animal.md) | create | preinit, tick | storage; the skin entity's species |
| [AnimalPose](../components/AnimalPose.md) | create, write | preinit, tick | world and skin matrices for the `animals` pass |
| [AnimalSkin](../components/AnimalSkin.md) | create | tick | marks it as a ragdoll's skin |
| [Transform](../components/Transform.md) | create, write | preinit, tick | the skin's origin; the tiles |
| [ModelRenderable](../components/ModelRenderable.md) | create | tick | tiles |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, read | preinit, tick | species meshes and skeletons |
| [Worlds](../components/Worlds.md) | read | tick | |
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | each world: ragdoll state; the viewed one's command with orders |
| [AgentIO](../components/AgentIO.md) | read | tick | viewed world, required: reward |
| [FrameClock](../components/FrameClock.md) | read | tick | optional: log frame |
| [ModelManager](../components/ModelManager.md) | readwrite | tick | with marks: box primitive |
| [Camera](../components/Camera.md) | write | tick | with camera |

## Side effects

- Loads the animal library (files) at preinit and species on first use.
- Host entities: one skin per world, 800 tiles with marks; never destroyed.
- With `log`: writes a CSV file every frame.
- ImGui window "Animal".

## Order and dependencies

After `WorldStepper` (this frame's ragdolls); in player_deer it is listed before `AnimalBotSteer`, with `camera: false` (the player's view owns the camera). The `animals` render pass draws the skins. Scenes: animal_view, animal_demo_view, animal_terrain_view, player_deer (`camera: false`). Tools: `tools/animal_video.py`, `tools/animal_orders_video.py`.

## Tests

None directly (`tests/unit/animal_agents.cpp` covers the bodies and bots it shows).
