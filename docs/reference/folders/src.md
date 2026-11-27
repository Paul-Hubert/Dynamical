# src (top level)

The two executables' entry points. Everything else is in the subfolders (`scene`, `physics`, `logic`, `onnx`,
`renderer`, `view`, `train`, `util`).

## Files

| File | What |
|---|---|
| `main.cpp` | `dynamical`: starts Tracy when `profile=true`, moves to the nearest parent folder of the executable holding `resources/` when started elsewhere (`find_resources`), makes the `JoltRuntime`, registers the library's systems (`registerSimSystems`), the view systems (`registerViewSystems`) and, with `DYNAMICAL_ONNX`, the policy systems; then `Game(argc, argv).start()` |
| `train_main.cpp` | `dynamical_train` (TrainingEnv.exe), headless: installs the stop handler, parses the trainer's arguments and the run arguments (unknown keys are errors), opens the log file, starts Tracy when asked, makes the `JoltRuntime`, registers the library's systems (and the policy systems for `mode=eval`), loads the scene from `resources/` next to the executable with `allow_renderer` false (default scene `walker_train`, `null` for `mode=null`) in a `ScenarioRunner`, writes `scene.resolved.json` next to the log, and runs `TrainHost` |

## Main types and entry points

`main` of each executable. `dynamical` never runs without a scene that has a `renderer` block; `dynamical_train` never
changes the working directory and never touches `config.7.json`.

## Systems defined here

None.
