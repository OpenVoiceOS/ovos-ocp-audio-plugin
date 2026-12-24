# Bus messages

<!-- agent-hint
covers: each message that this package handles or sends
source: ovos_plugin_common_play/__init__.py, ovos_plugin_common_play/ocp/
generated: no
verify: python3 docs/check_examples.py
see: playback.md
-->

This page lists the messagebus interface of the player, for authors of clients and skills.
A reply has the message type plus `.response`, unless the table gives another type.

## Messages the player acts on

### Playback control

| Message | Data | Effect or reply |
| :--- | :--- | :--- |
| `ovos.common_play.play` | `media`, `playlist`, `disambiguation`, `repeat` | Play an entry |
| `ovos.common_play.pause` | | Pause |
| `ovos.common_play.resume` | | Resume |
| `ovos.common_play.stop` | | Stop and clear the queue |
| `ovos.common_play.next` | | Next track |
| `ovos.common_play.previous` | | Previous track |
| `ovos.common_play.seek` | `seconds` (offset) or `seekValue` (milliseconds) | Seek |
| `ovos.common_play.set_track_position` | `position` (milliseconds) | Seek |
| `ovos.common_play.shuffle.set` | | Shuffle on |
| `ovos.common_play.shuffle.unset` | | Shuffle off |
| `ovos.common_play.repeat.set` | | Queue repeat on |
| `ovos.common_play.repeat.unset` | | Repeat off |
| `ovos.common_play.duck` | | Pause if playing |
| `ovos.common_play.unduck` | | Resume after a duck |
| `recognizer_loop:record_begin` | | Pause if playing |
| `recognizer_loop:record_end` | | Resume after that pause |

The player also stops on `ovos.stop`, which it handles through the application class of `ovos-workshop`.

### Queue and search results

| Message | Data | Effect or reply |
| :--- | :--- | :--- |
| `ovos.common_play.playlist.set` | `tracks` | Replace the queue |
| `ovos.common_play.playlist.queue` | `tracks` | Add to the queue |
| `ovos.common_play.playlist.clear` | | Clear the queue |
| `ovos.common_play.search.populate` | `playlist`, `replace`, `sort_by_conf` | Change the search results |
| `ovos.common_play.search.response` | `results` | Show the search results |
| `ovos.common_play.search.start` | | Show the search page |
| `ovos.common_play.search.end` | | Close the search page after a short delay |
| `ovos.common_play.announce` | `skill_id`, `skill_name`, `thumbnail`, `featured_tracks`, `media_type` | Register a media skill. With featured tracks, the home page lists it |
| `ovos.common_play.skills.detach` | `skill_id` | Remove that skill |

### Status and queries

| Message | Data | Effect or reply |
| :--- | :--- | :--- |
| `ovos.common_play.ping` | | Reply `ovos.common_play.pong` |
| `ovos.common_play.SEI.get` | | Reply: `SEI`, the extractor identifiers |
| `ovos.common_play.player.status` | | Reply: `state`, `media_state`, `shuffle`, `repeat` |
| `ovos.common_play.get_track_length` | | Reply: `length`, in seconds when the audio service gives it, else the `length` of the track data in milliseconds |
| `ovos.common_play.get_track_position` | | Reply: `position`, in seconds when the audio service gives it, else the last value of `ovos.common_play.playback_time` |
| `ovos.common_play.track_info` | | Reply: the track data |
| `ovos.common_play.list_backends` | | Reply: the audio backends |
| `ovos.common_play.player.state` | `state` | Update the player state |
| `ovos.common_play.media.state` | `state` | Update the media state |
| `ovos.common_play.track.state` | `state` | Update the track state |
| `ovos.common_play.playback_time` | `length`, `position` | Update the progress |
| `mycroft.audio.service.play` | `tracks` | Keep the data of a track that another client plays |
| `mycroft.audio.playing_track` | | Mark the track as playing |
| `mycroft.audio.service.track_info_reply` | track data | Update the track data |

### Screen

| Message | Data | Effect or reply |
| :--- | :--- | :--- |
| `ovos.common_play.home` | | Show the home page, or the player page while media plays |
| `ovos.common_play.playlist.play` | `playlistData` | Play an entry of the queue |
| `ovos.common_play.search.play` | `playlistData` | Play a search result |
| `ovos.common_play.skill.play` | `skill_id`, `playlist` | Show the featured media of a skill |
| `ovos.common_play.gui.enable_app_timeout` | `enabled` | Set `app_view_timeout_enabled` |
| `ovos.common_play.gui.set_app_timeout` | `timeout` | Set `app_view_timeout` |
| `ovos.common_play.gui.timeout.mode` | `mode` | Set `app_view_timeout_mode` |
| `gui.player.media.service.sync.status` | `state` | Update the player state |
| `gui.player.media.service.get.next` | | Next track |
| `gui.player.media.service.get.previous` | | Previous track |
| `gui.player.media.service.get.repeat` | | Step the repeat mode |
| `gui.player.media.service.get.shuffle` | | Change shuffle |
| `gui.player.media.service.get.meta` | | Reply `gui.player.media.service.set.meta` |
| `gui.player.media.service.set.meta` | `title`, `image`, `artist` | Keep the track data |

## Messages the player sends

For audio playback, the player also uses the `mycroft.audio.service.*` messages of the audio service.

| Message | When |
| :--- | :--- |
| `ovos.common_play.pong` | Reply to `ping` |
| `ovos.common_play.player.state` | The player state changes |
| `ovos.common_play.media.state` | The media state changes |
| `ovos.common_play.track.state` | Playback of a track starts |
| `ovos.common_play.<skill_id>.play` | A skill entry starts |
| `ovos.common_play.<skill_id>.pause` | Pause of a skill entry |
| `ovos.common_play.<skill_id>.resume` | Resume of a skill entry |
| `ovos.common_play.<skill_id>.stop` | Stop of a skill entry |
| `ovos.common_play.<skill_id>.next` | Next on a skill entry |
| `ovos.common_play.<skill_id>.prev` | Previous on a skill entry |
| `ovos.common_play.search.stop` | Stop |
| `ovos.common_play.skills.get` | The home page asks for media skills |
| `gui.player.media.service.play` | Video playback starts |
| `gui.player.media.service.pause` | Pause on the screen player |
| `gui.player.media.service.resume` | Resume on the screen player |
| `gui.player.media.service.stop` | Stop on the screen player |
| `gui.player.media.service.set.meta` | The track data changes |
| `homescreen.manager.show_active` | The screen delay ends |
| `mycroft.volume.get` | An MPRIS client reads the volume |
| `mycroft.volume.set` | An MPRIS client sets the volume |

---
[← Prev](standalone.md) · [Home](index.md)
