# Architecture

## Layers

```text
main.py
  └─ PowerLab (navigation and page lifecycle)
      ├─ ProgressStore (portable JSON persistence)
      ├─ curriculum.py (lessons, order, prerequisite policy)
      ├─ LessonPicker + MissionBrief (shared teaching UI)
      └─ laboratory pages
           ├─ engine/rules or simulation model
           └─ PySide6 controls and custom-painted canvas
```

`curriculum.py` is the single source of truth for lesson language and gating. `ProgressStore`
normalizes old or malformed saves and writes atomically through a temporary file.

Each lab has 24 missions: eight three-mission concept arcs displayed as four chapters of six.
`LessonPicker` renders only the selected chapter, keeping the navigation readable while preserving
the full 96-mission progression. Save format version 3 accepts and preserves older earned stars.

Block and Robot rules are deliberately independent of Qt painting. All 24 Robot authored levels are
validated by `shortest_solution()`, a breadth-first search used in the test suite. Future
procedural bonus mazes should use the solver as a generation filter, but should not replace the
authored curriculum missions.

Galaxy and Creature canvases are timer-driven models. Their academy wrappers turn observable
simulation state into evidence-based mission predicates. `set_active()` stops invisible timers
when the player changes pages.

## Safety model

Code shown to the learner is generated from controlled UI actions. It looks and behaves like
Python, but arbitrary strings are never passed to `eval()` or `exec()`. This preserves a safe,
predictable teaching environment and allows each command to produce purpose-built animation.

## Persistence

The save path is outside the install/build folder so a zipped migration or executable upgrade
does not overwrite learner progress. Tests override the path with
`PYTHON_POWER_LAB_PROGRESS` and use temporary directories.

## Packaging

`powerlab/diagnostics.py` configures per-launch file logging before `main.py` imports Qt
or application modules. It uses Local AppData (temporary-directory fallback), keeps the
latest 10 logs, and installs Python exception hooks and a Qt message handler. A separate
open file handle supports best-effort `faulthandler` output without console access.
This diagnostic output is separate from learner persistence managed by `ProgressStore`.

Nuitka compiles `main.py` in one-file mode and enables its PySide6 plugin. Qt libraries and
platform plugins are discovered from the selected conda environment. No source assets need to
be copied into the package.

`main.py` contains a guarded Nuitka/Python 3.13 compatibility shim. Nuitka saves PySide6's native
signal methods before installing its callback-protection wrapper; the shim restores those native
methods before constructing widgets. It is a no-op during normal interpreted runs. Retest this
shim whenever Nuitka or PySide6 changes and remove it once upstream packaging no longer needs it.
