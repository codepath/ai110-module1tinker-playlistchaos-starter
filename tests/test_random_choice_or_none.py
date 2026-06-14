
# TESTING FUNCTION  FOR EDGE CASES: random_choice_or_none and its caller lucky_pick

import pytest
from unittest.mock import patch
from playlist_logic import random_choice_or_none, lucky_pick


def make_song(title="Song", artist="Artist", genre="pop", energy=5):
    return {"title": title, "artist": artist, "genre": genre, "energy": energy, "tags": []}


EMPTY_PLAYLISTS = {"Hype": [], "Chill": [], "Mixed": []}


# ---------------------------------------------------------------------------
# random_choice_or_none
# Bug 5: random.choice([]) raises IndexError — function should return None
# ---------------------------------------------------------------------------

class TestRandomChoiceOrNone:

    def test_empty_list_returns_none(self):
        # BUG 5: random.choice([]) raises IndexError instead of returning None
        # After fix, an empty list must safely return None
        result = random_choice_or_none([])
        assert result is None

    def test_single_song_returns_that_song(self):
        # Only one option — must always return it, never None
        song = make_song(title="Only Song")
        result = random_choice_or_none([song])
        assert result == song

    def test_result_is_always_from_the_input_list(self):
        # Whatever is returned must be one of the songs passed in — never fabricated
        songs = [make_song(title="A"), make_song(title="B"), make_song(title="C")]
        result = random_choice_or_none(songs)
        assert result in songs

    def test_returns_a_song_not_none_when_list_is_non_empty(self):
        # A non-empty list must never return None — the caller relies on this
        songs = [make_song(), make_song()]
        assert random_choice_or_none(songs) is not None

    def test_returned_song_has_expected_keys(self):
        # Sanity check that the returned object is a full song dict, not a partial
        songs = [make_song(title="Thunderstruck", artist="AC/DC", energy=9)]
        result = random_choice_or_none(songs)
        assert "title" in result
        assert "artist" in result
        assert "energy" in result

    def test_randomness_returns_different_songs_over_multiple_calls(self):
        # With a large enough list and enough calls, we should see more than one unique result
        # This guards against an implementation that always returns index 0
        songs = [make_song(title=str(i)) for i in range(20)]
        results = {random_choice_or_none(songs)["title"] for _ in range(50)}
        assert len(results) > 1

    def test_mock_controls_which_song_is_returned(self):
        # Verifies the function delegates to random.choice and passes songs through unchanged
        songs = [make_song(title="A"), make_song(title="B")]
        with patch("random.choice", return_value=songs[1]):
            result = random_choice_or_none(songs)
        assert result["title"] == "B"


# ---------------------------------------------------------------------------
# lucky_pick — the caller that depends on the Bug 5 fix
# ---------------------------------------------------------------------------

class TestLuckyPick:

    def test_empty_hype_playlist_returns_none(self):
        # BUG 5: lucky_pick("hype") on empty Hype list crashes before fix
        playlists = {"Hype": [], "Chill": [make_song()], "Mixed": []}
        assert lucky_pick(playlists, mode="hype") is None

    def test_empty_chill_playlist_returns_none(self):
        # BUG 5: lucky_pick("chill") on empty Chill list crashes before fix
        playlists = {"Hype": [make_song()], "Chill": [], "Mixed": []}
        assert lucky_pick(playlists, mode="chill") is None

    def test_all_empty_playlists_any_mode_returns_none(self):
        # BUG 5: mode="any" combines Hype + Chill — both empty → crash before fix
        assert lucky_pick(EMPTY_PLAYLISTS, mode="any") is None

    def test_hype_mode_picks_from_hype_only(self):
        # mode="hype" must never return a song from Chill or Mixed
        hype_song = make_song(title="Hype Song")
        chill_song = make_song(title="Chill Song")
        playlists = {"Hype": [hype_song], "Chill": [chill_song], "Mixed": []}
        result = lucky_pick(playlists, mode="hype")
        assert result == hype_song

    def test_chill_mode_picks_from_chill_only(self):
        # mode="chill" must never return a song from Hype or Mixed
        hype_song = make_song(title="Hype Song")
        chill_song = make_song(title="Chill Song")
        playlists = {"Hype": [hype_song], "Chill": [chill_song], "Mixed": []}
        result = lucky_pick(playlists, mode="chill")
        assert result == chill_song

    def test_any_mode_picks_from_hype_or_chill(self):
        # mode="any" pools Hype and Chill — result must come from one of them (not Mixed)
        hype_song = make_song(title="Hype Song")
        chill_song = make_song(title="Chill Song")
        mixed_song = make_song(title="Mixed Song")
        playlists = {"Hype": [hype_song], "Chill": [chill_song], "Mixed": [mixed_song]}
        result = lucky_pick(playlists, mode="any")
        assert result in [hype_song, chill_song]
        assert result != mixed_song

    def test_unknown_mode_falls_back_to_any(self):
        # Any mode string that is not "hype" or "chill" follows the else branch (same as "any")
        hype_song = make_song(title="Hype Song")
        chill_song = make_song(title="Chill Song")
        playlists = {"Hype": [hype_song], "Chill": [chill_song], "Mixed": []}
        result = lucky_pick(playlists, mode="surprise")
        assert result in [hype_song, chill_song]

    def test_missing_playlist_key_does_not_crash(self):
        # playlists.get("Hype", []) defaults to [] — missing key must not raise KeyError
        playlists = {"Chill": [make_song()]}
        result = lucky_pick(playlists, mode="hype")
        assert result is None
