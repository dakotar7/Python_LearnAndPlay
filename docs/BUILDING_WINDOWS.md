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

This build uses standard Nuitka features; Nuitka Commercial is not required. The logging
release with baseline x64 compatibility is version 3.0.2.0. Do not substitute another toolchain
without testing the compiled EXE.

The script explicitly selects Zig and passes `-march=x86_64` through both `CCFLAGS` and
`LDFLAGS`. This applies to the application and the one-file launcher, avoiding Zig's native-CPU
default in Nuitka 4.1.3. It temporarily replaces inherited compiler flags and restores them
after building. A build report is saved to `.nuitka-cache/compat-build-report.xml`.
Do not use `-march=native` for distributed builds. The old 3.0.0.0 and 3.0.1.0 launchers
contained a GFNI instruction at offset `0x3d8b`; a CPU without that feature can fail before
Python starts, with exception `0xc000001d` and no application log.

The 3.0.2.0 compatibility build passed all 20 tests, including offscreen GUI smoke tests.
Disassembly of the launcher's and extracted `main.dll`'s `.text` sections found no GFNI
or AVX instructions. The compiled EXE opened a responding window and logged a normal
exit with code 0. This verifies our compiled code; bundled third-party libraries retain
their own CPU requirements and dispatch logic. Retesting on the affected PC is still required.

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

On launch, Python creates `%LOCALAPPDATA%\PythonPowerLab\logs` and writes a timestamped
`powerlab-*.log` file (latest 10 retained). If creation fails there, it tries
`%TEMP%\PythonPowerLab\logs`. Ask affected users for the newest log. A successful startup
records `Main window shown; entering event loop`; a normal close records the exit code.
Logging starts before PySide6 imports and includes Qt messages, unhandled Python errors,
and best-effort native fault traces. Failures in Windows or the one-file bootstrap before
Python starts cannot be captured by this Python logger. If neither location is writable,
the application continues without a file log.

The 3.0.1.0 build on this machine succeeded with standard Nuitka 4.1.3 and opened a
responding window, then logged a clean exit. Nuitka warned that Windows Runtime DLLs
could not be located for redistribution. On a target machine without those runtimes,
install the x64 package from Microsoft's
[Visual C++ Redistributable downloads](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).
This is a portability caveat, not a confirmed diagnosis of any reported startup failure.
Validate the EXE on a clean target machine before publishing it as a release.

- **Qt platform plugin error:** rebuild from a clean environment containing only one PySide6
  installation. Do not mix pip and conda copies.
- **Compiler download blocked:** allow the Nuitka download or install a supported compiler, then
  rerun the script.
- **Security scanner delays first launch:** one-file applications unpack to a temporary directory.
  A `--mode=standalone` directory build is useful for diagnosis.
- **Old code appears:** remove `dist` and rebuild. Confirm the final executable timestamp/version.
