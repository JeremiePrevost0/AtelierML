# AGENTS.md

## What this repo is
- Current working tree contains only this `agent/` directory: a C++17 console library-management app (`bibliotheque`).
- Root `README.md` also mentions `apprentissage/` and `analyse_image/` Python notebooks; those dirs are absent now (deleted vs. git HEAD). Don't recreate or rely on them unless asked.

## Build / run
- Out-of-source build in `build/` (run from this `agent/` directory):
  ```
  cmake -S . -B build
  cmake --build build
  ```
- Binary: `build/bibliotheque`
- Sources are listed explicitly in `CMakeLists.txt` (no glob): add new `.cpp` files to the correct target (`bibliotheque_core`, `bibliotheque`, or the Python module) and re-run the cmake configure step.
- C++ logic lives in the `bibliotheque_core` static library; the CLI `bibliotheque` links it. An optional pybind11 module `bibliotheque_py` is built when `python_bindings.cpp` exists (`BUILD_PYTHON_BINDINGS`, default ON).
- The pybind11 module targets system Python 3.13; the repo venv `agent/.venv` uses the same interpreter, so add `agent/build` to `sys.path` to import `bibliotheque_py`.
- No test target, test framework, CI, formatter, or linter config. Verification = clean build with `-Wall -Wextra -Wpedantic` (warnings are not errors) + manual run.

## Running / data
- Persistence requires `-d/--data-dir`; without it file paths are empty and load/save silently fail (no persistence):
  `./build/bibliotheque -d data`
- `data/books.txt` and `data/users.txt` are tracked sample fixtures AND the live save target: menu option 12 or exit (0) overwrites them. For manual testing, copy `data/` to a temp dir (e.g. `/tmp`) and pass that to `-d` so tracked fixtures stay clean.
- Menu 13 creates `*.backup` files next to the data files (untracked).

## Data format (pipe-separated; never put `|` in values)
- `data/books.txt`: `title|author|isbn|available(1|0)|borrowerId`
- `data/users.txt`: `name|userId|isbn1,isbn2,...` (borrowed ISBNs comma-separated; blank when none)
- Titles/authors are accented UTF-8 French (e.g. `L'Étranger`).

## Layout / conventions
- Flow: `main.cpp` (menu + arg parsing) -> `Library` (owns `unique_ptr<Book>`/`<User>`) -> `Book`/`User` -> `FileManager` (load/save/backup).
- All user-facing text and comments are French; keep new UI strings in French.
- Headers use `#ifndef` guards and `using namespace std;`; mirror that existing style instead of refactoring it.
- `build/` and repo-root `.venv/` are gitignored; don't commit them.
- `.devcontainer/` is optional for building (X11/DISPLAY mount for GUI forwarding); the nested `.devcontainer/.devcontainer/` is an untracked stray config.
