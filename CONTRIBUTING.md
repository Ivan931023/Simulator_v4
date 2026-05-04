# Contributing to AMO Experiment Simulator

Thanks for editing this project!  These guidelines exist so successive
sessions don't accidentally undo each other's work.

## Workflow

1. **Read `SESSION_HANDOFF.md` first.**  It records every UX preference
   and physics convention the project has accumulated.
2. Make small, focused edits — never rewrite a whole switch case if you
   only need to change one branch.
3. After every meaningful change run the two checks:
   ```bash
   python scripts/check_html.py     # JS / HTML balance
   python run_tests.py              # 49 physics regressions
   ```
   Both **must** pass before you reply to the user.
4. Reply with **what changed and why** — file path + line range + reason.
5. Never add files to the project root unless they are project-wide
   metadata (README, CHANGELOG, LICENSE, …).  New code lives in `amopy/`,
   `playground/`, `scripts/`, or `docs/`.

## Invariants you must preserve

| Area | Rule |
|---|---|
| Labels       | `#ID NAME` order in 3-D label, inspector title, stats, charts, mirrored sensor headers |
| Counters     | `_id` and `_tableSeq` reset inside `clearAll()` / `clearAllTables()` |
| Sensor BG    | CCD / WFS / Pol-meter live canvases use **fixed `#0a0d12`** background |
| Light theme  | Floor disc hidden, no drop shadows, `--fg` for fg text (not `--fg-dim`) |
| Keyboard     | Backspace edits text — only Delete removes a component |
| History      | Slider `input` events use `pushHistoryDebounced`, not `pushHistory` |
| Mirror mesh  | Reflective glass on -X (FRONT); knobs on +X (BACK) |
| BS/mirror    | All Show-Suggestion reflected arms go NORTH; splitters & folding mirrors at +π/4 |

## Adding a new component

For a new component type **N** you must touch (in order):

1. **Palette button** in `<body>` (HTML)
2. `_defaultParams()` switch in `Component`
3. `aperture()` switch in `Component`
4. `_buildMesh()` switch in `Component`
5. **Face-front check** in the tracer (the `denom > 0 && c.type !== ...` chain)
6. **Tracer case** in `traceAllRays()`
7. **Inspector branch** in `renderInspector()`
8. Inspector title map + 3-D label map (and mirrored-sensor block if it's
   a diagnostic shown on PC)
9. Reset its diagnostics in `scheduleRetrace()`
10. (optional) A regression test in `tests/test_regressions.py`

## Coding style

* **JavaScript**: 2-space indent.  Comments are short blocks describing
  *why*, not *what*.
* **Python**: 4-space indent, type-hints where they help, docstrings for
  every public class.  Style enforced by ruff (settings in
  `pyproject.toml`).
* **CSS**: use the existing CSS variables (`--bg`, `--fg`, `--accent`, …).
  Add new ones to **both** `:root` AND `body.light`.

## Tests

Add a regression test for any non-trivial bug fix — file
`tests/test_regressions.py`.  Use a descriptive name and a one-line
docstring referencing the bug.

## Releases

Bump the `[project] version` in `pyproject.toml` and add an entry to
`CHANGELOG.md` under a new heading dated YYYY-MM-DD.
