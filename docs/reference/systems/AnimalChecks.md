# AnimalChecks

| | |
|---|---|
| Class | `dy::AnimalChecksSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, Every, after `AnimalSync`, before the observe systems (on the last tick of a window the snapshot is still the last decision's) |

## Purpose

Checks a recording of the kinematic walk: what the demonstrations would teach that a body cannot do.

## Behaviour

- **preinit**: emplaces `AnimalDemoChecks`.
- **tick**: nothing when the bot is not built, during the warm-up or with a restart pending. Per tick:
  - `ticks++`; the furthest any joint is outside its limits (`limitExcess` of `jointAngles`) and which joint; ticks
    with a joint more than 0.5 degree outside.
  - The lowest point of any segment over the hard ground (negative: under it) and which segment.
  - `fallen()` as the fall test would see it: `falls`, cause, segment.
  - With a ready `AnimalWalkState`: the stretch (how far a segment's origin is from where its parent's joint anchor
    holds it), and the horizontal speed of every planted foot's segment (planted at least 0.05 s); every 256 ticks,
    once 64 samples exist, `foot_slide` = their 99th percentile.
- On the last tick of each decision window:
  - Recorded decisions add the progress along the commanded direction and the distance asked (overall and for the
    walk); between walks, the worst `|progress / commanded - 1|` of the walk is kept as `speed_error`.
  - The observation frame (`observeAnimal`) against the previous decision's: the largest change of an axis and of a
    velocity (and their segments), decisions where an axis changed by over 0.6, heading flips over 60 degrees.
  - `decisions++`, decisions per command kind, distance covered while the command stood.
- `AnimalDemoChecks::json()` is what `src/train/animal_host.cpp` reports (`animal_demo` check runs).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalDemoChecks` | context | RW | emplace in preinit; get |
| `AnimalBot` | context | R | ctx get |
| `AnimalWalkState` | context | R | ctx find, optional |
| `WorldClock` | context | R | ctx get |

## Side effects

None.

## Interactions

Reads what `AnimalGaitPlayer` played and `AnimalSync` copied.

## Tests and scenes

`AA.6` (limits hold on every tick, no heading flip, the speed the reward measures is the commanded one), `AA.7`,
`AA.11` (`tests/unit/animal_agents.cpp`).
