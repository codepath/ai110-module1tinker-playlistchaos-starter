# TESTING FUNCTION  FOR EDGE CASES: COUNTS, RATIO, AVERAGES, TOP ARTISTS

import pytest
from playlist_logic import compute_playlist_stats


def make_song(title="Song", artist="Artist", genre="pop", energy=5):
    return {"title": title, "artist": artist, "genre": genre, "energy": energy, "tags": []}


EMPTY_PLAYLISTS = {"Hype": [], "Chill": [], "Mixed": []}


# ---------------------------------------------------------------------------
# COUNTS
# ---------------------------------------------------------------------------

class TestPlaylistStatsCounts:

    def test_total_songs_all_empty(self):
        stats = compute_playlist_stats(EMPTY_PLAYLISTS)
        assert stats["total_songs"] == 0

    def test_total_songs_across_all_playlists(self):
        playlists = {
            "Hype":  [make_song(), make_song()],
            "Chill": [make_song()],
            "Mixed": [make_song(), make_song()],
        }
        assert compute_playlist_stats(playlists)["total_songs"] == 5

    def test_hype_count(self):
        playlists = {"Hype": [make_song(), make_song()], "Chill": [], "Mixed": []}
        assert compute_playlist_stats(playlists)["hype_count"] == 2

    def test_chill_count(self):
        playlists = {"Hype": [], "Chill": [make_song(), make_song(), make_song()], "Mixed": []}
        assert compute_playlist_stats(playlists)["chill_count"] == 3

    def test_mixed_count(self):
        playlists = {"Hype": [], "Chill": [], "Mixed": [make_song()]}
        assert compute_playlist_stats(playlists)["mixed_count"] == 1

    def test_missing_playlist_keys_default_to_zero(self):
        stats = compute_playlist_stats({})
        assert stats["total_songs"] == 0
        assert stats["hype_count"] == 0
        assert stats["chill_count"] == 0
        assert stats["mixed_count"] == 0


# ---------------------------------------------------------------------------
# HYPE RATIO
# Bug 2: total = len(hype) instead of len(all_songs)
#        ratio is always 1.0 whenever hype is non-empty
# ---------------------------------------------------------------------------

class TestPlaylistStatsHypeRatio:

    def test_hype_ratio_all_empty_is_zero(self):
        assert compute_playlist_stats(EMPTY_PLAYLISTS)["hype_ratio"] == 0.0

    def test_hype_ratio_no_hype_songs_is_zero(self):
        # passes even with bug — guard condition handles it correctly
        playlists = {"Hype": [], "Chill": [make_song(), make_song()], "Mixed": []}
        assert compute_playlist_stats(playlists)["hype_ratio"] == 0.0

    def test_hype_ratio_all_songs_are_hype_is_one(self):
        # passes even with bug — len(hype)/len(hype) == 1.0
        playlists = {"Hype": [make_song(), make_song()], "Chill": [], "Mixed": []}
        assert compute_playlist_stats(playlists)["hype_ratio"] == pytest.approx(1.0)

    # --- BUG 2: the three tests below currently FAIL ---

    def test_hype_ratio_half_of_all_songs(self):
        # 2 hype out of 4 total → 0.5, but bug gives 2/2 = 1.0
        playlists = {
            "Hype":  [make_song(energy=9), make_song(energy=8)],
            "Chill": [make_song(energy=2), make_song(energy=1)],
            "Mixed": [],
        }
        assert compute_playlist_stats(playlists)["hype_ratio"] == pytest.approx(0.5)

    def test_hype_ratio_one_out_of_six(self):
        # 1 hype out of 6 total → ~0.167, but bug gives 1/1 = 1.0
        playlists = {
            "Hype":  [make_song(energy=9)],
            "Chill": [make_song(energy=2), make_song(energy=1), make_song(energy=3)],
            "Mixed": [make_song(energy=5), make_song(energy=4)],
        }
        assert compute_playlist_stats(playlists)["hype_ratio"] == pytest.approx(1 / 6)

    def test_hype_ratio_two_out_of_three(self):
        playlists = {
            "Hype":  [make_song(energy=9), make_song(energy=8)],
            "Chill": [make_song(energy=2)],
            "Mixed": [],
        }
        assert compute_playlist_stats(playlists)["hype_ratio"] == pytest.approx(2 / 3)


