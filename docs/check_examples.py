#!/usr/bin/env python3
"""Compare the tables and names in README.md and docs/ with the source files."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_plugin_common_play"
OCP = PACKAGE / "ocp"

# read by OCPAudioPlayerBackend for other backends; ovos-audio never calls it on the player
KEYS_NOT_IN_TABLE = {"duck"}
# calls its own handler, so this message does not go to the bus
NOT_SENT = {"ovos.common_play.SEI.get"}

errors = []


def compare(what, documented, source):
    print(f"{what}: {len(documented)} in the pages, {len(source)} in the source")
    if documented != source:
        if set(documented) != set(source):
            errors.append(f"{what} differ: only in the pages {sorted(set(documented) - set(source))}, "
                          f"only in the source {sorted(set(source) - set(documented))}")
        for key in set(documented) & set(source):
            if isinstance(documented, dict) and documented[key] != source[key]:
                errors.append(f"{what}: {key} is {documented[key]} in the pages, {source[key]} in the source")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"))


def table_rows(text, heading):
    """Cells of each table row below `heading`, up to the next heading of the same level."""
    level = heading.split()[0]
    section = text.split(f"\n{heading}\n", 1)[1]
    section = re.split(rf"\n{level} ", section)[0]
    rows = [line.strip("|").split("|") for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in row] for row in rows]


def code_cells(rows, column=0):
    return [row for row in rows if row[column].startswith("`")]


def enum_value(name):
    """Value of `VideoPlayerBackend.<name>` in gui.py."""
    for node in ast.walk(tree(OCP / "gui.py")):
        if isinstance(node, ast.ClassDef) and node.name == "VideoPlayerBackend":
            for item in node.body:
                if isinstance(item, ast.Assign) and item.targets[0].id == name:
                    return item.value.value
    raise KeyError(name)


def literal(node):
    if isinstance(node, ast.Attribute):
        return enum_value(node.attr)
    return ast.literal_eval(node)


def is_settings_read(node):
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
        return False
    owner = node.func.value
    if not (isinstance(owner, ast.Attribute) and isinstance(node.args[0] if node.args else None, ast.Constant)):
        return False
    if node.func.attr == "get":
        return owner.attr in ("settings", "config")
    return node.func.attr == "setdefault" and owner.attr == "config"


def config_keys():
    keys = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        nodes = list(ast.walk(tree(path)))
        fallbacks = {id(node.values[0]): node.values[1] for node in nodes
                     if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or)}
        for node in nodes:
            if not is_settings_read(node):
                continue
            key = node.args[0].value
            default = node.args[1] if len(node.args) > 1 else fallbacks.get(id(node))
            value = "not set" if default is None else json.dumps(literal(default))
            if key not in KEYS_NOT_IN_TABLE:
                keys[key] = value
    return keys


def message_name(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(part.value if isinstance(part, ast.Constant) else "<skill_id>"
                       for part in node.values)
    return None


def messages():
    received, sent = set(), set()
    paths = [PACKAGE / "__init__.py"] + sorted(OCP.glob("*.py"))
    for path in paths:
        for node in ast.walk(tree(path)):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            func = node.func
            called = func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)
            name = message_name(node.args[0])
            if not name:
                continue
            is_bus_on = called == "on" and isinstance(func.value, ast.Attribute) and func.value.attr == "bus"
            if called == "add_event" or is_bus_on:
                received.add(name)
            # the backend classes send requests to the player, not on its behalf
            elif called in ("Message", "forward", "reply") and path.name not in ("base.py",) \
                    and path != PACKAGE / "__init__.py" and name not in NOT_SENT:
                sent.add(name)
    return received, sent


def main():
    readme = read("README.md")
    keys = config_keys()
    rows = code_cells(table_rows(readme, "## Configuration"))
    compare("config keys and defaults",
            {row[0].strip("`"): row[1].strip("`") for row in rows}, keys)

    project = tomllib.loads(read("pyproject.toml"))["project"]
    backend_type = next(iter(project["entry-points"]["mycroft.plugin.audioservice"]))
    for page in ["README.md", "docs/mpris.md", "docs/standalone.md"]:
        for block in re.findall(r"```json\n(.*?)```", read(page), re.S):
            config = json.loads(block)
            player = config.get("Audio", {}).get("backends", {}).get("OCP")
            if player is None:
                continue
            unknown = set(player) - set(keys) - {"type"}
            print(f"{page}: JSON block with {len(player)} keys")
            if unknown or player["type"] != backend_type:
                errors.append(f"{page}: unknown keys {sorted(unknown)} or wrong type {player['type']}")

    command = next(iter(project["scripts"]))
    if f"```bash\n   {command}\n" not in read("docs/standalone.md"):
        errors.append(f"docs/standalone.md does not run {command}")
    package = project["name"].replace("_", "-")
    if f'"{package}[extractors]"' not in readme or "extractors" not in project["optional-dependencies"]:
        errors.append(f"README.md install line does not name {package}[extractors]")

    received, sent = messages()
    bus = read("docs/bus-messages.md")
    documented = {row[0].strip("`") for row in code_cells(table_rows(bus, "## Messages the player acts on"))}
    compare("received messages", documented, received)
    documented = {row[0].strip("`") for row in code_cells(table_rows(bus, "## Messages the player sends"))}
    compare("sent messages", documented, sent)

    gui_source = (OCP / "gui.py").read_text(encoding="utf-8")
    pages = [row[1].strip("`") for row in code_cells(table_rows(read("docs/playback.md"), "## The screen"), 1)]
    for name in pages:
        if f'"{name}"' not in gui_source or not (OCP / "res" / "gui" / "qt5" / f"{name}.qml").is_file():
            errors.append(f"screen page {name} is not in gui.py or has no QML file")
    print(f"screen pages: {len(pages)} in the pages")

    mpris_source = (OCP / "mpris.py").read_text(encoding="utf-8")
    bus_names = set(re.findall(r"`(org\.mpris\.[\w.-]+)`", read("docs/mpris.md")))
    for name in sorted(bus_names):
        if f'"{name}"' not in mpris_source and f"'{name}'" not in mpris_source:
            errors.append(f"docs/mpris.md names {name}, which mpris.py does not have")
    print(f"D-Bus names: {len(bus_names)} in the pages")

    index = read("docs/index.md")
    on_disk = {path.name for path in (ROOT / "docs").glob("*.md")} - {"index.md"}
    listed = set(re.findall(r"^\| \[[^\]]+\]\(([\w-]+\.md)\)", index, re.M))
    compare("pages in the index", listed, on_disk)

    for error in errors:
        print(f"ERROR {error}")
    print(f"differences: {len(errors)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
