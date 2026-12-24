# OVOS Common Play (OCP) audio plugin

<!-- agent-hint
covers: what the plugin does, install, the mycroft.conf block, the config keys, one bus example
source: pyproject.toml, ovos_plugin_common_play/__init__.py, ovos_plugin_common_play/ocp/player.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

![OCP logo](ovos_plugin_common_play/ocp/res/gui/OCP.png)

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin is the OVOS Common Play (OCP) media player of [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio).
It plays the media in a play request, keeps the play queue and connects to other media players through MPRIS.

This package defines no voice commands.
The OCP pipeline plugin of `ovos-core` matches a play request, searches for media and sends the result to this player.

## Install

```bash
uv pip install --prerelease=allow "ovos-plugin-common-play[extractors]"
```

The stable release 1.3.1 requires `ovos-bus-client` below 2.0.0.
These pages describe the prereleases.

Install the package in the environment that runs `ovos-audio`, then restart `ovos-audio`.
The `extras` extra of `ovos-audio` installs this package too.
The `extractors` extra installs the stream extractor plugins and `ovos-media-plugin-cli`.

## Configuration

`ovos-audio` starts the player with the block `Audio.backends.OCP` of `mycroft.conf`.
The default OVOS configuration has this block, so you do not have to add it.

```json
{
  "Audio": {
    "backends": {
      "OCP": {
        "type": "ovos_common_play",
        "preferred_audio_services": ["mpv", "vlc", "simple"],
        "disable_mpris": true,
        "manage_external_players": false
      }
    }
  }
}
```

- The name of the block must be `OCP`.
- The player uses `type` to tell this block apart from the audio backends.
- `ovos-audio` does not read `active` to start the player.
- To turn the player off, set `"disable_ocp": true` at the top level of `mycroft.conf`.
- `ovos-audio` logs a warning that OCP moved to `ovos-media`. If you use `ovos-media`, set `"disable_ocp": true`.

The player reads these keys. The "Default" column gives the value in the code, for a key that is not set.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `mode` | `"auto"` | `auto` uses a player that answers on the bus, or starts one. `external` starts no player. Another value starts one. |
| `preferred_audio_services` | `["vlc", "simple"]` | Names of `Audio.backends` entries in order. The player takes the first name that the configuration has, or `simple`. |
| `autoplay` | `true` | At the end of a track, play the next track of the queue. After a playback error, try the next track. |
| `merge_search` | `true` | After the last track of the queue, `next` continues with the search results. |
| `playback_mode` | not set | Only the value `40` has an effect: video entries play as audio. |
| `force_audioservice` | `false` | Play video entries as audio. |
| `video_player_backend` | `"auto"` | Video page of the screen: `auto`, `qtav` or `native`. |
| `disable_mpris` | not set | `true` turns [MPRIS](docs/mpris.md) off. The default OVOS configuration sets `true`. |
| `manage_external_players` | `false` | Show and control other MPRIS players. |
| `dbus_type` | `"session"` | D-Bus for MPRIS: `session` or `system`. |
| `app_view_timeout_enabled` | `false` | Return the screen to the home screen after a delay. |
| `app_view_timeout` | `30` | The delay in seconds. |
| `app_view_timeout_mode` | `"all"` | `all` starts the delay when the player page shows. `pause` starts it when another component, for example the screen player, reports a pause. A pause command to OCP does not start it. |

The `OCPPluginConfig` dictionary in the package lists more keys.
This package does not read them, except `active`, which only `load_service` reads.
`ovos-audio` does not call `load_service`.

The player also has a settings file, by default `~/.config/mycroft/apps/ovos.common_play/settings.json`.
It reads this file, then adds the block of `mycroft.conf` on top of it:

- A value in the block replaces the value in the file.
- A list in the block is added to the list in the file.
- The values `0`, `""`, `[]` and `null` do not replace a value.

The player saves the merged settings to the file.
To remove a key or to change the order of a list, edit the file too.

## Example

This program asks the player to play one track.
It needs a running messagebus and `ovos-audio`.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait()

track = {"uri": "https://example.com/song.mp3",
         "title": "Example song",
         "playback": 2}  # PlaybackType.AUDIO
bus.emit(Message("ovos.common_play.play",
                 {"media": track, "playlist": [track]}))
bus.close()
```

## Documentation

[docs/index.md](docs/index.md) gives the reading order.

| Page | What you get there |
| :--- | :--- |
| [Playback](docs/playback.md) | Media entries, playback types, the queue, ducking, the screen, limits |
| [MPRIS](docs/mpris.md) | Control of OCP from other programs, and control of other players |
| [Standalone mode](docs/standalone.md) | The `ovos-ocp-standalone` command |
| [Bus messages](docs/bus-messages.md) | The messages that the player acts on and sends |
| [OVOS technical manual: OCP audio plugin](https://openvoiceos.github.io/beta-technical-manual/ocp-audio-plugin/) | How the player fits in OpenVoiceOS |

## License

[Apache License 2.0](LICENSE)
