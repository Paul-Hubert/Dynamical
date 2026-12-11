---
title: "src/mlagents/proto/mlagents_envs/communicator_objects"
kind: folder
generated: tools/gen_reference.py
---
# `src/mlagents/proto/mlagents_envs/communicator_objects/`

The ML-Agents communicator protobuf definitions (package `communicator_objects`), vendored unchanged; compiled to C++ messages and a gRPC stub for `UnityToExternalProto`.

## How it fits together

Grouped by role:

* **Transport**: `unity_to_external.proto` (the `UnityToExternalProto` service with its single `Exchange(UnityMessageProto) returns (UnityMessageProto)` RPC), `unity_message.proto` (the envelope: header, unity_output, unity_input), `header.proto` (status 200 / 400 and message).
* **Initialisation**: `unity_rl_initialization_output.proto` (engine name, versions, capabilities, brain parameters), `unity_rl_initialization_input.proto` (seed, versions, num areas), `capabilities.proto` (feature flags such as hybrid actions and variable-length observations), `training_analytics.proto` (optional analytics the trainer sends).
* **Each exchange**: `unity_output.proto` / `unity_input.proto` (wrap the RL and initialisation parts), `unity_rl_output.proto` (agent infos per behaviour, side channel bytes), `unity_rl_input.proto` (agent actions per behaviour, command, side channel), `command.proto` (STEP, RESET, QUIT).
* **Agents and spaces**: `agent_info.proto` (reward, done, max step reached, id, observations, group), `observation.proto` (shape, compression, float data, dimension properties, observation type, name), `agent_action.proto` (continuous and discrete actions), `brain_parameters.proto` (behaviour name, action spec with branch sizes), `space_type.proto`.
* **Demonstrations**: `demonstration_meta.proto` and `agent_info_action_pair.proto` (the `.demo` file records written by `mode=record-demo`).
* **Legacy**: `custom_reset_parameters.proto`, `engine_configuration.proto` (kept for completeness; the engine configuration now arrives through a side channel).

## Files

| File | Role |
|---|---|
| [`agent_action.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/agent_action.proto) | agents and spaces: an agent's continuous and discrete actions |
| [`agent_info.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/agent_info.proto) | agents and spaces: an agent's step (reward, done, id, observations) |
| [`agent_info_action_pair.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/agent_info_action_pair.proto) | demonstrations: a recorded step with its action |
| [`brain_parameters.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/brain_parameters.proto) | agents and spaces: a behaviour's name and action spec |
| [`capabilities.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/capabilities.proto) | initialisation: protocol feature flags |
| [`command.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/command.proto) | each exchange: STEP / RESET / QUIT |
| [`custom_reset_parameters.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/custom_reset_parameters.proto) | legacy reset parameters |
| [`demonstration_meta.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/demonstration_meta.proto) | demonstrations: .demo file metadata |
| [`engine_configuration.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/engine_configuration.proto) | legacy engine configuration message |
| [`header.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/header.proto) | transport: status and message |
| [`observation.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/observation.proto) | agents and spaces: an observation tensor |
| [`space_type.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/space_type.proto) | agents and spaces: discrete / continuous enum |
| [`training_analytics.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/training_analytics.proto) | initialisation: trainer analytics |
| [`unity_input.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_input.proto) | each exchange: input wrapper |
| [`unity_message.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_message.proto) | transport: the exchanged envelope |
| [`unity_output.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_output.proto) | each exchange: output wrapper |
| [`unity_rl_initialization_input.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_rl_initialization_input.proto) | initialisation: from the trainer (seed, versions) |
| [`unity_rl_initialization_output.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_rl_initialization_output.proto) | initialisation: from the engine (name, versions, capabilities) |
| [`unity_rl_input.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_rl_input.proto) | each exchange: actions per behaviour, command, side channel |
| [`unity_rl_output.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_rl_output.proto) | each exchange: agent infos per behaviour, side channel |
| [`unity_to_external.proto`](../../../src/mlagents/proto/mlagents_envs/communicator_objects/unity_to_external.proto) | transport: the `UnityToExternalProto.Exchange` gRPC service |

