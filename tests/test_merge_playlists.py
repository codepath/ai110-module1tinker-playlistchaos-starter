
# TESTS FOR merge_playlists FUNCTION
import pytest
from playlist_logic import merge_playlists


def make_song(title="Song", artist="Artist", energy=5):
    return {"title": title, "artist": artist, "genre": "pop", "energy": energy, "tags": []}


EMPTY = {"Hype": [], "Chill": [], "Mixed": []}


# ---------------------------------------------------------------------------
# EMPTY INPUTS
# ---------------------------------------------------------------------------

class TestMergePlaylistsEmptyInputs:

    def test_both_empty_dicts_return_empty(self):
        # Merging two completely empty dicts produces an empty dict
        assert merge_playlists({}, {}) == {}

    def test_both_standard_empty_playlists_return_empty(self):
        # All three keys present but no songs — merged result should also be empty per key
        result = merge_playlists(EMPTY, EMPTY)
        assert result["Hype"] == []
        assert result["Chill"] == []
        assert result["Mixed"] == []

    def test_a_empty_b_has_songs_returns_b_songs(self):
        # When a contributes nothing, result should mirror b's content
        song = make_song(title="Chill Song")
        b = {"Hype": [], "Chill": [song], "Mixed": []}
        result = merge_playlists(EMPTY, b)
        assert result["Chill"] == [song]

    def test_a_has_songs_b_empty_returns_a_songs(self):
        # When b contributes nothing, result should mirror a's content
        song = make_song(title="Hype Song")
        a = {"Hype": [song], "Chill": [], "Mixed": []}
        result = merge_playlists(a, EMPTY)
        assert result["Hype"] == [song]


# ---------------------------------------------------------------------------
# MERGING CONTENT
# ---------------------------------------------------------------------------

class TestMergePlaylistsContent:

    def test_same_key_songs_are_combined(self):
        # Songs from the same key in a and b must both appear in merged[key]
        song_a = make_song(title="From A")
        song_b = make_song(title="From B")
        a = {"Hype": [song_a], "Chill": [], "Mixed": []}
        b = {"Hype": [song_b], "Chill": [], "Mixed": []}
        result = merge_playlists(a, b)
        assert song_a in result["Hype"]
        assert song_b in result["Hype"]

    def test_merged_count_equals_sum_of_both(self):
        # No songs should be dropped or duplicated — total must be a + b count per key
        a = {"Hype": [make_song(title="A1"), make_song(title="A2")], "Chill": [], "Mixed": []}
        b = {"Hype": [make_song(title="B1")], "Chill": [], "Mixed": []}
        result = merge_playlists(a, b)
        assert len(result["Hype"]) == 3

    def test_a_songs_appear_before_b_songs(self):
        # Order must be preserved: a's songs first, then b's songs, within each key
        song_a = make_song(title="First")
        song_b = make_song(title="Second")
        a = {"Hype": [song_a], "Chill": [], "Mixed": []}
        b = {"Hype": [song_b], "Chill": [], "Mixed": []}
        result = merge_playlists(a, b)
        assert result["Hype"][0] == song_a
        assert result["Hype"][1] == song_b

    def test_multiple_songs_per_key_all_preserved(self):
        # Multiple songs in a key from both sides must all survive the merge
        a_songs = [make_song(title=f"A{i}") for i in range(3)]
        b_songs = [make_song(title=f"B{i}") for i in range(2)]
        a = {"Hype": a_songs, "Chill": [], "Mixed": []}
        b = {"Hype": b_songs, "Chill": [], "Mixed": []}
        result = merge_playlists(a, b)
        assert len(result["Hype"]) == 5
        for song in a_songs + b_songs:
            assert song in result["Hype"]

    def test_merge_does_not_deduplicate_shared_songs(self):
        # merge_playlists is additive — if the same song object appears in both
        # a and b, it must appear twice in the result (no deduplication)
        shared = make_song(title="Shared")
        a = {"Hype": [shared], "Chill": [], "Mixed": []}
        b = {"Hype": [shared], "Chill": [], "Mixed": []}
        result = merge_playlists(a, b)
        assert len(result["Hype"]) == 2


# ---------------------------------------------------------------------------
# DISJOINT AND PARTIAL KEYS
# ---------------------------------------------------------------------------

class TestMergePlaylistsKeys:

    def test_disjoint_keys_all_appear_in_result(self):
        # If a has "Hype" and b has "Chill", both must be present in merged
        a = {"Hype": [make_song(title="Hype Song")]}
        b = {"Chill": [make_song(title="Chill Song")]}
        result = merge_playlists(a, b)
        assert "Hype" in result
        assert "Chill" in result
        assert result["Hype"][0]["title"] == "Hype Song"
        assert result["Chill"][0]["title"] == "Chill Song"

    def test_key_only_in_a_appears_in_result(self):
        # A key that exists only in a must be in the merged result with a's songs
        song = make_song(title="Only in A")
        a = {"Hype": [song]}
        result = merge_playlists(a, {})
        assert "Hype" in result
        assert result["Hype"] == [song]

    def test_key_only_in_b_appears_in_result(self):
        # A key that exists only in b must be in the merged result with b's songs
        song = make_song(title="Only in B")
        b = {"Chill": [song]}
        result = merge_playlists({}, b)
        assert "Chill" in result
        assert result["Chill"] == [song]

    def test_all_three_standard_keys_merged_independently(self):
        # Each playlist key must be merged independently — songs must not bleed
        # across Hype, Chill, and Mixed after merging
        h = make_song(title="Hype")
        c = make_song(title="Chill")
        m = make_song(title="Mixed")
        a = {"Hype": [h], "Chill": [], "Mixed": []}
        b = {"Hype": [], "Chill": [c], "Mixed": [m]}
        result = merge_playlists(a, b)
        assert result["Hype"] == [h]
        assert result["Chill"] == [c]
        assert result["Mixed"] == [m]


# ---------------------------------------------------------------------------
# MUTATION SAFETY
# Bug: merged[key] = a.get(key, []) aliases a's list directly.
#      merged[key].extend(b songs) then mutates a's original list in-place.
# The two tests below currently FAIL — they pass after the fix.
# ---------------------------------------------------------------------------

class TestMergePlaylistsMutationSafety:

    def test_a_is_not_mutated_after_merge(self):
        # Bug: a["Hype"] is aliased into merged["Hype"], so extend() modifies a.
        # After fix, a's lists must be unchanged regardless of what b contains.
        song_a = make_song(title="From A")
        song_b = make_song(title="From B")
        a = {"Hype": [song_a], "Chill": [], "Mixed": []}
        b = {"Hype": [song_b], "Chill": [], "Mixed": []}
        original_hype = list(a["Hype"])  # snapshot before merge
        merge_playlists(a, b)
        assert a["Hype"] == original_hype  # a must be unchanged

    def test_modifying_merged_result_does_not_affect_a(self):
        # Bug: because merged[key] IS a[key], appending to merged also changes a.
        # After fix, merged result is an independent copy.
        song = make_song(title="Original")
        a = {"Hype": [song], "Chill": [], "Mixed": []}
        result = merge_playlists(a, EMPTY)
        result["Hype"].append(make_song(title="Injected"))
        assert len(a["Hype"]) == 1  # a must not be affected by changes to result
