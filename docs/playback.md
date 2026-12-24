# Playback

<!-- agent-hint
covers: media entries, playback types, the queue, errors, ducking, sessions, the screen and known limits
source: ovos_plugin_common_play/ocp/player.py, ovos_plugin_common_play/ocp/media.py, ovos_plugin_common_play/ocp/gui.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you what the player does with a play request and with the commands that follow it.

## Control playback from Python

Each command is one bus message.
`bus` and `Message` are those of the [README example](../README.md#example), before `bus.close()`.

```python
bus.emit(Message("ovos.common_play.pause"))
bus.emit(Message("ovos.common_play.resume"))
bus.emit(Message("ovos.common_play.next"))
bus.emit(Message("ovos.common_play.stop"))
```

## Media entries

A media entry is a dictionary.
A single track needs a `uri` and a `playback` type.
Instead of the `uri`, it can have an `extractor_id` and a `stream`, the address that this extractor reads.
Without a `playback` type, such an entry plays as audio unless the extractor gives another type.
`title`, `artist`, `image` and `length` describe the track on the screen.

A `play` request has these keys:

| Key | Content |
| :--- | :--- |
| `media` | The entry to play |
| `playlist` | The queue. Without it, the queue is the `media` entry |
| `disambiguation` | The search results. The player sorts them by match confidence |
| `repeat` | `true` turns queue repeat on |

## Playback types

| Type | Value | What the player does |
| :--- | :--- | :--- |
| `AUDIO` | `2` | Sends the `uri` to the audio service of `ovos-audio` |
| `AUDIO_SERVICE` | `3` | The same as `AUDIO` |
| `VIDEO` | `1` | Sends the `uri` to the screen with `gui.player.media.service.play` |
| `SKILL` | `0` | Sends `ovos.common_play.<skill_id>.play`, and the skill plays |
| `WEBVIEW` | `5` | Shows the web page on the screen |
| `MPRIS` | `4` | Set by the player for another media player. Do not send it |
| `UNDEFINED` | `100` | Not playable |

For audio, the player names one of the `preferred_audio_services`.
`ovos-audio` uses that backend when it supports the URI scheme.
With `force_audioservice`, or `playback_mode` `40`, a video entry plays as audio.

## Stream extraction

Before playback, the player gives the `uri` to the installed stream extractor plugins.
A plugin turns a page address into a stream address, and can add track data.
A `uri` in the form `<extractor>//<address>` names the extractor.
The player answers `ovos.common_play.SEI.get` with the list of extractor identifiers.

## The queue

`next` does the first step in this list that applies:

1. Track repeat is on: play the same track.
2. Shuffle is on: play a random track of the queue. On the last track, or in a queue of one track, play the next search result, also with `merge_search` off. With no search results, `next` then fails and playback stays paused.
3. The queue has a later track: play it.
4. `merge_search` is on and the search results have more entries: play the next result that is not in the queue.
5. Queue repeat is on: move to the start of the queue, but play the last track again. The `next` after that plays the second track.
6. Leave playback paused. If there are search results, show the page with the queue and the search results. The queue is in view.

For a `SKILL` entry, `next` and `previous` go to the skill.
For an `MPRIS` entry, they go to the other player.

`previous` goes to the track before this one in the queue, also with shuffle on.
On the first track, it only pauses.

At the end of a track, the player does a `next` when `autoplay` is on and the queue has a later track.
In the other cases, playback ends.

`stop` clears the queue and stops the search.
It also stops playback, but not for a `WEBVIEW` or `MPRIS` entry.
The `ovos.stop` message has the same effect as `stop`.

The repeat button of the screen steps through off, queue repeat and track repeat.

## Errors

When the audio service reports invalid media, the screen shows a notification.
With `autoplay` on, the player then tries the next track.

A `play` request fails with an error when `media` has no `uri`, no `extractor_id` and no `playlist`.
An empty value counts as missing, and playback does not start.

## Pause while OVOS listens or speaks

The player pauses on `recognizer_loop:record_begin`.
It resumes on `recognizer_loop:record_end`.

To pause media while OVOS speaks, set `tts.ocp_duck` to `true` in `mycroft.conf`.
`ovos-audio` then sends `ovos.common_play.duck` and `ovos.common_play.unduck` around speech.
It sends neither when `tts.pulse_duck` is `true`.
Leave `tts.ocp_cork` at `false`: the player does not act on the `cork` message, and `ocp_cork` overrides `ocp_duck`.

## Sessions

The player does the commands `play`, `pause`, `resume`, `next`, `previous` and `seek` only for the `default` session.
It does not play an `ovos.common_play.play` request from a HiveMind satellite that sends its own session.

The player handles these messages from each session:

- `ovos.stop` and `ovos.common_play.stop`
- `ovos.common_play.playlist.play`, `ovos.common_play.search.play` and `ovos.common_play.skill.play`

The player sends its audio commands in the session of the message that it handles.
The audio service of `ovos-audio` acts only on the `default` session.
When a stop message comes from another session, the player clears the queue, but the audio continues.
When `playlist.play` or `search.play` comes from another session, an audio entry does not start.

## The screen

The package ships Qt5 QML pages in `ovos_plugin_common_play/ocp/res/gui/qt5`.
The player shows them through `ovos-gui`, and a GUI client renders them.

| Content | Page |
| :--- | :--- |
| Audio and skill playback | `OVOSSyncPlayer` |
| Video with QtAV | `OVOSVideoPlayerQtAv` |
| Video without QtAV | `OVOSVideoPlayer` |
| Web page | `OVOSWebPlayer` |
| Home page (`ovos.common_play.home` while no media plays) | `Home` |
| Search results and queue | `SuggestionsView` |

With `video_player_backend` set to `auto`, the player picks QtAV when it finds QtAV files on its own machine.

With `app_view_timeout_enabled`, the player sends `homescreen.manager.show_active` after `app_view_timeout` seconds.

## Limits

- At the end of the last track of the queue, playback ends, also with repeat on.
- When each search result is already in the queue, `next` on the last track of the queue can block the player. Set `merge_search` to `false` to prevent this.
- A `seek` message with `seconds` adds an offset in milliseconds to a position in seconds. The player seeks to a wrong position in audio service playback. Use `set_track_position` with a `position` in milliseconds.

---
[Home](index.md) · [Next →](mpris.md)
