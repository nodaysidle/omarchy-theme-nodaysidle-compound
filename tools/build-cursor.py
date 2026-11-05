#!/usr/bin/env python3
"""Compiles the Omarchy-Compound hyprcursor with the Bibata renderer from the Cursor Accent plugin."""
import json, pathlib, shutil, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUGIN = pathlib.Path.home() / ".config/omarchy/plugins/io.github.smoothpixels.cursor-accent"
TARGET = "Bibata-Original-Classic"
NAME = "Omarchy-Compound"
FILL, OUTLINE, WATCH = "#FFB000", "#0D0E12", "#0D0E12"

with tempfile.TemporaryDirectory() as scratch:
    build = pathlib.Path(scratch)
    (build / "config").mkdir()
    (build / "src").symlink_to(PLUGIN / "src")
    (build / "svg").symlink_to(PLUGIN / "svg")
    render = json.loads((PLUGIN / "config/render.json").read_text())
    for slot, color in zip(render[TARGET]["colors"], (FILL, OUTLINE, WATCH)):
        slot["replace"] = color
    (build / "config/render.json").write_text(json.dumps(render))
    for name in ("build.toml", "build.right.toml"):
        (build / "config" / name).symlink_to(PLUGIN / "config" / name)
    subprocess.run(["./src/cursor_utils.py", "--hypr", "--theme", TARGET, "--out-dir", "out", "--log-level", "error"], cwd=build, check=True)

    output = ROOT / "cursors" / NAME
    shutil.rmtree(output, ignore_errors=True)
    shutil.copytree(build / "out" / TARGET, output)

manifest = output / "manifest.hl"
manifest.write_text(f"name = {NAME}\ndescription = Amber cursor for nodaysidle Compound\nversion = 0.1\ncursors_directory = hyprcursors\n")
(output / "index.theme").write_text(f"[Icon Theme]\nName={NAME}\nComment=Amber cursor for nodaysidle Compound\nInherits=Adwaita\n")
assert len(list((output / "hyprcursors").glob("*.hlc"))) > 30, "cursor set looks incomplete"
