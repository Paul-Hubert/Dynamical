# src/train

The headless training host `dynamical_train` (deployed as `TrainingEnv.exe`, because the trainer globs `<path>.exe`). It runs a scene's worlds as fast as the CPU allows, with no frame loop, and serves them to `mlagents-learn` over the ML-Agents protocol. It also evaluates policies, records demonstrations and benchmarks the worlds. Design: [docs/physical-agents/simulation.md](../../../../physical-agents/simulation.md) (training host), [mlagents-bridge.md](../../../../physical-agents/mlagents-bridge.md), [docs/action-agents.md](../../../../action-agents.md) (several agents in a world).

Built as `dynamical_train_core` (with `DYNAMICAL_TRAIN`), linked by the `dynamical_train` executable ([`src/train_main.cpp`](../../../../../src/train_main.cpp)) and the protocol tests. It links `dynamical_onnx` when `DYNAMICAL_ONNX` is on (`mode=eval`). It has no systems and no components of its own.

## Files

| File | Content |
|---|---|
| [`train_args.h`](../../../../../src/train/train_args.h) / [`.cpp`](../../../../../src/train/train_args.cpp) | `TrainArgs`: the Unity-style flags the trainer passes (`-nographics`, `-batchmode`, `--mlagents-port <p>`, `-logFile <f>`, `-envParamsOut=`, `-envParams=`, `-gitSha=`, `-set:<name>=<value>`). Everything else goes in `rest`, parsed as [`RunArgs`](../scene/README.md#command-line) |
| [`train_host.h`](../../../../../src/train/train_host.h) / [`train_host.cpp`](../../../../../src/train/train_host.cpp) | `TrainHost::run()` dispatches on `mode`: `train` (default), `null`, `bench`, `record-demo`, `eval`, `signals`. Also `serve()` (handshake, then RESET / STEP / QUIT), the environment parameters (`loadEnvParams`, `writeEnvParams`, `pushEnvParams`), the walker eval and the demo recorder |
| [`animal_host.cpp`](../../../../../src/train/animal_host.cpp) | The physical animals' side of `TrainHost`: `animalWorlds()`, demo problems and checks (`var.checks`), replays, `evalAnimals()` |
| [`sandbox_host.cpp`](../../../../../src/train/sandbox_host.cpp) | The sandbox's side: `sandboxWorlds()`, `evalSandbox()` (`var.seconds`, `var.out`, `var.replay`: `<prefix>.sandbox.json/.bin` ten frames a second and `<prefix>.grass.bin`), `signals()` |
| [`environment.h`](../../../../../src/train/environment.h) | `TrainerEnvironment`: `reset()`, `step(input)`, `write(output)` |
| [`worlds_env.h`](../../../../../src/train/worlds_env.h) / [`.cpp`](../../../../../src/train/worlds_env.cpp) | `WorldsEnvironment`: the agents of the scene's worlds, by behaviour |
| [`null_env.h`](../../../../../src/train/null_env.h) / [`.cpp`](../../../../../src/train/null_env.cpp) | `NullEnvironment`: the contract with no worlds (N agents of `HeidelBotBehavior`, zero observations of 138 x 2, 120 actions, truncation after `episode_decisions`). It measures the trainer's own ceiling |
| [`env_params.h`](../../../../../src/train/env_params.h) / [`.cpp`](../../../../../src/train/env_params.cpp) | `EnvParamStore`: precedence `-set:` > the trainer's live value > the `-envParams=` file |
| [`env_params_file.h`](../../../../../src/train/env_params_file.h) / [`.cpp`](../../../../../src/train/env_params_file.cpp) | `writeEnvParamsFile`: Unity's `envparams.txt`, a `# run= behavior= written= sha=` header then `name value` lines in order, round-trippable floats, written to a temporary file and renamed over |
| [`process_control.h`](../../../../../src/train/process_control.h) / [`.cpp`](../../../../../src/train/process_control.cpp) | Stop flag: on Windows a console control handler for CTRL_C, CTRL_BREAK and CTRL_CLOSE (which waits 3 s); the loops poll it and exit 0 |

## How a training run goes

1. `main` installs the stop handler and parses the flags. It opens the log file. It loads the scene with `allow_renderer = false` (a `renderer` block is refused, as is a system that needs the renderer), from `resources` next to the executable. The default scene is `walker_train`, or `null` for `mode=null`. It writes `scene.resolved.json` next to the log file.
2. `TrainHost::run` loads `-envParams=` and `-set:` (a missing file is fatal) and writes `envparams.txt` once.
3. `mode=train` (`agents()`) needs a port and `WorldsEnvironment::check`:
   - the scene has worlds
   - every world has an agent (an `AgentIO` context variable with a behaviour, `AgentsReset`, or `AgentIO` components)
   - the agents of a behaviour share a layout
   - every world has the same decision period
4. `serve()` connects (`MlAgentsClient::initialize`, a 60 s timeout for the first answer) and announces the capabilities (hybrid actions, variable length observations, multi-agent groups, ...). The trainer's seed arrives in the handshake. `ScenarioRunner::restart(seed)` rebuilds the worlds from it (worldSeed(seed, index)), `pushEnvParams()` writes `AgentEnvParams` into every world, and a `WorldsEnvironment` is made.
5. Loop:
   - side channel messages: float environment parameters become live values, are re-pushed and rewritten in `envparams.txt`; sampler and engine-config messages are logged and ignored
   - `QUIT`: exit 0
   - `RESET`: `env->reset()`
   - `STEP`: `env->step()`
   - then `env->write()` and `exchange()`

   A trainer header other than 200, or a stop request, exits 0. A lost connection or a malformed STEP exits 2.

### WorldsEnvironment

- **Agents.** The `AgentIO` context variable of a world (id = world index, asks every window), and every entity with an `AgentIO` component. Ids are given from `worldCount()` upwards, the first time a component is gathered, and kept by the entity over its episodes.
- **gather()**, after each window: collects, in world then entity order, the context agent and the components that are `requested` or `done`. It clears `requested` and files them under their behaviour's `pending`. A layout different from the behaviour's first agent is an error.
- **step(input)** first checks that each behaviour got exactly one action per agent that was sent and was not done. It writes `action` and `discrete` (checking sizes and branch ranges) and zeroes those of done agents. It then runs `ScenarioRunner::step(period)` on its own executor (`threads` workers) and gathers, until some agent is pending. After 100000 empty windows it fails. This is how Unity behaves too: it only talks to the trainer when an agent asks or ends.
- **write(output)** writes one `AgentInfoProto` per pending agent: id, reward, done, `max_step_reached = done && truncated`, the vector observation under `sensor_name`, then each sensor (a buffer is `[rows, size]` with dimension properties 4, 1). It sends the brain parameters of a behaviour with its first output. It averages the stats per key and window into one stats side channel message. A component's stats are cleared once sent.
- **reset()** sets `reset_requested` on context agents and `AgentsReset::requested` on every world, runs `fixed_observe_only()` on each world (fresh observations without stepping) and gathers.

### Other modes

- `bench`: `ticks` (default 600) ticks of every world on `threads` workers. Logs ticks/s and world-ticks/s.
- `null`: `NullEnvironment` with the scene variables `agents` and `episode_decisions`.
- `record-demo`: one world. It steps windows and writes a `.demo` file (`var.out`): a 33-byte metadata header, the brain parameters, then one length-prefixed `AgentInfoActionPairProto` per recordable decision with zero actions, until `var.decisions` and the episode in progress are done. For animals it also writes checks (`var.checks`) and a replay (`var.replay`).
- `eval`: dispatches to one of three:
  - sandbox worlds (a `Sandbox` context variable): `evalSandbox`
  - animal worlds (an `AnimalBot` context variable): `evalAnimals`
  - otherwise the human walker's `eval`: `var.model` through a `PolicyHandle` in every world, `var.episodes`, `var.out` summary, optional `var.replay`, `var.legs` CSV, `var.cot_out`
- `signals`: logs `sandboxSignalNames()`, what a reward file can read.

## Registry access (infrastructure)

`WorldsEnvironment` and `TrainHost` are listed as consumers in [`_data/sandbox-ml-scene.json`](../../../_data/sandbox-ml-scene.json). They touch:
- [AgentIO](../../../components/AgentIO.md) (context and components)
- [AgentsReset](../../../components/AgentsReset.md)
- [AgentEnvParams](../../../components/AgentEnvParams.md) (created and written in every world)
- [PolicyHandle](../../../components/PolicyHandle.md) (eval)
- [WorldClock](../../../components/WorldClock.md)
- [Sandbox](../../../components/Sandbox.md), [SandboxAnimal](../../../components/SandboxAnimal.md), [AnimalBot](../../../components/AnimalBot.md), [HumanBot](../../../components/HumanBot.md), `AnimalWalkState`, `AnimalDemoChecks` (eval and demo summaries)

## Around it

- Speaks the protocol through [src/mlagents](../mlagents/README.md).
- Runs the scenes through [src/scene](../scene/README.md) (`ScenarioRunner`).
- Runs policies through [src/onnx](../onnx/README.md) in eval.
- Tools that launch it: `tools/train_*.py`, `tools/sandbox_round.py`, `tools/animal_eval.py`, `tools/sandbox_video.py`.

## Tests

In [tests/protocol](../../../../../tests/protocol):
- `P3.1`, `P3.3`, `P3.5` and the env params precedence test in `null_env.cpp`
- `P3.4` in `ctrl_c.cpp`
- `SR.9`, `SR.10` in `sphere_env.cpp`
- `MA.1` to `MA.5` in `multi_env.cpp`: pursuit and `sandbox_train` with `MockTrainer`
