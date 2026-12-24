"""Starts the NeoForge client offline in the TechTest world. Usage: launch.py <neoforge version> <game folder>"""
import sys
from pathlib import Path

from portablemc.forge import _NeoForgeVersion
from portablemc.standard import Context

game = Path(sys.argv[2])
version = _NeoForgeVersion(sys.argv[1], context=Context(game.parent / "minecraft", game))
version.set_auth_offline("Dev", None)
env = version.install()
env.jvm_args.append("-Xmx6G")
env.game_args += ["--quickPlaySingleplayer", "TechTest", "--width", "1280", "--height", "720"]
env.run()
