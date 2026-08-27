# Building the Windows Executable

## Standard build

From a Miniforge Prompt in the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

The script first runs the entire test suite, then produces `dist\PythonPowerLab.exe`.

The build uses Nuitka one-file mode, the PySide6 plugin, no console window, and the compiler
available to Nuitka in the conda environment. The first build may download a compiler or cache
components. Its cache is redirected to `.nuitka-cache` so restricted workspaces can build it.
Keep network access available and accept Nuitka's signed/tool downloads.

The pinned release toolchain is Nuitka 4.1.3 with PySide6/Shiboken 6.10.1. PySide6 6.9 with
Python 3.13 can run the source but its Shiboken callback bridge can allow Nuitka compilation to
finish and then make the executable exit at startup. Keep release builds isolated in
`PythonPowerLab_build` unless a newer combination has passed the compiled startup probe.

To choose another environment:

```powershell
.\build_exe.ps1 -EnvironmentName MyPythonEnvironment
```

`-SkipTests` exists for diagnosing packaging only. Do not distribute a build made with it unless
the tests were run separately and passed.

## Verify a release

1. Run all tests.
2. Build without `-SkipTests`.
3. Launch `dist\PythonPowerLab.exe` on Windows.
4. Enter Block Builder, place/erase a block, and complete Mission 1.
5. Close and reopen the executable; confirm the star remains.
6. Exercise Robot RUN, a Galaxy launch and supernova, and one Creature generation.
7. Test on a Windows account without Miniforge. A standalone build must not require Python.

## Troubleshooting

- **Qt platform plugin error:** rebuild from a clean environment containing only one PySide6
  installation. Do not mix pip and conda copies.
- **Compiler download blocked:** allow the Nuitka download or install a supported compiler, then
  rerun the script.
- **Security scanner delays first launch:** one-file applications unpack to a temporary directory.
  A `--mode=standalone` directory build is useful for diagnosis.
- **Old code appears:** remove `dist` and rebuild. Confirm the final executable timestamp/version.
