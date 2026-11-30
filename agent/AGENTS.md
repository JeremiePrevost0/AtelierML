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
- CMake globs `*.cpp` (`file(GLOB SOURCES "*.cpp")`) without `CONFIGURE_DEPENDS`: after adding/removing a source file, re-run the cmake configure step or it won't compile.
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
