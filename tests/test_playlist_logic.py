import unittest

from playlist_logic import search_songs


class SearchSongsTest(unittest.TestCase):
    def setUp(self):
        self.songs = [
            {"title": "Track1", "artist": "dj calm", "genre": "electronic"},
            {"title": "Track2", "artist": "The DJ", "genre": "pop"},
            {"title": "Track3", "artist": "Calm DJ crew", "genre": "house"},
            {"title": "Track4", "artist": "Someone Else", "genre": "rock"},
        ]

    def test_partial_artist_search(self):
        # case-insensitive substring matching
        results = search_songs(self.songs, "dj", field="artist")
        self.assertEqual(len(results), 3)

    def test_full_artist_search(self):
        results = search_songs(self.songs, "dj calm", field="artist")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["artist"], "dj calm")

    def test_empty_query_returns_all(self):
        results = search_songs(self.songs, "", field="artist")
        self.assertEqual(len(results), len(self.songs))

    def test_genre_search(self):
        # verify other field works as expected
        results = search_songs(self.songs, "pop", field="genre")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["genre"], "pop")


if __name__ == "__main__":
    unittest.main()
