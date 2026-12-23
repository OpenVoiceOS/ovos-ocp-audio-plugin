import time
import unittest
from threading import Event
from unittest.mock import patch

from ovos_bus_client import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus

from ovos_plugin_common_play.ocp.player import OCPMediaPlayer
from ovos_plugin_common_play.ocp.status import MediaType, PlaybackType

GRACE = 0.1

track = {'media_type': MediaType.MUSIC,
         'playback': PlaybackType.AUDIO,
         'uri': 'https://example.com/track.mp3',
         'title': 'Track',
         'match_confidence': 65}


@patch("ovos_plugin_common_play.ocp.gui.SEARCH_SPINNER_GRACE_SECONDS", GRACE)
class TestSearchSpinner(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.player = OCPMediaPlayer(self.bus,
                                     settings={'disable_mpris': True})
        self.busy_removed = Event()

        def on_page_delete(message):
            if "busy" in message.data.get("page_names", []):
                self.busy_removed.set()

        self.bus.on("gui.page.delete", on_page_delete)

    def tearDown(self):
        self.player.shutdown()

    def test_spinner_removed_when_search_ends_without_playback(self):
        # pipeline found nothing: search.end, reset, "cant.play", no play request
        self.bus.emit(Message("ovos.common_play.search.start"))
        self.bus.emit(Message("ovos.common_play.search.end"))
        self.bus.emit(Message("ovos.common_play.reset"))
        self.assertTrue(self.busy_removed.wait(GRACE * 20))

    def test_spinner_kept_until_player_when_playback_follows(self):
        # successful search: a play request arrives right after search.end;
        # the spinner must stay up (stream extraction) until show_player()
        self.bus.emit(Message("ovos.common_play.search.start"))
        self.bus.emit(Message("ovos.common_play.search.end"))
        with patch.object(self.player, "play") as play:
            self.bus.emit(Message("ovos.common_play.play", {"media": track}))
        play.assert_called_once()
        time.sleep(GRACE * 3)
        self.assertFalse(self.busy_removed.is_set())

    def test_new_search_cancels_pending_removal(self):
        self.bus.emit(Message("ovos.common_play.search.start"))
        self.bus.emit(Message("ovos.common_play.search.end"))
        self.bus.emit(Message("ovos.common_play.search.start"))
        time.sleep(GRACE * 3)
        self.assertFalse(self.busy_removed.is_set())


@patch("ovos_plugin_common_play.ocp.gui.SEARCH_SPINNER_GRACE_SECONDS", GRACE)
class TestSearchSpinnerPerSession(unittest.TestCase):
    """The busy page closes in the session that searched."""

    def setUp(self):
        self.bus = FakeBus()
        self.player = OCPMediaPlayer(self.bus, settings={'disable_mpris': True})
        self.addCleanup(self.player.shutdown)
        self.removed = []  # session ids
        self.bus.on("gui.page.delete", lambda m: self.removed.append(
            m.context["session"]["session_id"]))

    def search(self, session_id, *phases):
        for phase in phases:
            self.bus.emit(Message(f"ovos.common_play.search.{phase}", {},
                                  {"session": Session(session_id).serialize()}))

    def test_the_page_closes_in_the_session_that_searched(self):
        self.search("kitchen", "start", "end")
        time.sleep(GRACE * 5)
        self.assertEqual(["kitchen"], self.removed)

    def test_a_second_session_does_not_keep_the_page_of_the_first(self):
        self.search("kitchen", "start", "end")
        self.search("office", "start")
        time.sleep(GRACE * 5)
        self.assertEqual(["kitchen"], self.removed)
        self.search("office", "end")
        time.sleep(GRACE * 5)
        self.assertEqual(["kitchen", "office"], self.removed)

    def test_nothing_is_removed_after_the_shutdown(self):
        self.search("kitchen", "start", "end")
        self.player.gui.shutdown()
        time.sleep(GRACE * 5)
        self.assertEqual([], self.removed)


if __name__ == "__main__":
    unittest.main()
