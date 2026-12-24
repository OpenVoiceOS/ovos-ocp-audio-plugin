# Standalone mode

<!-- agent-hint
covers: the ovos-ocp-standalone command and what it needs
source: ovos_plugin_common_play/launcher.py, ovos_plugin_common_play/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: playback.md
-->

Standalone mode runs the OCP player in its own process.
Usually [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) starts the player, and standalone mode is deprecated.

## Start the player

1. Set `disable_ocp` in the `mycroft.conf` that `ovos-audio` reads, so that `ovos-audio` starts no second player:

   ```json
   {
     "disable_ocp": true
   }
   ```

2. Restart `ovos-audio`.
3. Start the player:

   ```bash
   ovos-ocp-standalone
   ```

The command has no options.
It connects to the messagebus that the OVOS configuration names, and runs until you stop it.

## What it needs

- A running messagebus.
- A running `ovos-audio` with its audio service. The player sends audio playback to it.

## Settings

The standalone player does not read the block `Audio.backends.OCP`.
It reads the settings file, by default `~/.config/mycroft/apps/ovos.common_play/settings.json`.
Put the [configuration keys](../README.md#configuration) in that file.

With an empty file, MPRIS is on and the audio backends in order are `vlc` and `simple`.

## Sessions

The player plays an `ovos.common_play.play` request only for the `default` session.
It does not play that request from a HiveMind satellite that sends its own session.
[Playback](playback.md#sessions) tells you what the player does with stop and play messages from other sessions.

---
[← Prev](mpris.md) · [Home](index.md) · [Next →](bus-messages.md)
