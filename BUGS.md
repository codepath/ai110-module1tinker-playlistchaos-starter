# Playlist Chaos - Bug Report

This document contains all identified bugs in the Playlist Chaos application.

---

## Bug #1: Syntax Error in `default_songs()` Function
**File:** [app.py](app.py#L26)  
**Severity:** Critical (Application won't run)

### Description
Line 26 contains a shell command mixed into the Python function definition:
```python
def default_songs():source ./venv/bin/activate
```

### Expected Behavior
The function should be properly defined on a single line without shell commands.

### Current Impact
- Python syntax error that prevents the application from running
- Shell command `source ./venv/bin/activate` is incorrectly embedded in the function signature

---

## Bug #2: Incorrect Total Calculation in `compute_playlist_stats()`
**File:** [playlist_logic.py](playlist_logic.py#L118)  
**Severity:** High

### Description
Line 118 calculates `total` as the length of only the hype playlist instead of all songs:
```python
total = len(hype)
hype_ratio = len(hype) / total if total > 0 else 0.0
```

### Expected Behavior
- `total` should be `len(all_songs)` to represent the total song count
- `hype_ratio` should represent hype songs divided by all songs

### Current Impact
- `hype_ratio` will always be 1.0 when there are hype songs (hype/hype = 1)
- The ratio becomes meaningless and doesn't reflect the actual proportion of hype songs

---

## Bug #3: Incorrect Average Energy Calculation
**File:** [playlist_logic.py](playlist_logic.py#L123)  
**Severity:** High

### Description
Line 123 only sums energy from hype songs but divides by total number of all songs:
```python
total_energy = sum(song.get("energy", 0) for song in hype)
avg_energy = total_energy / len(all_songs)
```

### Expected Behavior
Should sum energy from ALL songs, not just hype songs:
```python
total_energy = sum(song.get("energy", 0) for song in all_songs)
```

### Current Impact
- Average energy calculation is incorrect and misleading
- Only accounts for hype song energy but divides by all songs, artificially lowering the average

---

## Bug #4: Overly Permissive Classification Logic
**File:** [playlist_logic.py](playlist_logic.py#L71)  
**Severity:** Medium

### Description
The OR logic in `classify_song()` is too permissive:
```python
if genre == favorite_genre or energy >= hype_min_energy or is_hype_keyword:
    return "Hype"
```

### Expected Behavior
The logic should be more nuanced. Currently, ANY song with the favorite genre becomes "Hype" regardless of its energy level.

### Current Impact
- A low-energy ambient song (energy=1) will be classified as "Hype" if ambient is the favorite genre
- Classification doesn't accurately reflect the song's actual mood/energy
- Similar issue with chill classification on line 73-74

---

## Bug #5: Backwards Search Logic in `search_songs()`
**File:** [playlist_logic.py](playlist_logic.py#L173)  
**Severity:** High

### Description
The search condition is backwards:
```python
if value and value in q:
```

This checks if the song's field value is IN the query, but it should be the other way around.

### Expected Behavior
Should check if the query is IN the song's field value:
```python
if value and q in value:
```

### Current Impact
- Searching for "AC/DC" works if the artist is exactly "ac/dc"
- Searching for just "AC" fails because it checks if "ac/dc" is in "ac" (backwards)
- Search functionality behaves unexpectedly and may not find songs

---

## Bug #6: Missing Empty List Check in `random_choice_or_none()`
**File:** [playlist_logic.py](playlist_logic.py#L193)  
**Severity:** High

### Description
The function calls `random.choice(songs)` without checking if the list is empty:
```python
def random_choice_or_none(songs: List[Song]) -> Optional[Song]:
    """Return a random song or None."""
    import random
    return random.choice(songs)
```

### Expected Behavior
Function name suggests it should return None when there are no songs, but it will crash instead.

### Current Impact
- Raises `IndexError` when songs list is empty
- Application crashes when using "Lucky Pick" feature with empty playlists
- Inconsistent with the function name and return type hint

---

## Bug #7: Redundant Type Check in `normalize_title()`
**File:** [playlist_logic.py](playlist_logic.py#L16)  
**Severity:** Low

### Description
The `isinstance` check is redundant:
```python
def normalize_title(title: str) -> str:
    if not isinstance(title, str):
        return ""
    return title.strip()
```

The caller always converts to string first: `normalize_title(str(raw.get("title", "")))`

### Expected Behavior
Either remove the `str()` conversion in the caller and rely on the isinstance check, or remove the isinstance check.

### Current Impact
- No functional impact, just dead code
- The isinstance check never triggers

---

## Bug #8: Chill Keywords Checked in Wrong Field
**File:** [playlist_logic.py](playlist_logic.py#L74)  
**Severity:** Medium

### Description
Chill keywords are checked in the song title instead of genre:
```python
chill_keywords = ["lofi", "ambient", "sleep"]
is_chill_keyword = any(k in title for k in chill_keywords)
```

### Expected Behavior
Keywords like "lofi" and "ambient" are more commonly found in genres, not titles. Should check genre instead.

### Current Impact
- Songs with "lofi" or "ambient" genre won't match unless these words appear in the title
- Classification is less accurate than intended

---

## Bug #9: List Mutation in `merge_playlists()`
**File:** [playlist_logic.py](playlist_logic.py#L106-L107)  
**Severity:** Medium

### Description
The merge operation mutates the original list from dict `a`:
```python
merged[key] = a.get(key, [])
merged[key].extend(b.get(key, []))
```

This creates a reference to the list in `a`, then modifies it.

### Expected Behavior
Should create a new list to avoid side effects:
```python
merged[key] = list(a.get(key, []))
merged[key].extend(b.get(key, []))
```

### Current Impact
- Original playlist dict `a` gets modified unexpectedly
- Can cause hard-to-debug issues where data changes unintentionally

---

## Summary

**Total Bugs Found:** 9
- **Critical:** 1 (Syntax error)
- **High:** 4 (Statistics calculations, search logic, random choice crash)
- **Medium:** 3 (Classification logic, keyword check, list mutation)
- **Low:** 1 (Redundant type check)

All bugs should be fixed to ensure the application runs correctly and provides accurate results.
