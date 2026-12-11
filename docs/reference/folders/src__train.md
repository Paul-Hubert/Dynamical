---
title: "src/train"
kind: folder
generated: tools/gen_reference.py
---
# `src/train/`

The headless training host `dynamical_train` (output name `TrainingEnv`, `src/train_main.cpp`): connects to the ML-Agents trainer over gRPC, steps the scene's worlds as fast as the CPU allows, and exchanges observations, rewards and actions; also the bench, null, record-demo, eval and signals modes.

## How it fits together

**Start-up** (`src/train_main.cpp`): installs the stop handler (CTRL_C / CTRL_BREAK / CTRL_CLOSE set a flag the loops poll), parses the Unity-style flags the trainer passes (`parseTrainArgs`: `--mlagents-port`, `-logFile`, `-envParamsOut=`, `-envParams=`, `-set:<name>=<value>`, `-gitSha=`; everything else is `key=value` run arguments), opens the log file, optionally starts the profiler, registers the simulation systems (and the policy systems with ONNX), loads the scene (`scene=`, default `walker_train`, `null` for `mode=null`) into a `ScenarioRunner` with resources next to the executable and no renderer, writes `scene.resolved.json` next to the log, then `TrainHost::run()`. The working directory is never changed and `config.7.json` never touched.

**Modes** (`TrainHost::run`, train_host.cpp:50): `train` (default) -> `agents()`, `null`, `bench` (N ticks of every world on a taskflow executor, ticks/s), `record-demo` (one world played kinematically, a `.demo` file of AgentInfoActionPairs with zero actions in the 33-byte-header layout of demo_loader.py), `eval` (sandbox worlds -> `evalSandbox`, animal worlds -> `evalAnimals`, else the human walker with a `PolicyRunner`), `signals` (prints the sandbox signal names). Environment parameters come first (`loadEnvParams`): `-envParams=` file < trainer's live values < `-set:` overrides (`EnvParamStore`); the resolved values are written to `-envParamsOut=` (Unity's envparams.txt format with the git SHA, rewritten when they change) and pushed into every world as the `AgentEnvParams` context variable (`pushEnvParams`).

**Exchange with the trainer** (`TrainHost::serve`, train_host.cpp:479): an `MlAgentsClient` on `localhost:<port>` (the trainer is the gRPC server) sends the initialisation output (name, communication 1.5.0, package 4.0.0, capabilities including hybrid actions and variable-length observations) and gets the initialisation input (seed, versions) plus the first command. The environment is then built from the trainer's seed: for `train`, `runner.restart(seed)` recreates every world seeded from it, `pushEnvParams`, and a `WorldsEnvironment`. Then a loop: read the side channel messages of the input (environment parameters: float values go live, samplers are logged; engine configuration ignored), write envparams.txt, push the values if any came; on `QUIT` exit 0; on `RESET` `env->reset()`; otherwise `env->step(input)` (a malformed input is fatal, exit 2); then `env->write(output)` and `client.exchange(output, input)`. Exit 0 on QUIT, a closed connection or a stop signal, 2 on a lost connection, 1 on bad arguments.

**How worlds are stepped** (`WorldsEnvironment`, worlds_env.cpp): agents are the world's `AgentIO` context variable (one agent per world, deciding every window, id = world index) and every entity with an `AgentIO` component (ids from `next_id`, kept by an entity over its episodes). `check` refuses scenes without agents, with mixed decision periods or with two layouts for one behaviour. `reset()` sets `reset_requested` on world agents and `AgentsReset::requested` in every world, runs only the Observe-phase systems (`SystemSet::fixed_observe_only`) so each agent produces a fresh observation without stepping, and gathers. `step(input)` first distributes the actions: for each behaviour, the trainer must send exactly one action per agent of the last output that was not done, in output order; each continuous / discrete vector is size- and range-checked and written into `AgentIO::action` / `discrete` (done agents get zeros). Then it runs decision windows - `ScenarioRunner::step(period)`, every world for `decision_period` ticks, in parallel on a taskflow executor when `threads` > 1 (`Worlds::step`: each world ticks its fixed lane, Act-phase systems on the first tick of the window, Observe-phase systems on the last) - and `gather`s after each: world agents always, component agents whose `requested` or `done` is set (their `requested` is cleared), in sorted entity order, into their behaviour's `pending` list. Like Unity, it only returns to the trainer once some agent asks or ends (at most 100000 empty windows). `write(output)` emits per behaviour one `AgentInfoProto` per pending agent (id, reward, done, max_step_reached = done and truncated, the vector observation under its sensor name, then each sensor; buffer sensors as [rows, size] with variable-length dimension properties), remembers them as `sent` with their done flags for the next step, sends the `BrainParametersProto` (continuous count, discrete branch sizes) with a behaviour's first output, and averages every `AgentIO::stats` key over the agents of the window into one stats side-channel message each (aggregation from the stat). A component's stats are cleared once sent.

