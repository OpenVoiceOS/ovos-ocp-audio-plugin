# OCP audio plugin documentation

<!-- agent-hint
covers: the flow of a play request and the list of pages
source: ovos_plugin_common_play/ocp/player.py, ovos_plugin_common_play/ocp/mpris.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

OCP takes a play request from the messagebus and sends it to the component that can play it.
The [README](../README.md) gives the install command and the configuration.

```mermaid
flowchart LR
    A[OCP pipeline or another bus client] -->|ovos.common_play.play| B[OCP player]
    B -->|audio| C[audio backend of ovos-audio]
    B -->|video| D[screen]
    B -->|skill playback| E[skill]
    B <-->|MPRIS| F[other media players]
```

| Page | What you get there |
| :--- | :--- |
| [Playback](playback.md) | Media entries, playback types, the queue, ducking, the screen, limits |
| [MPRIS](mpris.md) | Control of OCP from other programs, and control of other players |
| [Standalone mode](standalone.md) | How to run the player in its own process |
| [Bus messages](bus-messages.md) | The messages that the player acts on and sends |
