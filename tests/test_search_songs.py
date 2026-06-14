
# TESTING FUNCTION SEARCH_SONGS FOR EDGE CASES: EMSENSITIVITY, SUBSTRING MATCH, FIELD PARAMETER
import pytest
from playlist_logic import search_songs


def make_song(title="Song", artist="Artist", genre="pop", energy=5):
    return {"title": title, "artist": artist, "genre": genre, "energy": energy, "tags": []}


# ---------------------------------------------------------------------------
# EMPTY / TRIVIAL INPUTS
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsEmptyInputs:

    def test_empty_query_returns_all_songs(self):
        # Empty string → normalized_query="" → early return with all songs
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        assert search_songs(songs, query="") == songs

    def test_whitespace_only_query_returns_all_songs(self):
        # "   ".strip() == "" → hits early return, same as empty query
        # This was broken before the refactor (strip happened after the guard)
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        assert search_songs(songs, query="   ") == songs

    def test_empty_songs_list_returns_empty(self):
        # Nothing to iterate over regardless of query
        assert search_songs([], query="Queen") == []


# ---------------------------------------------------------------------------
# CASE INSENSITIVITY
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsCaseInsensitivity:

    def test_uppercase_query_matches_lowercase_value(self):
        # Both sides lowercased — "QUEEN" and "queen" must match
        songs = [make_song(artist="queen"), make_song(artist="AC/DC")]
        result = search_songs(songs, query="QUEEN", field="artist")
        assert len(result) == 1

    def test_mixed_case_query_matches(self):
        # "QuEeN" → lowercased to "queen" before comparison
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        result = search_songs(songs, query="QuEeN", field="artist")
        assert len(result) == 1

    def test_query_with_leading_and_trailing_spaces_matches(self):
        # strip() removes surrounding whitespace from query before comparing
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        result = search_songs(songs, query="  queen  ", field="artist")
        assert len(result) == 1


# ---------------------------------------------------------------------------
# EXACT MATCH
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsExactMatch:

    def test_exact_artist_match_returns_song(self):
        # Query equals the full field value — simplest match case
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        result = search_songs(songs, query="Queen", field="artist")
        assert len(result) == 1
        assert result[0]["artist"] == "Queen"

    def test_exact_match_excludes_other_songs(self):
        # Correct match must not bleed into unrelated songs
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC"), make_song(artist="Nirvana")]
        result = search_songs(songs, query="AC/DC", field="artist")
        assert len(result) == 1
        assert result[0]["artist"] == "AC/DC"


# ---------------------------------------------------------------------------
# PARTIAL / SUBSTRING MATCH (these failed before the refactor)
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsSubstringMatch:

    def test_prefix_query_matches_artist(self):
        # "Que" is a prefix of "Queen" — normalized_query in value → "que" in "queen" → True
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        result = search_songs(songs, query="Que", field="artist")
        assert len(result) == 1
        assert result[0]["artist"] == "Queen"

    def test_middle_substring_query_matches_artist(self):
        # "arconi" is in the middle of "Marconi Union"
        songs = [make_song(artist="Marconi Union"), make_song(artist="Queen")]
        result = search_songs(songs, query="arconi", field="artist")
        assert len(result) == 1
        assert result[0]["artist"] == "Marconi Union"

    def test_single_character_query_matches_all_containing_it(self):
        # "e" appears in "Queen" and "Neon Echo" but not "AC/DC"
        songs = [
            make_song(artist="Queen"),
            make_song(artist="Neon Echo"),
            make_song(artist="AC/DC"),
        ]
        result = search_songs(songs, query="e", field="artist")
        assert len(result) == 2

    def test_query_longer_than_field_value_does_not_match(self):
        # "Queen and Bowie" is not a substring of "Queen" — no false positive
        songs = [make_song(artist="Queen")]
        result = search_songs(songs, query="Queen and Bowie", field="artist")
        assert len(result) == 0

    def test_query_containing_multiple_artists_does_not_match(self):
        # "queen ac/dc" is longer than "queen" — should not match
        songs = [make_song(artist="Queen")]
        result = search_songs(songs, query="queen ac/dc", field="artist")
        assert len(result) == 0


# ---------------------------------------------------------------------------
# MULTIPLE RESULTS
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsMultipleResults:

    def test_query_matching_multiple_songs_returns_all(self):
        # "echo" is a substring of both "Neon Echo" and "Echo Park"
        songs = [
            make_song(artist="Neon Echo"),
            make_song(artist="Echo Park"),
            make_song(artist="Queen"),
        ]
        result = search_songs(songs, query="echo", field="artist")
        assert len(result) == 2

    def test_query_with_no_matches_returns_empty_list(self):
        # "Nirvana" does not appear in any artist field
        songs = [make_song(artist="Queen"), make_song(artist="AC/DC")]
        assert search_songs(songs, query="Nirvana", field="artist") == []


# ---------------------------------------------------------------------------
# FIELD PARAMETER
# ---------------------------------------------------------------------------

class TestRefactoredSearchSongsFieldParameter:

    def test_search_by_title_field(self):
        # "Thunder" is a prefix of "Thunderstruck" — partial match on title
        songs = [make_song(title="Thunderstruck"), make_song(title="Lo-fi Rain")]
        result = search_songs(songs, query="Thunder", field="title")
        assert len(result) == 1
        assert result[0]["title"] == "Thunderstruck"

    def test_search_by_genre_field(self):
        # "rock" matches both rock songs exactly, not the lofi song
        songs = [
            make_song(genre="rock"),
            make_song(genre="rock"),
            make_song(genre="lofi"),
        ]
        result = search_songs(songs, query="rock", field="genre")
        assert len(result) == 2

    def test_song_missing_searched_field_is_excluded(self):
        # song.get("artist", "") returns "" → normalized_query in "" → False for any non-empty query
        songs = [{"title": "No Artist", "genre": "pop", "energy": 5, "tags": []}]
        result = search_songs(songs, query="anything", field="artist")
        assert result == []

    def test_nonexistent_field_name_returns_empty(self):
        # No song has a "label" key — all values default to "" — nothing matches
        songs = [make_song(artist="Queen")]
        result = search_songs(songs, query="something", field="label")
        assert result == []
