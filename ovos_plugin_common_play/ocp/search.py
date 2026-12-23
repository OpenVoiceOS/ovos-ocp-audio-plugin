import time
from threading import RLock

from ovos_bus_client.message import Message
from ovos_utils.log import LOG
from ovos_utils.ocp import MediaType, PlayerState, Playlist

from ovos_plugin_common_play.ocp.base import OCPAbstractComponent
from ovos_plugin_common_play.ocp.gui import SEARCH_BUSY_SECONDS
from ovos_plugin_common_play.ocp.utils import require_default_session


class OCPSearch(OCPAbstractComponent):
    def __init__(self, player=None):  # OCPMediaPlayer
        super(OCPSearch, self).__init__(player)
        self.search_playlist = Playlist()
        self.ocp_skills = {}
        self.featured_skills = {}
        self.search_lock = RLock()
        if player:
            self.bind(player)

    def bind(self, player):  # OCPMediaPlayer
        self._player = player
        self.add_event("ovos.common_play.skills.detach",
                       self.handle_ocp_skill_detach)
        self.add_event("ovos.common_play.announce",
                       self.handle_skill_announce)
        self.add_event("ovos.common_play.search.start",
                       self.handle_search_start)
        self.add_event("ovos.common_play.search.end",
                       self.handle_search_end)
        self.add_event("ovos.common_play.search.response",
                       self.handle_search_response)

    def handle_search_start(self, message):
        self.gui.show_busy("Searching...")

    def handle_search_end(self, message):
        # results or not, the pipeline sends search.end before any play
        # request, and that request keeps the page
        self.gui.show_busy("Searching...", persist=SEARCH_BUSY_SECONDS)
        self._return_to_player(message)

    @require_default_session()
    def _return_to_player(self, message):
        """Show the media that still plays. The player is the local one, so a
        search in another session does not get its page. The results page
        comes from another thread and must be the last one, so do not wait."""
        if self._player.state != PlayerState.STOPPED:
            self.gui.show_player_pages()

    @property
    def validate_source(self):
        return self._player.validate_source

    @require_default_session()
    def handle_search_response(self, message):
        # the OCP pipeline answers a GUI search with all results; show them
        results = message.data.get("results") or []
        if not results:
            return
        self._player.media.search_playlist.replace(results)
        self.gui.update_search_results()
        self.gui.manage_display("disambiguation")

    def shutdown(self):
        self.remove_event("ovos.common_play.announce")
        self.remove_event("ovos.common_play.skills.detach")
        self.remove_event("ovos.common_play.search.start")
        self.remove_event("ovos.common_play.search.end")
        self.remove_event("ovos.common_play.search.response")

    def handle_skill_announce(self, message):
        skill_id = message.data.get("skill_id")
        skill_name = message.data.get("skill_name") or skill_id
        img = message.data.get("thumbnail")
        has_featured = bool(message.data.get("featured_tracks"))
        media_type = message.data.get("media_type") or [MediaType.GENERIC]

        if skill_id not in self.ocp_skills:
            LOG.debug(f"Registered {skill_id}")
            self.ocp_skills[skill_id] = []

        if has_featured:
            LOG.debug(f"Found skill with featured media: {skill_id}")
            self.featured_skills[skill_id] = {
                "skill_id": skill_id,
                "skill_name": skill_name,
                "thumbnail": img,
                "media_type": media_type
            }

    def handle_ocp_skill_detach(self, message):
        skill_id = message.data["skill_id"]
        if skill_id in self.ocp_skills:
            self.ocp_skills.pop(skill_id)
        if skill_id in self.featured_skills:
            self.featured_skills.pop(skill_id)

    def get_featured_skills(self, adult=False):
        # trigger a presence announcement from all loaded ocp skills
        self.bus.emit(Message("ovos.common_play.skills.get"))
        time.sleep(0.2)
        skills = list(self.featured_skills.values())
        if adult:
            return skills
        return [s for s in skills
                if MediaType.ADULT not in s["media_type"] and
                MediaType.HENTAI not in s["media_type"]]