**Fixtures**: `NullEnvironment` (`mode=null`) serves the trainer contract without worlds (N agents of `HeidelBotBehavior`, zero observations 138 x 2 stacked, truncation after `episode_decisions`) to measure the trainer's own ceiling. `TrainerEnvironment` (environment.h) is the interface both implement.

## Files

| File | Role |
|---|---|
| [`animal_host.cpp`](../../../src/train/animal_host.cpp) | Animal worlds side of TrainHost: `animalWorlds`, `animalDemoProblem`, `recordAnimalReplay`, `writeAnimalChecks` (var.checks), `evalAnimals` (policy eval, replay, per-order speeds) |
| [`env_params.cpp`](../../../src/train/env_params.cpp) | envparams.txt reader, `-set:` parsing, resolution of the three sources |
| [`env_params.h`](../../../src/train/env_params.h) | `EnvParamStore`: file, live and override sources with their precedence |
| [`env_params_file.cpp`](../../../src/train/env_params_file.cpp) | Writes envparams.txt (header with run, behaviour, steps and provenance; ordinal name/value lines) through a temporary file renamed over |
| [`env_params_file.h`](../../../src/train/env_params_file.h) | `EnvParamsFile` and `writeEnvParamsFile`, `roundTrip` float formatting |
| [`environment.h`](../../../src/train/environment.h) | `TrainerEnvironment` interface: `reset`, `step(UnityRLInputProto)`, `write(UnityOutputProto)` |
| [`null_env.cpp`](../../../src/train/null_env.cpp) | Fixed zero observations, ids kept across episodes, truncation by decision count, brain parameters with the first output |
| [`null_env.h`](../../../src/train/null_env.h) | `NullEnvironment` (mode=null) and its `Config` |
| [`process_control.cpp`](../../../src/train/process_control.cpp) | Atomic stop flag; on Windows a console control handler for CTRL_C, CTRL_BREAK, CTRL_CLOSE |
| [`process_control.h`](../../../src/train/process_control.h) | Stop flag API: `installStopHandler`, `stopRequested`, `stopSignal`, test hooks |
| [`sandbox_host.cpp`](../../../src/train/sandbox_host.cpp) | Sandbox side of TrainHost: `sandboxWorlds`, `signals` (mode=signals), `evalSandbox` (var.seconds, summary JSON per species, a series every 10 s, top-down replay `.sandbox.bin/.json` and `.grass.bin`) |
| [`train_args.cpp`](../../../src/train/train_args.cpp) | `parseTrainArgs`: flags, `-set:` pairs, the rest as run arguments, errors |
| [`train_args.h`](../../../src/train/train_args.h) | `TrainArgs`: the trainer's Unity-style flags |
| [`train_host.cpp`](../../../src/train/train_host.cpp) | `run` (mode dispatch), env params load / write / push, `recordDemo`, `eval` (human walker: summary, replay track, legs CSV, energy books), `bench`, `null`, `agents`, `serve` (handshake and RESET / STEP / QUIT loop) |
| [`train_host.h`](../../../src/train/train_host.h) | `TrainHost`: the modes, the serve loop, environment parameters |
| [`worlds_env.cpp`](../../../src/train/worlds_env.cpp) | Scene check, behaviour list, agent gathering and id assignment, RESET through the Observe phase, action distribution and validation, stepping windows until an agent asks, AgentInfo / brain parameters / stats output |
| [`worlds_env.h`](../../../src/train/worlds_env.h) | `WorldsEnvironment`: the scene's agent worlds served to the trainer (slots, behaviour groups, pending / sent lists) |

