# MPRIS

<!-- agent-hint
covers: the MPRIS interface of OCP and the control of other players
source: ovos_plugin_common_play/ocp/mpris.py, ovos_plugin_common_play/ocp/player.py
generated: no
verify: python3 docs/check_examples.py
see: playback.md
-->

[MPRIS](https://specifications.freedesktop.org/mpris-spec/latest/) is a D-Bus interface for media control on Linux.
OCP uses it so that other programs can control OCP, and so that OCP can control other players.

## Turn MPRIS on

The default OVOS configuration turns MPRIS off.
This block turns it on, with control of other players:

```json
{
  "Audio": {
    "backends": {
      "OCP": {
        "type": "ovos_common_play",
        "disable_mpris": false,
        "manage_external_players": true
      }
    }
  }
}
```

If the [settings file](../README.md#configuration) has these keys, the block replaces them.
The player connects to the session bus. Set `dbus_type` to `system` to use the system bus.

## Control OCP from another program

OCP takes the name `org.mpris.MediaPlayer2.OCP`.

| MPRIS call | Effect |
| :--- | :--- |
| `Play` | Resume |
| `Pause` | Pause |
| `PlayPause` | Resume when paused, else pause |
| `Stop` | Pause |
| `Next` | Next track |
| `Previous` | Previous track |
| `Quit` | Nothing |

The `Volume` property reads and sets the OVOS volume with `mycroft.volume.get` and `mycroft.volume.set`.

## Other players

With MPRIS on, OCP stops the other players that are playing when OCP starts playback.
It does this for each value of `manage_external_players`.

With `manage_external_players` on, OCP also does these things when another player plays:

- It stops its own playback.
- It shows the title, artist and artwork of that player.
- It sends `next`, `previous`, `pause` and `resume` to that player.
- It stops the other players, so that one player plays.

`stop` does not stop another player. Use `pause`.

OCP does not manage `org.mpris.MediaPlayer2.plasma-browser-integration`.

## Limits

- OCP reports `Position` as `1` and `CanSeek` as `false`.
- OCP reports `LoopStatus` as `RepeatTrack` or `Repeat`. The specification names these values `Track` and `Playlist`.
- The track length of another player has the wrong unit. See [issue 226](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin/issues/226).

---
[← Prev](playback.md) · [Home](index.md) · [Next →](standalone.md)
