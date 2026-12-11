---
title: "src/logic"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/`

The simulation's ECS layer: plain-data components, the System base class and SystemSet, and the systems of every feature (terrain, sky, vegetation, grass, lighting data, agents, animals, players, sandbox, settings).

## How it fits together

No source file sits directly in this folder; each subfolder is a feature:

- `components/`: shared components and context variables (`Transform`, `RigidBody`, `Camera`, `RenderSettings`, `VRRig`/`VRInput`...).
- `systems/`: `System`, `SystemSet` (pre / post / fixed lanes, Act/Observe phases), the chunk streaming and generation systems, `BoxDrop`.
- `terrain/`: chunk layout and tags, `TerrainGenerator` (density function), CPU marching cubes, ground curvature, soil patches, ground relief.
- `sky/`: the `Sky` (time of day) and `Torch` systems and the sky light model.
- `vegetation/`: the vegetation library, forests (`ForestField`, `Forest`), test scattering and lineup.
- `settings/`: `Settings` (config file) and graphics levels.
- `grass/`, `lighting/`, `agents/`, `animals/`, `player/`, `sandbox/`: grass baking and species, lighting data, physical agents and gaits, animals and herds, physical players and riding, action agents (documented in their own folder pages).

Data flows through the registry: host systems run once per frame in the order the scene lists them (`host.pre`, then `host.post` after the renderer prepared), world systems in each world's fixed lane. Systems are created by name from the registry (`scene/system_registry.cpp`).

## Files

| File | Role |
|---|---|

## Subfolders

- [`agents/`](src__logic__agents.md): The physical agents of the training worlds: the HumanBot walker on Jolt (ragdoll, act / observe systems, rewards, energy books), the kinematic walk that records its demonstrations (procedural gait + F
- [`animals/`](src__logic__animals.md): The animals of the Tautavel library in the engine, in two families. **Kinematic animals** (host registry): an `Animal` plays baked clips (`AnimalAnimation`), a procedural walk bends and plants them (`
- [`components/`](src__logic__components.md): Plain-data components and context variable types shared across the engine: transforms, rigid bodies and grounds, the desktop camera, VR state, render settings, frame clock, point lights, model referen
- [`grass/`](src__logic__grass.md): The CPU side of the grass (in dynamical_sim, no registry access): plant tile models of ten kinds, the ray baker and its file format, the CPU mirror of the shader lookup, texture packing (BC1/BC4), the
- [`lighting/`](src__logic__lighting.md): The CPU part of the irradiance probes, without GPU or registry: probe constants, classification of a chunk's probes, the L1 probe light, Fibonacci directions and the brick atlas allocator.
- [`player/`](src__logic__player.md): The physical players ported from Unity Dynamical (GenericPlayer, FPSPlayer, VRPlayer, Hand, Grabber, Thrower, GenericPlayerInput) and riding: a player is an entity with a dynamic capsule RigidBody at 
- [`sandbox/`](src__logic__sandbox.md): The sandbox of action agents (docs/action-agents.md): deer, wolves (and hunters) living in one physics world, each animal a ragdoll with a walker agent and a mind agent, under rules of life (energy, h
- [`settings/`](src__logic__settings.md): dynamical's persistent Settings (config.7.json, key=value overrides) and the graphics levels of resources/graphics.json.
- [`sky/`](src__logic__sky.md): Time of day and the light of the sky: the Sky context variable, the Sky and Torch systems, and the sun/moon/sky-light model mirrored by the shaders.
- [`systems/`](src__logic__systems.md): The System base class and SystemSet scheduler, plus the chunk streaming/generation systems and the BoxDrop world init system.
- [`terrain/`](src__logic__terrain.md): The marching cubes world on the CPU side: chunk layout and lifecycle tags, the TerrainGenerator density function, CPU marching cubes (colliders, tests), ground curvature, soil patches and ground relie
- [`vegetation/`](src__logic__vegetation.md): The SpeedTree vegetation library and the systems that put plants in the world: forests from a world-anchored field (Forest), test scattering (VegetationScatter) and a side-by-side lineup (VegetationLi

