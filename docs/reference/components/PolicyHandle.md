---
title: "PolicyHandle"
kind: context
generated: tools/gen_reference.py
header: "src/onnx/policy_runner.h:55"
registered_as: ""
---
# PolicyHandle

World context variable: the policy the world's Policy system runs on its AgentIO.

| | |
|---|---|
| Kind | context |
| Header | [`src/onnx/policy_runner.h:55`](../../../src/onnx/policy_runner.h#L55) |

## Description

Either `runner` (PolicyRunner: one vector observation, continuous actions) or `agent` (AgentPolicy: sensors and discrete branches). Built by `makePolicyHandle` from the agent's layout. Replacing it swaps the policy at the next decision.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `runner` | `std::shared_ptr<PolicyRunner>` | null | single-vector model |
| `deterministic` | `bool` | true | mean action instead of sampled |
| `agent` | `std::shared_ptr<AgentPolicy>` | null | any-layout model; dropped by Policy on a layout error |

## Lifecycle

Inserted by ModelWatcher (viewer), by TrainHost::eval / evalAnimals, or by tests; never created by the world itself.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [ModelWatcher](../systems/ModelWatcher.md) |
| **RW** readwrite | [Policy](../systems/Policy.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ModelWatcher](../systems/ModelWatcher.md) | system | Host | **W** | insert_or_assign | world: the loaded policy, in every world of the feed |
| [Policy](../systems/Policy.md) | system | World | **RW** | find | runner / agent policy; `agent` reset on error |

## Side effects of those systems

### [ModelWatcher](../systems/ModelWatcher.md)

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

### [Policy](../systems/Policy.md)

- ONNX Runtime inference on the CPU
- Logs an error when the agent policy does not fit

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/train_host.cpp:266`](../../../src/train/train_host.cpp#L266) | **W** | mode=eval: one PolicyRunner for every world |
| [`src/train/animal_host.cpp:109`](../../../src/train/animal_host.cpp#L109) | **W** | mode=eval on animal worlds |

