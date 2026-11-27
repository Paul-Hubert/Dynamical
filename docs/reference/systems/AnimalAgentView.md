# AnimalAgentView

| | |
|---|---|
| Class | `dy::AnimalAgentViewSys` (`src/view/animal_view.h`, `src/view/animal_view.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `world` (int, 0): the world followed and shown in the panel; `distance` (2.4, in sizes = max(length, height)); `height` (0.5, in heights); `azimuth` (70°: from behind the commanded heading); `camera` (true); `mesh` (true: draw the skinned mesh of every world); `spacing` (0: as `WorldView`'s grid); `orders` ([[seconds, speed, radius], ...] or the same as a JSON string, scene variables are strings: commands replacing the draws; speed in walk speeds, radius in lengths, > 0 left, < 0 right, 0 straight; speed 0: back to the draws); `marks` (0 m: a chequer of this size on the ground around the animal); `log` ("": a CSV file, one line a frame) |
| Runs | host pre, after `WorldStepper`; scenes `animal_view`, `animal_demo_view`, `animal_terrain_view`, `player_deer`. These scenes list the `animals` pass and no `AnimalAnimation`: this system writes the poses |

## Purpose

The viewer of the physical animals (docs/physical-agents/reports/animal-agents.md): the skinned mesh of the library
follows the ragdoll of each world, a camera follows one of them, a panel shows its command, speed and episode, and
optional scripted orders drive the viewed animal for videos (`tools/animal_orders_video.py`).

## Behaviour

- **Constructor**: reads the params; `orders` parsed from a string with `nlohmann::json::parse` when given as one.
- **preinit**: creates the host storages of `Animal`, `AnimalPose`, `Transform`; `animalLibrary(reg)` loads the
  animal library into the `AnimalLibrary` context variable if it is not there (logs what it found).
- **tick** (returns without `Worlds`):
  1. With `mesh`, for each world whose `AnimalBot` context variable is `built`: on first sight finds the species of
     `AnimalBody::species` in the library (a missing species marks the world failed, nothing drawn), computes the
     `AnimalBodyBind` and creates a host entity with `Transform`, `Animal` (species index), `AnimalPose` and the tag
     `AnimalSkin`. Every frame: `skeletonFromSegments` gives joint matrices from the ragdoll segments
     (`AnimalBot::position`, `rotation`), taken relative to the trunk; `skinMatrices` fills `AnimalPose::skin`; the
     entity's `Transform` is the trunk + the world's `WorldViewSys::gridOffset`.
  2. For the followed world (returns when out of range or not built):
     - `orders`: the tour time advances with `WalkCommand::time` (it runs on through falls). The current order with a
       speed sets `wanted_speed = speed * walk_speed`, `wanted_turn = ±1 / (|radius| * length)` (0 straight), `until`
       = never, and at the start of an episode (time < 0.05 s) the current speed and turn too. An order of speed 0
       gives the draws back (`until = time`).
     - `marks`: on first use creates 800 host box entities (`Transform`, `ModelRenderable` of the box primitive, grey);
       each frame lays the dark squares of a 40 x 40 chequer of `marks` m cells on the ground under the trunk
       (`AnimalBot::groundUnder`).
     - `log`: opens the file once and writes the header, then a flushed line a frame: frame (`FrameClock`), tick,
       command time, order, speed, turn, wanted speed and turn, yaw, trunk x z, velocity x z, trunk height share, walk
       speed, length.
     - `camera`: the focus snaps to the trunk on the first frame or when more than `3 size + 3` m away, else eases
       (rate 6 /s); the view heading eases toward `WalkCommand::yaw` (0.6 /s); eye from behind the heading swung by
       `azimuth`, `distance * size + 0.5` m away and `height * body.height + 0.1` above the point half a body height
       over the ground. Writes `Camera`.
     - Panel "Animal": species, bodies, mass, tick, decisions, command, speed, trunk height, reward (world `AgentIO`,
       required) and the episode's cumulative reward.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `AnimalBot` | context | RW | world `ctx().find`: body, segments, ground; `command` written with `orders` |
| `AgentIO` | context | R | world `ctx().get`: reward |
| `AnimalLibrary` | context | RW | `animalLibrary(reg)`: emplaced and loaded if missing, then `find` / `species` |
| `Animal` | component | W | storage in preinit, `emplace` |
| `AnimalPose` | component | RW | storage, `emplace`, `get` and written every frame |
| `AnimalSkin` | tag | W | `emplace`: the animal is a ragdoll's drawn skin |
| `Transform` | component | RW | storage, `emplace`, `get` (skins and chequer tiles) |
| `ModelRenderable` | component | W | `emplace` on the chequer tiles |
| `ModelManager` | context | RW | `ctx().get`: `load` of the box primitive (with `marks`) |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `FrameClock` | context | R | `ctx().find`: frame number for the log |
| `Camera` | context | W | `ctx().get` |

## Side effects

- One host entity per world with a built animal (skin), 800 tile entities with `marks`; none destroyed (no finish).
- Reads the animal library (metadata, species meshes through `AnimalLibrary::species`).
- Writes the `log` CSV every frame.
- One ImGui window.

## Interactions

- After `WorldStepper` (this frame's ragdoll). `AnimalPass` draws the `Animal` + `AnimalPose` entities; `AnimalSkin`
  keeps `AnimalAnimation` / `AnimalGait` off them where those run (`player_deer`). `WorldView` draws the ragdoll shapes
  when the scene asks for it.
- The world's `AnimalTask` and the observation read the command written by `orders` as their own.

## Tests and scenes

`AA.*` (`tests/unit/animal_agents.cpp`) cover the bodies and agents it shows, not the view; the view is used by
`tools/animal_video.py`, `tools/animal_orders_video.py`, and the `player_deer` capture (`tests/capture/player_deer.capture.json`).
