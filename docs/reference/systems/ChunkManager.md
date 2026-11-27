# ChunkManager

| | |
|---|---|
| Class | `dy::ChunkManagerSys` (`src/logic/systems/chunk_systems.h`, `src/logic/systems/chunk_systems.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after the systems that move the cameras (`PlayerControl`, `VRControl`, `CameraWalk` ...) and before `ChunkGenerator` |

## Purpose

Streams the marching cubes world: it keeps one chunk entity (`ChunkC`) for every chunk whose centre is within the view
distance of a load centre, and tags the chunks that left the range so that the renderer destroys them. It does no
generation and no meshing itself.

## Behaviour

**preinit**: emplaces the `ChunkMap` context variable (empty).

**tick**:

1. View distance: `Settings::view_distance` when the `Settings` context variable exists (dynamical), else
   `Settings::default_view_distance` (768 world units) in headless runs.
2. Load centres: the desktop `Camera` position when the context has one, and the `VRRig` position when both `VRInput`
   and `VRRig` exist and `VRInput::session_running` is true. Without any centre the tick returns at once (nothing is
   loaded or unloaded).
3. Unloading: for every entry of `ChunkMap`, the squared distance from the chunk's `center()` to the nearest centre is
   compared with `(view_distance + chunk::length)²` (one chunk, 256 m, of hysteresis so that chunks on the edge do not
   flicker). A chunk beyond gets `ChunkDestroying` (`emplace_or_replace`) and is erased from the map.
4. Loading: for each centre, every chunk position within `ceil(view_distance / 256)` chunks on each axis around the
   centre's chunk is visited; positions already in the map are skipped, positions whose chunk centre is farther than
   `view_distance` are skipped, and the rest get a new entity with `ChunkC(pos)`, recorded in the map.

Invariants: `ChunkMap` holds exactly the chunks that are not `ChunkDestroying`; an entity is created at most once per
position while it stays in range. A chunk that leaves the range and comes back gets a new entity (the old one is still
being destroyed).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `ChunkMap` | context | RW | emplace (preinit), insert / erase |
| `Settings` | context | R | find |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `ChunkC` | component | RW | get (centre of known chunks), emplace on new entities |
| `ChunkDestroying` | tag | W | emplace_or_replace |

## Side effects

- Creates chunk entities (only `ChunkC` on them).
- Destroys nothing: `TerrainSys` (renderer, host post) destroys `ChunkDestroying` entities once no worker still writes
  to them (`ChunkGenerating` absent) and frees their GPU slot later.

## Interactions

- `ChunkGenerator` picks up chunks with `ChunkC` and no lifecycle tag.
- `TerrainColliders`, `Forest`, `VegetationScatter`, the renderer's passes and the ground queries read `ChunkMap` to
  find a chunk entity by position.
- In headless worlds (no `Camera`), it loads nothing.

## Tests and scenes

No dedicated unit test; covered by the base scene list test `T2.4` (`tests/unit/base_scene.cpp`) and by the captures
of every terrain scene (`tests/capture/*.capture.json`), which wait for chunks to be generated and meshed.
