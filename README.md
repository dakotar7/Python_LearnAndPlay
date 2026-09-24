# Python Power Lab

Python Power Lab is a level-based Python teaching game for young learners. Four connected
laboratories teach different parts of Python through visible, interactive experiments.

## Set up the Python environment (Windows)

1. Install Miniforge if you do not already have Conda installed.
2. Open **Miniforge Prompt** and change to the project folder (the folder containing
   `main.py` and `environment.yml`). For example:

   ```bat
   cd /d C:\PythonProjects\Python_LearnAndPlay
   ```

3. Create the project's environment:

   ```powershell
   conda env create -f environment.yml
   ```

   This installs Python 3.13, PySide6, and the build dependencies into the isolated
   `PythonPowerLab_build` environment. You only need to create it once.

   If the environment already exists, update it instead:

   ```powershell
   conda env update -n PythonPowerLab_build -f environment.yml
   ```

## Run the application

From the project folder in Miniforge Prompt, run:

```powershell
conda run -n PythonPowerLab_build python main.py
```

Alternatively, activate the environment before running Python:

```powershell
conda activate PythonPowerLab_build
python main.py
```

You can also double-click `run_demo.bat` if `conda` is available on your PATH.
If a terminal reports that `conda` is not recognized, use Miniforge Prompt.

Progress saves automatically to `%LOCALAPPDATA%\PythonPowerLab\progress.json`.

## Run with the VS Code Play button

1. Open the project folder in VS Code and install Microsoft's **Python** extension.
2. Press **Ctrl+Shift+P** and run **Python: Select Interpreter**.
3. Select **PythonPowerLab_build**. If it is missing, choose **Enter interpreter path**
   and select the environment's `python.exe`. With the default Miniforge installation,
   its path is:

   ```text
   C:\Users\<your-username>\miniforge3\envs\PythonPowerLab_build\python.exe
   ```

   Replace `<your-username>` with your Windows username. If Miniforge is installed
   elsewhere, run `conda env list` in Miniforge Prompt to find the environment's
   directory, then select `python.exe` inside that directory.

4. Open `main.py` and click **Run Python File** (the Play button in the editor).

Creating a Conda environment does not automatically select it in VS Code. The workspace
settings in `.vscode/settings.json` provide defaults for a Miniforge installation under
your user folder, but an interpreter you previously selected can override that default.
If VS Code still shows the old environment, run **Developer: Reload Window**, then select
the interpreter again. Close old integrated terminals and open a new one after switching.
If you see `ModuleNotFoundError: No module named 'PySide6'`, check that you selected
`PythonPowerLab_build` rather than the base or system Python.

## Verify the setup

Run these commands from the project folder:

```powershell
conda run -n PythonPowerLab_build python -m pip check
conda run -n PythonPowerLab_build python -m unittest discover -s tests -v
```

The test suite includes offscreen GUI smoke tests, so it checks that the application
pages and all 96 missions render without opening a visible game window.

## Learning path

1. **Block Builder Academy**: coordinates, function calls, variables, loops, conditions,
   and reusable functions.
2. **Robot Algorithm Range**: sequences, debugging, state, Boolean conditions, while
   loops, and algorithm decomposition.
3. **Galactic Simulation Institute**: numeric variables, vectors, frame-update loops,
   measurement, objects, collections, and emergent systems.
4. **Creature Data Research Lab**: attributes, hypotheses, probability, averages,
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

Source runs and reproducible release builds use the isolated `PythonPowerLab_build`
environment from `environment.yml` so other projects' Qt pins cannot affect packaging.
