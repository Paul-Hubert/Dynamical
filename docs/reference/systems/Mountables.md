# Mountables

`MountablesSys` · [`src/logic/player/mount.cpp`](../../../src/logic/player/mount.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Makes animals rideable. Animals of the listed species (library `Animal` entities and `AnimalBotProxy` entities) get a `Mountable` measured on the species' skin: the saddle on top of the back, the joint that carries it, the box of the trunk, the speeds a rider asks. While a `Rider` is within range, each mountable gets a kinematic collider entity that follows it, which is what a player bumps into and touches to get on.

## Behaviour

**Constructor.** `species` is an array of library ids, or a single string; default `["horse"]`. Reads `range`, `walk`, `run`.

**preinit.** Creates the storages of `Mountable`, `MountCollider`, `Rider`, `Animal`, `AnimalPose`, `AnimalBotProxy`, `AnimalSkin`, `Transform`; connects to `on_destroy<Mountable>`.

**tick.**
1. Whether a library species is wanted is decided once per species (by id in `species`).
2. **New mountables.** Each `Animal` without `Mountable` and without `AnimalSkin` (a ragdoll's drawn skin is not ridden; its proxy is) of a wanted species gets the species' shape. Each `AnimalBotProxy` without `Mountable` whose `species` is wanted gets the shape with `walk_speed = proxy.walk_speed`, `run_speed = max(proxy.top_speed, proxy.walk_speed)` (what its policy was trained on) and `joint = -1` when the proxy has no `AnimalPose`. A species whose shape fails is never wanted again.
3. **Shape of a species** (computed once, cached):
   - loads the species' geometry from the library directory (a failure logs a warning);
   - fore and hind hips from `analyseGait` on its walk clip, when valid and more than 0.1 x length apart; else +-0.2 x length around the middle;
   - saddle z = 60% of the way from the hind to the fore hips; saddle y = the highest skin vertex within a band of `max(0.06 x length, 0.04)` in z and 0.3 x width of the middle line (0.75 x height when that is under 0.2 x height);
   - joint = the joint with the most skin weight over 0.8 x saddle height near the middle line; `joint_local` = the saddle in its bind frame;
   - trunk box: centre (0, 0.74 x top, mid of the hips +- 0.1 x length), half extent (half width of the skin above half the saddle height, clamped to 0.08 .. 0.6 x width; 0.24 x top; half the hips span + 0.1 x length);
   - `walk_speed = walk x` the walk clip's speed (or 0.6 x length when the clip says under 0.05); `run_speed = max(run x` the run clip's speed (else the trot's), `1.6 x walk_speed)`;
   - logs the saddle height, joint and speeds.
4. **Colliders.** A mountable is near when it has a rider or any `Rider` with a `Transform` is within `range` of it. Near without a collider: creates an entity with `Transform`, `MountCollider` (mount), `Ungrabbable` and a kinematic box `RigidBody` (half extent x the animal's `scale.y`, friction 0.4, restitution 0). Not near with a collider: destroys the collider entity. A stale collider handle is cleared.
5. Every collider's `Transform` is set to the animal's position + rotation x (`centre` x scale) and the animal's rotation; `RigidBody` moves the kinematic body to it.

**on_destroy\<Mountable\>.** Destroys its collider entity.

**finish.** Disconnects the signal. Colliders stay.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `species` | `["horse"]` | library ids that can be ridden (array or one string) |
| `range` | `40` | m from a rider within which a mountable has a collider |
| `walk` | `2` | walk speed asked = this x the walk clip's speed |
| `run` | `2.4` | run speed asked = this x the run (or trot) clip's speed, at least 1.6 x walk |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Animal](../components/Animal.md) | read | tick | species |
| [AnimalSkin](../components/AnimalSkin.md) | read | tick | excluded |
| [AnimalBotProxy](../components/AnimalBotProxy.md) | read | tick | species, policy speeds |
| [AnimalPose](../components/AnimalPose.md) | read | tick | whether a proxy rides on a joint |
| [Mountable](../components/Mountable.md) | create, readwrite, observe | preinit, tick, signal | the shape; `collider` |
| [Rider](../components/Rider.md) | read | tick | riders' positions |
| [Transform](../components/Transform.md) | create, read, write | tick | animals and riders read; colliders created and placed |
| [MountCollider](../components/MountCollider.md) | create, destroy | tick, signal | on the collider |
| [Ungrabbable](../components/Ungrabbable.md) | create | tick | colliders are not grabbed or picked up |
| [RigidBody](../components/RigidBody.md) | create, destroy | tick, signal | kinematic trunk box |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, read | tick | `animalLibrary(reg)`, emplaced if missing: entries, species, geometry |

## Side effects

- Reads animal geometry files once per wanted species.
- Creates and destroys collider entities (their Jolt bodies are made and removed by `RigidBody`).
- Logs one line per species shape (info) and load failures (warning).

## Order and dependencies

- Before `RigidBody` (the colliders' bodies are made the same frame, and kinematic bodies follow their `Transform`).
- After the animal systems that place the animals this frame (`AnimalAnimation`, `AnimalGait` in `player_horse`; `AnimalBotSteer` makes the proxies in `player_deer`).
- `Mounting` finds animals through the colliders; `MountSteering` and `RiderSeat` read `Mountable`.
- Scenes: `player_horse`, `player_deer`.

## Tests

`MOUNT.2` to `MOUNT.5` in `tests/unit/mount.cpp` (`RidingWorld` runs it with default params on a hand-made `Mountable`); `HERD.2` in `tests/unit/animals.cpp` (a herd member of a wanted species gets a `Mountable`).
