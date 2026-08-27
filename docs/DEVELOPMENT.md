# Development and Miniforge Setup

## Create the environment on another Windows PC

1. Install the current Miniforge distribution.
2. Open **Miniforge Prompt**.
3. Extract the entire `PythonDemo` folder and enter it.
4. Create the environment:

   ```powershell
   conda env create -f environment.yml
   ```

   If `PythonPowerLab_build` already exists, update it instead:

   ```powershell
   conda env update -n PythonPowerLab_build -f environment.yml --prune
   ```

5. Run the game:

   ```powershell
   conda run -n PythonPowerLab_build python main.py
   ```

The environment currently targets Python 3.13 and PySide6. The application contains no
external art, audio, web calls, database, or service dependency.

## Development loop

Run all tests after every behavior change:

```powershell
conda run -n PythonPowerLab_build python -m unittest discover -s tests -v
```

Run one test module while iterating:

```powershell
conda run -n PythonPowerLab_build python -m unittest tests.test_robot_engine -v
```

Then launch the GUI and manually check the changed mission at both the minimum window size
and full screen. Confirm that buttons describe the resulting code and that success cannot be
earned by bypassing the lesson's intended technique.

## Progress during development

Normal saves live under `%LOCALAPPDATA%\PythonPowerLab`. For isolated test data, set:

```powershell
$env:PYTHON_POWER_LAB_PROGRESS = "$PWD\developer-progress.json"
```

Delete that developer file or use Mission Control's reset button to start again. Do not commit
personal progress files.

## Adding a lesson

1. Define the learner-facing lesson in `powerlab/curriculum.py`.
2. Add its deterministic goal/rules to the corresponding engine when applicable.
3. Add controlled GUI blocks that make the code-to-action connection explicit.
4. Require the intended technique in the completion predicate.
5. Add tests for success, bypass prevention, and unlock behavior.
6. Update `docs/CURRICULUM.md`.

New principal concepts must be added as a complete three-mission arc: introduction, guided
practice, and independent challenge. If a mission needs two unfamiliar ideas, split the arc.

See `AGENTS.md` for non-negotiable project invariants.