# ---------------------------------------------------------------------------
# AVERAGE ENERGY
# Bug 3: sums energy of hype songs only but divides by all songs count
# ---------------------------------------------------------------------------

class TestPlaylistStatsAvgEnergy:

    def test_avg_energy_all_empty_is_zero(self):
        assert compute_playlist_stats(EMPTY_PLAYLISTS)["avg_energy"] == 0.0

    def test_avg_energy_all_songs_are_hype(self):
        # passes even with bug — hype == all_songs here
        playlists = {
            "Hype":  [make_song(energy=8), make_song(energy=10)],
            "Chill": [],
            "Mixed": [],
        }
        assert compute_playlist_stats(playlists)["avg_energy"] == pytest.approx(9.0)

    # --- BUG 3: the four tests below currently FAIL ---

    def test_avg_energy_across_all_three_playlists(self):
        # (9 + 3 + 6) / 3 = 6.0, but bug sums only hype → 9/3 = 3.0
        playlists = {
            "Hype":  [make_song(energy=9)],
            "Chill": [make_song(energy=3)],
            "Mixed": [make_song(energy=6)],
        }
        assert compute_playlist_stats(playlists)["avg_energy"] == pytest.approx(6.0)

    def test_avg_energy_only_chill_songs(self):
        # (2 + 4) / 2 = 3.0, but bug sums hype (empty) → 0/2 = 0.0
        playlists = {
            "Hype":  [],
            "Chill": [make_song(energy=2), make_song(energy=4)],
            "Mixed": [],
        }
        assert compute_playlist_stats(playlists)["avg_energy"] == pytest.approx(3.0)

    def test_avg_energy_only_mixed_songs(self):
        # (5 + 7) / 2 = 6.0, but bug sums hype (empty) → 0/2 = 0.0
        playlists = {
            "Hype":  [],
            "Chill": [],
            "Mixed": [make_song(energy=5), make_song(energy=7)],
        }
        assert compute_playlist_stats(playlists)["avg_energy"] == pytest.approx(6.0)

    def test_avg_energy_song_missing_energy_field_counts_as_zero(self):
        # (0 + 6) / 2 = 3.0, missing energy defaults to 0
        no_energy = {"title": "No Energy", "artist": "X", "genre": "pop", "tags": []}
        playlists = {
            "Hype":  [],
            "Chill": [no_energy],
            "Mixed": [make_song(energy=6)],
        }
        assert compute_playlist_stats(playlists)["avg_energy"] == pytest.approx(3.0)


# ---------------------------------------------------------------------------
# TOP ARTIST
# ---------------------------------------------------------------------------

class TestPlaylistStatsTopArtist:

    def test_top_artist_empty_playlists(self):
        stats = compute_playlist_stats(EMPTY_PLAYLISTS)
        assert stats["top_artist"] == ""
        assert stats["top_artist_count"] == 0

    def test_top_artist_single_song(self):
        playlists = {"Hype": [make_song(artist="Queen")], "Chill": [], "Mixed": []}
        stats = compute_playlist_stats(playlists)
        assert stats["top_artist"] == "Queen"
        assert stats["top_artist_count"] == 1

    def test_top_artist_counted_across_all_playlists(self):
        playlists = {
            "Hype":  [make_song(artist="Queen"), make_song(artist="AC/DC")],
            "Chill": [make_song(artist="Queen")],
            "Mixed": [],
        }
        stats = compute_playlist_stats(playlists)
        assert stats["top_artist"] == "Queen"
        assert stats["top_artist_count"] == 2

    def test_top_artist_tie_returns_one_of_them(self):
        playlists = {
            "Hype":  [make_song(artist="Queen"), make_song(artist="AC/DC")],
            "Chill": [],
            "Mixed": [],
        }
        stats = compute_playlist_stats(playlists)
        assert stats["top_artist"] in {"Queen", "AC/DC"}
        assert stats["top_artist_count"] == 1
