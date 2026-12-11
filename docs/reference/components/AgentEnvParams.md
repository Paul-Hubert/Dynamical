---
title: "AgentEnvParams"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/agent_env_params.h:11"
registered_as: ""
---
# AgentEnvParams

The resolved environment parameters of a world (name -> float), written by the training host between decision windows.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/agent_env_params.h:11`](../../../src/logic/agents/agent_env_params.h#L11) |

## Description

A world context variable. Absent outside training: agents then keep their params file. The HumanBot reads it at every episode reset (`applyEnvParams`, humanbot.cpp:97: rotationSpring, rotationDamper, maxTorque, torqueFactor, maxAngularVelocity, maxTargetAngularVelocity, totalMass, pushing, pushChance, pushForce, pulling, pullChance, pullForce, collisionPenalty, rewardFactor, randomTarget, randomSpeed, randomInit, randomInitChance, randomize, rootReward, headSpringReward, headDamperReward, winReward, deathPenalty, dyingHeightFactor, lifeReward, dyingReward, dieOnFall, resetOnAlive, maxDyingFrames, arcFrames, continuousSpeed, targetSpeedMin/Max, energyBonusWeight, energyScale, energySpeedEdge, energyMinSpeedFloor, energyVelocitySmoothingTau, positiveEnergyMultiplier, negativeEnergyMultiplier, torqueRateWeight, statsSettleSeconds, targetSpeed) and `applySlope` (slopeAngle, slopeRandom, slopeIncludeLevel, slopeSign, slopeCompensateSpeed, slopeFootReach, slopeLiftMargin). Booleans are values > 0.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `values` | `std::map<std::string, float>` | {} | parameter name (ML-Agents environment parameter) -> value |

## Lifecycle

Emplaced or overwritten by the training host (`src/train/train_host.cpp:110`) from the trainer's side channel; never removed.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalRewards](../systems/AnimalRewards.md), [Rewards](../systems/Rewards.md), [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | find | env params applied over the params file each episode (`applyEnvParams`, humanbot.cpp:97: rotationSpring, maxTorque, totalMass, pushing, rewards, continuousSpeed, energy*, ...), `targetSpeed` overrides the drawn speed, slope* keys in `applySlope` |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **R** | find | environment parameters over the params file |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **R** | find | through `resetAnimalBot` (`applyEnvParams`) |
| [Rewards](../systems/Rewards.md) | system | World | **R** | find | env params applied over the params file each episode (`applyEnvParams`, humanbot.cpp:97: rotationSpring, maxTorque, totalMass, pushing, rewards, continuousSpeed, energy*, ...), `targetSpeed` overrides the drawn speed, slope* keys in `applySlope` |
| [Sandbox](../systems/Sandbox.md) | system | World | **R** | find | lifeScale, walkerShare, rewardScale; the walker params through `applyAnimalEnvParams` |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **R** | find | through spawn on RESET |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/train_host.cpp:110`](../../../src/train/train_host.cpp#L110) | **W** | sets `values` from the trainer's environment parameters |
| [`src/logic/animals/animal_agent.cpp:45`](../../../src/logic/animals/animal_agent.cpp#L45) | **R** | the animal walkers' env params |
| [`src/logic/sandbox/sandbox.cpp:75`](../../../src/logic/sandbox/sandbox.cpp#L75) | **R** | sandbox env params (lifeScale, walkerShare, rewardScale) |

