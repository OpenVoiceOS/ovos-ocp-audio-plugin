import unittest
from unittest.mock import patch

from ovos_bus_client import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus

from ovos_plugin_common_play.ocp.player import OCPMediaPlayer
from ovos_plugin_common_play.ocp.status import MediaType, PlaybackType


def entry(n):
    return {'media_type': MediaType.MUSIC,
            'playback': PlaybackType.AUDIO,
            'uri': f'https://example.com/{n}.mp3',
            'title': f'Track {n}',
            'match_confidence': 60 + n}


class TestSearchResponse(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.player = OCPMediaPlayer(self.bus,
                                     settings={'disable_mpris': True})

    def tearDown(self):
        self.player.shutdown()

    def test_results_fill_search_playlist_and_show_disambiguation(self):
        results = [entry(1), entry(2)]
        with patch.object(self.player.gui, "manage_display") as manage:
            # shape emitted by the OCP pipeline's handle_search_query
            self.bus.emit(Message("ovos.common_play.search.response",
                                  {"results": results, "best": results[1],
                                   "media_type_conf": 0.9}))
        self.assertEqual([e.uri for e in self.player.media.search_playlist.entries],
                         ["https://example.com/1.mp3",
                          "https://example.com/2.mp3"])
        manage.assert_called_once_with("disambiguation")
        self.assertEqual(len(self.player.gui["searchModel"]["data"]), 2)

    def test_empty_results_change_nothing(self):
        self.player.media.search_playlist.replace([entry(1)])
        with patch.object(self.player.gui, "manage_display") as manage:
            self.bus.emit(Message("ovos.common_play.search.response",
                                  {"results": [], "best": None,
                                   "media_type_conf": 0.1}))
        self.assertEqual(len(self.player.media.search_playlist.entries), 1)
        manage.assert_not_called()

    def _respond(self, session_id):
        """Emit a search response in a session; return the pages it opened."""
        with patch.object(self.player.gui, "manage_display") as manage:
            self.bus.emit(Message("ovos.common_play.search.response",
                                  {"results": [entry(2)]},
                                  {"session": Session(session_id).serialize()}))
        return [call.args[0] for call in manage.call_args_list]

    def _uris(self):
        return [e.uri for e in self.player.media.search_playlist.entries]

    def test_the_search_of_a_satellite_leaves_the_local_player_alone(self):
        self.player.media.search_playlist.replace([entry(1)])
        self.assertEqual(self._respond("satellite:default"), [])
        self.assertEqual(self._uris(), ["https://example.com/1.mp3"])

    def test_the_default_session_is_the_local_player(self):
        self.assertEqual(self._respond("default"), ["disambiguation"])
        self.assertEqual(self._uris(), ["https://example.com/2.mp3"])

    def test_every_session_counts_without_validate_source(self):
        self.player.validate_source = False
        self.assertEqual(self._respond("satellite:default"), ["disambiguation"])
        self.assertEqual(self._uris(), ["https://example.com/2.mp3"])

    def test_shutdown_removes_handler(self):
        self.player.shutdown()
        with patch.object(self.player.gui, "manage_display") as manage:
            self.bus.emit(Message("ovos.common_play.search.response",
                                  {"results": [entry(1)]}))
        manage.assert_not_called()


if __name__ == "__main__":
    unittest.main()
