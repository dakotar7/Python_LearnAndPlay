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

## Startup logs and troubleshooting the EXE

Version **3.0.2.0** is the Windows x64 compatibility build. Its application and one-file
launcher target baseline x64 rather than the build machine's CPU. Use this version instead
of 3.0.0.0 or 3.0.1.0 when investigating an illegal-instruction (`0xc000001d`) startup crash.

Each launch creates a timestamped log automatically in:

```text
%LOCALAPPDATA%\PythonPowerLab\logs
```

Paste that path into File Explorer's address bar. If the game does not open, send the
newest `powerlab-*.log` file with your Windows version and a description of what happened.
The folder is created without administrator rights, outside the downloaded EXE's folder.
The latest 10 launch logs are retained; progress saves are separate and are not removed.
If that location is not writable, logs fall back to `%TEMP%\PythonPowerLab\logs`.

Logs include startup milestones, Python/Qt versions, Qt warnings, and unhandled exception
tracebacks. They may contain local file paths; review them before sharing publicly.
Logging begins when Python starts: Windows blocking the EXE, one-file extraction failures,
or a failure before Python starts may leave no log. Native crash traces are best effort.

The Windows x64 EXE may also require the
[Microsoft Visual C++ x64 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)
on PCs where its runtime libraries are not already installed. Python and Conda are not
required to run the EXE.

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
