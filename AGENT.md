---
project: playlist-chaos
version: "1.0"
language: python
min_python: "3.9"
framework: streamlit
test_runner: pytest
entry_point: app.py
logic_module: playlist_logic.py
main_branch: main
working_branch: fix/playlist_assignment
branch_convention: "fix/<description> | feature/<description>"
inherits_from: null
---

# PlaylistChaos — Agent Guide

A Streamlit app that classifies songs into mood-based playlists (Hype / Chill / Mixed)
using a configurable user profile. The codebase is intentionally buggy as a teaching
exercise; bugs have been identified and progressively fixed across the `fix/playlist_assignment`
branch.

---

## Hierarchical Inheritance

The project follows a strict two-layer architecture. The lower layer owns all logic;
the upper layer owns all rendering. Neither layer should reach into the other's
responsibilities.

```
┌─────────────────────────────────────────────────────┐
│  app.py  ·  UI Layer (Streamlit)                    │
│                                                     │
│  Consumes: build_playlists, merge_playlists,        │
│            compute_playlist_stats, search_songs,    │
│            lucky_pick, history_summary,             │
│            normalize_song, DEFAULT_PROFILE, Song    │
│                                                     │
│  Owns: session state, widget rendering, layout      │
│  Must NOT: contain classification logic or math     │
└──────────────────┬──────────────────────────────────┘
                   │ imports
┌──────────────────▼──────────────────────────────────┐
│  playlist_logic.py  ·  Business Logic Layer         │
│                                                     │
│  Owns: normalize_*, classify_song, build_playlists, │
│        merge_playlists, compute_playlist_stats,     │
│        search_songs, lucky_pick, random_choice_or_  │
│        none, most_common_artist, history_summary    │
│                                                     │
│  Must NOT: import streamlit or touch UI state       │
└──────────────────┬──────────────────────────────────┘
                   │ tested by
┌──────────────────▼──────────────────────────────────┐
│  tests/  ·  Verification Layer (pytest)             │
│                                                     │
│  test_classify_song.py                              │
│  test_compute_playlist_stats.py                     │
│  test_merge_playlists.py                            │
│  test_random_choice_or_none.py                      │
│  test_search_songs.py                               │
└─────────────────────────────────────────────────────┘
```

Rules enforced by this hierarchy:
- `playlist_logic.py` has zero Streamlit imports — it is fully testable in isolation.
- `app.py` never implements playlist logic — it only calls functions from `playlist_logic`.
- Test files import only from `playlist_logic`. They never import `app.py`.

---

## Execution Contracts

Each public function in `playlist_logic.py` has the following guaranteed behaviour.
An agent must not change a function's output shape without updating every consumer.

### `normalize_song(raw: Song) -> Song`
- **Pre**: `raw` is a dict; any field may be missing or wrongly typed.
- **Post**: returns a dict with exactly the keys `title`, `artist`, `genre`, `energy`, `tags`.
- **Invariant**: `energy` is always `int`; `tags` is always `list`; all string fields are stripped.

### `classify_song(song: Song, profile: Dict) -> str`
- **Pre**: `song` is a normalized song (output of `normalize_song`); `profile` contains at minimum `hype_min_energy`, `chill_max_energy`, `favorite_genre`.
- **Post**: returns exactly one of `"Hype"`, `"Chill"`, or `"Mixed"`.
- **Invariant**: Hype condition is evaluated before Chill — when both could apply, `"Hype"` wins.

### `build_playlists(songs: List[Song], profile: Dict) -> PlaylistMap`
- **Pre**: `songs` is a list of raw or normalized song dicts.
- **Post**: returns a dict with exactly the keys `"Hype"`, `"Chill"`, `"Mixed"`; each value is a list of normalized songs with an added `"mood"` key.
- **Invariant**: every input song appears in exactly one output list.

### `merge_playlists(a: PlaylistMap, b: PlaylistMap) -> PlaylistMap`
- **Pre**: `a` and `b` are PlaylistMaps (may have different or overlapping keys).
- **Post**: returns a new PlaylistMap; for each key the result contains `a[key] + b[key]`.
- **Invariant**: neither `a` nor `b` is mutated. The returned map is an independent copy.

### `compute_playlist_stats(playlists: PlaylistMap) -> Dict`
- **Pre**: `playlists` is a PlaylistMap (any subset of the three standard keys).
- **Post**: returns a dict with keys `total_songs`, `hype_count`, `chill_count`, `mixed_count`, `hype_ratio`, `avg_energy`, `top_artist`, `top_artist_count`.
- **Invariant**: `hype_ratio = hype_count / total_songs` (0.0 when total is 0); `avg_energy` is computed across all songs, not just Hype.

### `search_songs(songs, query, field="artist") -> List[Song]`
- **Pre**: `songs` is any list of song dicts; `query` is a string (may be empty or whitespace).
- **Post**: returns a sublist of `songs` where `field` contains `query` (case-insensitive substring match). Returns all songs when `query` is empty or whitespace-only.
- **Invariant**: input list is never modified; field comparison is always case-insensitive.

### `random_choice_or_none(songs: List[Song]) -> Optional[Song]`
- **Pre**: `songs` is a list (may be empty).
- **Post**: returns a random element from `songs`, or `None` if `songs` is empty.
- **Invariant**: never raises `IndexError`; return type is always `Song | None`.

