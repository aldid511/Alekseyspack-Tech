"""Starts the NeoForge client offline so that our mod makes the release's debug world from the title screen. Usage: launch.py <neoforge version> <game folder>"""
import sys
from pathlib import Path

from portablemc.forge import _NeoForgeVersion
from portablemc.standard import Context

game = Path(sys.argv[2])
version = _NeoForgeVersion(sys.argv[1], context=Context(game.parent / "minecraft", game))
version.set_auth_offline("Dev", None)
env = version.install()
env.jvm_args += ["-Xmx6G", "-Dalekseysprestige.debugworld=release"]
env.game_args += ["--width", "1280", "--height", "720"]
env.run()
