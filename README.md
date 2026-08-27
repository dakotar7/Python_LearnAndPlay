# Python Power Lab

Python Power Lab is a level-based Python teaching game for young learners. Four connected
laboratories teach different parts of Python through visible, interactive experiments.

## Play

Double-click `run_demo.bat`, or run:

```powershell
conda run -n PythonPowerLab_build python main.py
```

Progress saves automatically to `%LOCALAPPDATA%\PythonPowerLab\progress.json`.

## Learning path

1. **Block Builder Academy** — coordinates, function calls, variables, loops, conditions,
   and reusable functions.
2. **Robot Algorithm Range** — sequences, debugging, state, Boolean conditions, while
   loops, and algorithm decomposition.
3. **Galactic Simulation Institute** — numeric variables, vectors, frame-update loops,
   measurement, objects, collections, and emergent systems.
4. **Creature Data Research Lab** — attributes, hypotheses, probability, averages,
   filtering collections, and controlled experiments.

Every lab has 24 academy missions arranged into four chapters, plus an unrestricted sandbox.
Each concept receives an introduction, guided practice, and an independent challenge. The 96
academy stars unlock later chapters and laboratories. The Concept Playground always remains available.

## Developer entry points

- `main.py` starts the application.
- `powerlab/curriculum.py` contains lessons and unlock requirements.
- `powerlab/*_engine.py` contains testable game rules.
- `powerlab/*_academy.py` and the lab modules contain PySide6 interfaces.
- `tests/` contains the regression suite.
- `docs/` contains curriculum, architecture, setup, build, and roadmap details.

Start with `docs/DEVELOPMENT.md` before modifying the project.

The existing `General_py313` environment can still run the source application. Reproducible
release builds use the isolated `PythonPowerLab_build` environment from `environment.yml` so
other projects' Qt pins cannot affect packaging.
