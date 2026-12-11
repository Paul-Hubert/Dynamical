---
title: "AnimalShow"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/animal_lineup.h:24"
registered_as: ""
---
# AnimalShow

On an animal of the lineup (scene `animals_test`): the clips it plays one after the other.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/animal_lineup.h:24`](../../../src/logic/animals/animal_lineup.h#L24) |

## Description

`AnimalLineup` builds the list at init from its `clips` param (the plain role clip of the asked kind first) and each tick, when `left` runs out, plays the next one: a looping clip is held a whole number of cycles near `seconds`, a one-shot clip its duration + 0.5 s.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `clips` | `std::vector<int>` | empty | clip indices of the species; empty: the bind pose |
| `at` | `size_t` | 0 | index of the current clip in `clips` |
| `left` | `float` | 0 | seconds of the current clip left |

## Lifecycle

Emplaced by `AnimalLineup` at init next to `Transform` and `Animal`; lives as long as the entity.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AnimalLineup](../systems/AnimalLineup.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **RW** | emplace, view | clip list, index and time left |

## Side effects of those systems

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

