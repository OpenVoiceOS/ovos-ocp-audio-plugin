# AGENTS.md

`ovos-plugin-common-play` is the OVOS Common Play (OCP) media player.
`ovos-audio` imports `OCPAudioBackend` and starts the player with the block `Audio.backends.OCP`.
User documentation is in [docs/index.md](docs/index.md).

## Map

| Path | Content |
| :--- | :--- |
| `ovos_plugin_common_play/__init__.py` | `OCPAudioBackend`, `load_service`, `OCPPluginConfig` |
| `ovos_plugin_common_play/launcher.py` | the `ovos-ocp-standalone` command |
| `ovos_plugin_common_play/ocp/__init__.py` | `OCP`, the application object |
| `ovos_plugin_common_play/ocp/player.py` | `OCPMediaPlayer`: queue, playback, ducking, bus API |
| `ovos_plugin_common_play/ocp/media.py` | `MediaEntry`, `NowPlaying`, stream extraction |
| `ovos_plugin_common_play/ocp/search.py` | search results and media skill list |
| `ovos_plugin_common_play/ocp/gui.py` | screen pages and screen timeout |
| `ovos_plugin_common_play/ocp/mpris.py` | MPRIS, both directions |
| `ovos_plugin_common_play/ocp/base.py` | `OCPAudioPlayerBackend`, a base class for audio backends |
| `ovos_plugin_common_play/ocp/utils.py` | default-session check, URI redaction for logs |
| `ovos_plugin_common_play/ocp/res/gui/qt5/` | QML pages |
| `ovos_plugin_common_play/ocp/res/locale/` | vocabulary, intent and dialog files |
| `test/unittests/` | tests |
| `test/ovos-test-*-audio-plugin/` | stub audio plugins |
| `docs/check_examples.py` | compares the pages with the source |

## Test and lint

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test
ruff check .
python3 docs/check_examples.py
```

- `.github/workflows/build-tests.yml` installs the `test` extra and runs `pytest` on `test`.
- `.github/workflows/coverage.yml` measures coverage of `ovos_plugin_common_play`.
- `.github/workflows/lint.yml` runs `ruff`.
- `.github/workflows/opm-check.yml` runs the OPM plugin check.

## Rules

- `test/test_locale_templates.py`: each locale template line must expand.
- `test/test_locale_templates.py`: no `Play.voc` line is `bork` or one word written twice.
- A change to a config key, a default or a bus message needs the same change in the pages. `docs/check_examples.py` compares them.
- The release workflows write `ovos_plugin_common_play/version.py`. Do not edit it by hand.
- Pull requests go to `dev`.