### `lucky_pick(playlists, mode="any") -> Optional[Song]`
- **Pre**: `mode` is one of `"hype"`, `"chill"`, or any other string (treated as `"any"`).
- **Post**: returns a random song from the relevant playlist(s), or `None` if empty.
- **Invariant**: `mode="any"` pools Hype and Chill only — Mixed is never included.

---

## Technical Stack & Context

| Component | Choice | Notes |
|-----------|--------|-------|
| Language | Python ≥ 3.9 | Uses `typing` generics; no walrus operator |
| UI framework | Streamlit ≥ 1.36 | Session state via `st.session_state` |
| Type aliases | `Song = Dict[str, object]` | Defined at module top in `playlist_logic.py` |
| Test framework | pytest | No test config file — run from project root |
| Randomness | `random.choice` | `import random` belongs at module top, not inside functions |
| Dependencies | `requirements.txt` | Only one runtime dep: `streamlit` |

**Session state keys** (`app.py`):

| Key | Type | Description |
|-----|------|-------------|
| `st.session_state.songs` | `List[Song]` | All songs (raw, not yet normalized) |
| `st.session_state.profile` | `Dict` | Active user profile |
| `st.session_state.history` | `List[Song]` | Songs selected by Lucky Pick |

---

## Critical Boundaries and Guardrails

**Never do these:**

- Do not import `streamlit` in `playlist_logic.py`. The logic layer must remain UI-agnostic and fully testable without a running Streamlit server.
- Do not call `random.choice` on a list without guarding for empty — it raises `IndexError`. Always use `random_choice_or_none` or guard with `if songs`.
- Do not assign `merged[key] = a.get(key, [])` and then call `.extend()` on it — this aliases and mutates the original list. Always copy first: `list(a.get(key, []))`.
- Do not use `song['key']` for dict access on song objects that may be user-supplied or history-sourced. Always use `song.get('key', fallback)`.
- Do not add a fourth mood label without updating `build_playlists`, `history_summary`, `compute_playlist_stats`, and all three tab labels in `app.py`.
- Do not hardcode `index=0` in Streamlit selectboxes that reflect mutable profile state — derive the index from the current profile value so rerenders don't reset user choices.

**Preserve these invariants:**

- `classify_song` must always return one of the three exact strings: `"Hype"`, `"Chill"`, `"Mixed"`. No other return value is valid.
- `build_playlists` must always produce all three keys even when a playlist is empty.
- `normalize_song` must always produce all five keys (`title`, `artist`, `genre`, `energy`, `tags`).

---

## Executable Setup and Verification Commands

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
pip install pytest                 # not in requirements.txt — install separately

# 3. Verify the install
python -c "import streamlit; import pytest; print('OK')"

# 4. Run the app
streamlit run app.py

# 5. Run the full test suite
pytest tests/ -v

# 6. Run a single test file
pytest tests/test_classify_song.py -v

# 7. Run a single test class
pytest tests/test_merge_playlists.py::TestMergePlaylistsMutationSafety -v

# 8. Run tests and show output on failure
pytest tests/ -v --tb=short

# 9. Check for import errors in the logic module
python -c "import playlist_logic; print('playlist_logic OK')"

# 10. Quick smoke-test from the REPL
python - <<'EOF'
from playlist_logic import build_playlists, DEFAULT_PROFILE
songs = [{"title": "Test", "artist": "X", "genre": "rock", "energy": 9, "tags": []}]
result = build_playlists(songs, DEFAULT_PROFILE)
assert "Hype" in result and len(result["Hype"]) == 1
print("smoke test passed")
EOF
```

---

## Code Style and Architectural Patterns

### Style rules

- **Type hints on every public function** — use the `Song` and `PlaylistMap` aliases defined at the top of `playlist_logic.py`.
- **No comments that describe what the code does** — only comments that explain a non-obvious constraint or invariant.
- **No multi-line comment blocks** — one short inline comment at most per block.
- **No task-context annotations** (`# BUG FIXED:`, `# REFACTORED:`) in committed code — those belong in commit messages.
- **Module-level imports only** — never import inside a function body.
- **`import random` at the top of `playlist_logic.py`** — not inside `random_choice_or_none`.

### Patterns in use

**Normalize-then-process pipeline**
All raw input goes through `normalize_song` before any logic runs. Functions downstream
(`classify_song`, `build_playlists`) can assume inputs are clean.

```
raw Song dict → normalize_song() → classified by classify_song() → grouped by build_playlists()
```

**Functional logic layer**
Every function in `playlist_logic.py` is pure or near-pure (only `random_choice_or_none`
uses randomness). No function modifies global state or its arguments.

**Streamlit session state as single source of truth**
`app.py` reads from and writes to `st.session_state` exclusively. Functions in
`playlist_logic.py` receive data as arguments and return new data — they never
read from session state directly.

**Safe dict access at UI boundaries**
All song dict access in `app.py` uses `.get(key, fallback)` because songs may arrive
from user input (untrusted) or history (potentially incomplete). Direct `song['key']`
access is only acceptable inside `playlist_logic.py` after normalization has guaranteed
the keys exist.

**List comprehension for filtering**
All filtering operations (e.g., `search_songs`) use list comprehensions over manual
loop-and-append patterns. This keeps the intent readable in a single expression.
