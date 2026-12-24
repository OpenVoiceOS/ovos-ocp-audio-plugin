"""The busy page of a search, on the namespace stacks of the real ovos-gui."""
import time
import unittest
from threading import Thread
from unittest.mock import patch

from ovos_bus_client import Message
from ovos_bus_client.session import Session
from ovos_gui.namespace import NamespaceManager
from ovos_utils.fakebus import FakeBus
from ovos_utils.ocp import PlayerState

from ovos_plugin_common_play.ocp.constants import OCP_ID
from ovos_plugin_common_play.ocp.player import OCPMediaPlayer
from ovos_plugin_common_play.ocp.status import MediaType, PlaybackType

SECONDS = 1

track = {'media_type': MediaType.MUSIC,
         'playback': PlaybackType.AUDIO,
         'uri': 'https://example.com/track.mp3',
         'title': 'Track',
         'match_confidence': 65}


class TestSearchBusyPage(unittest.TestCase):
    def setUp(self):
        for name in ("search", "player"):
            seconds = patch(f"ovos_plugin_common_play.ocp.{name}.SEARCH_BUSY_SECONDS", SECONDS)
            seconds.start()
            self.addCleanup(seconds.stop)
        self.bus = FakeBus()
        self.screens = NamespaceManager(self.bus)
        self.player = OCPMediaPlayer(self.bus, settings={'disable_mpris': True,
                                                         'validate_source': False})
        self.addCleanup(self.player.shutdown)

    def send(self, topic, session="default", data=None):
        self.bus.emit(Message(f"ovos.common_play.{topic}", data or {},
                              {"session": Session(session).serialize()}))

    def pages(self, session="default"):
        """What the screens of the session show, or None at rest."""
        namespace = self.screens.get_active_namespace(session)
        if namespace is None:
            return None
        self.assertEqual(OCP_ID, namespace.skill_id)
        return namespace.page_names

    def wait_for_rest(self, session="default"):
        end = time.monotonic() + SECONDS * 5
        while self.pages(session) and time.monotonic() < end:
            time.sleep(0.05)
        self.assertIsNone(self.pages(session))

    def test_the_page_closes_only_in_the_session_that_ended_its_search(self):
        for ended, other in (("kitchen", "office"), ("office", "default")):
            with self.subTest(ended=ended, other=other):
                self.send("search.start", ended)
                self.send("search.start", other)
                self.send("search.end", ended)
                self.assertEqual(["busy"], self.pages(ended))
                self.wait_for_rest(ended)
                self.assertEqual(["busy"], self.pages(other))

    def test_a_search_in_another_session_does_not_keep_the_page(self):
        self.send("search.start", "kitchen")
        self.send("search.end", "kitchen")
        self.send("search.start", "office")
        self.wait_for_rest("kitchen")
        self.assertEqual(["busy"], self.pages("office"))

    def test_a_new_search_in_the_same_session_keeps_the_page(self):
        self.send("search.start")
        self.send("search.end")
        self.send("search.start")
        time.sleep(SECONDS * 2)
        self.assertEqual(["busy"], self.pages())

    def test_the_page_stays_while_the_stream_is_extracted(self):
        self.send("search.start")
        self.send("search.end")
        with patch.object(self.player, "play") as play:
            self.send("play", data={"media": track})
        play.assert_called_once()
        time.sleep(SECONDS * 2)
        self.assertEqual(["busy"], self.pages())

    def test_the_player_page_replaces_the_busy_page(self):
        self.send("search.start")
        self.send("search.end")
        with patch.object(self.player, "validate_stream", return_value=True):
            self.send("play", data={"media": track})
        time.sleep(SECONDS * 2)
        self.assertEqual("PlayerLoader", self.pages()[0])

    def test_a_search_without_results_during_music_returns_to_the_player(self):
        for state in (PlayerState.PLAYING, PlayerState.PAUSED):
            with self.subTest(state=state):
                self.player.state = state
                self.send("search.start")
                self.assertEqual(["busy"], self.pages())
                self.send("search.end")
                time.sleep(SECONDS * 2)
                self.assertEqual("PlayerLoader", self.pages()[0])

    def test_the_results_of_a_search_during_music_stay(self):
        # the bus client runs each handler in a thread of its own
        for gap in (0.01, 0.1):
            with self.subTest(gap=gap):
                self.player.state = PlayerState.PLAYING
                self.send("search.start")
                end = Thread(target=self.send, args=("search.end",))
                response = Thread(target=self.send, args=("search.response",),
                                  kwargs={"data": {"results": [track]}})
                end.start()
                time.sleep(gap)
                response.start()
                end.join()
                response.join()
                self.assertEqual(["SuggestionsView"], self.pages())
                time.sleep(SECONDS * 2)
                self.assertEqual(["SuggestionsView"], self.pages())

    def test_a_search_of_a_satellite_leaves_the_local_player_page(self):
        self.player.validate_source = True
        self.player.state = PlayerState.PLAYING
        self.player.gui.show_player()
        self.send("search.start", "kitchen")
        self.send("search.end", "kitchen")
        self.assertEqual(["busy"], self.pages("kitchen"))
        self.wait_for_rest("kitchen")
        self.assertEqual("PlayerLoader", self.pages()[0])

    def test_the_page_closes_when_the_only_track_does_not_play(self):
        self.send("search.start")
        self.send("search.end")
        with patch.object(self.player, "validate_stream", return_value=False):
            self.send("play", data={"media": track})
        self.wait_for_rest()


if __name__ == "__main__":
    unittest.main()
