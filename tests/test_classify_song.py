import pytest
from playlist_logic import classify_song

BASE_PROFILE = {
    "hype_min_energy": 7,
    "chill_max_energy": 3,
    "favorite_genre": "rock",
    "include_mixed": True,
}


def make_song(title="Test Song", genre="pop", energy=5):
    return {"title": title, "artist": "Artist", "genre": genre, "energy": energy, "tags": []}


# ---------------------------------------------------------------------------
# HYPE
# ---------------------------------------------------------------------------

class TestClassifySongHype:

    def test_energy_exactly_at_hype_min_is_hype(self):
        assert classify_song(make_song(energy=7), BASE_PROFILE) == "Hype"

    def test_energy_above_hype_min_is_hype(self):
        assert classify_song(make_song(energy=10), BASE_PROFILE) == "Hype"

    def test_favorite_genre_is_hype_even_with_low_energy(self):
        # genre match takes priority over energy
        assert classify_song(make_song(genre="rock", energy=1), BASE_PROFILE) == "Hype"

    def test_genre_keyword_rock_is_hype(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="rock", energy=5), profile) == "Hype"

    def test_genre_keyword_punk_is_hype(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="punk", energy=5), profile) == "Hype"

    def test_genre_keyword_party_is_hype(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="party", energy=5), profile) == "Hype"

    def test_hype_keyword_genre_overrides_low_energy(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="punk", energy=1), profile) == "Hype"


# ---------------------------------------------------------------------------
# CHILL
# ---------------------------------------------------------------------------

class TestClassifySongChill:

    def test_energy_exactly_at_chill_max_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="jazz", energy=3), profile) == "Chill"

    def test_energy_below_chill_max_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="jazz", energy=1), profile) == "Chill"

    def test_missing_energy_defaults_to_zero_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        s = {"title": "No Energy Song", "artist": "X", "genre": "jazz", "tags": []}
        assert classify_song(s, profile) == "Chill"

    # --- BUG 1: the three tests below currently FAIL ---
    # is_chill_keyword checks `title` instead of `genre`, so chill-genre songs
    # with energy 4-6 fall into Mixed instead of Chill.

    def test_lofi_genre_mid_energy_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="lofi", energy=5), profile) == "Chill"

    def test_ambient_genre_mid_energy_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="ambient", energy=5), profile) == "Chill"

    def test_sleep_genre_mid_energy_is_chill(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="sleep", energy=5), profile) == "Chill"


# ---------------------------------------------------------------------------
# MIXED
# ---------------------------------------------------------------------------

class TestClassifySongMixed:

    def test_mid_energy_neutral_genre_is_mixed(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="jazz", energy=5), profile) == "Mixed"

    def test_energy_just_above_chill_max_is_mixed(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="jazz", energy=4), profile) == "Mixed"

    def test_energy_just_below_hype_min_is_mixed(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(genre="jazz", energy=6), profile) == "Mixed"

    def test_chill_keyword_in_title_but_neutral_genre_is_mixed(self):
        # Bug 1 side-effect: title "ambient vibes" currently triggers Chill
        # incorrectly. After fix this test passes (title is irrelevant).
        profile = {**BASE_PROFILE, "favorite_genre": "other"}
        assert classify_song(make_song(title="ambient vibes", genre="jazz", energy=5), profile) == "Mixed"


# ---------------------------------------------------------------------------
# BOUNDARY / CUSTOM THRESHOLDS
# ---------------------------------------------------------------------------

class TestClassifySongBoundaries:

    def test_custom_hype_threshold_respected(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other", "hype_min_energy": 5}
        assert classify_song(make_song(genre="jazz", energy=5), profile) == "Hype"
        assert classify_song(make_song(genre="jazz", energy=4), profile) == "Mixed"

    def test_custom_chill_threshold_respected(self):
        profile = {**BASE_PROFILE, "favorite_genre": "other", "chill_max_energy": 5}
        assert classify_song(make_song(genre="jazz", energy=5), profile) == "Chill"
        assert classify_song(make_song(genre="jazz", energy=6), profile) == "Mixed"

    def test_hype_min_equals_chill_max_energy_goes_to_hype(self):
        # When thresholds overlap, Hype condition is checked first
        profile = {**BASE_PROFILE, "favorite_genre": "other", "hype_min_energy": 5, "chill_max_energy": 5}
        assert classify_song(make_song(genre="jazz", energy=5), profile) == "Hype"

    def test_no_profile_keys_uses_defaults(self):
        # empty profile falls back to internal defaults (hype>=7, chill<=3)
        assert classify_song(make_song(genre="jazz", energy=9), {}) == "Hype"
        assert classify_song(make_song(genre="jazz", energy=1), {}) == "Chill"
        assert classify_song(make_song(genre="jazz", energy=5), {}) == "Mixed"

