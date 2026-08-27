# Python Power Lab — Agent Handoff

Read `docs/DEVELOPMENT.md`, `docs/ARCHITECTURE.md`, and `docs/CURRICULUM.md` before
making structural changes.

Project invariants:

- Keep game rules testable without a visible GUI. Put deterministic rules in engine modules.
- A lesson is complete only when its objective and required teaching technique are satisfied.
- Preserve sequential lesson gates and cross-lab prerequisites in `curriculum.py`.
- Preserve the 24-mission structure: eight single-concept arcs of introduce, guided practice,
  and independent challenge. Practice missions must not silently introduce another concept.
- Every laboratory must retain an unrestricted sandbox.
- Never execute arbitrary learner-entered Python. The UI assembles safe, controlled commands.
- Use `ProgressStore` for persistence; do not write saves beside the executable.
- Add or update tests for every rule, goal, unlock, or interpreter change.
- Run `python -m unittest discover -s tests -v` and the offscreen GUI smoke test before handoff.
- Build releases only through `build_exe.ps1`; it runs tests before Nuitka by default.

The target learner is approximately eight years old. Prefer immediate visual feedback, short
missions, clear cause/effect, and readable code over dense explanations or typing-heavy tasks.
