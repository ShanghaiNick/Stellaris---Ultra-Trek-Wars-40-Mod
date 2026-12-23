"""Write mod/interface/frontend.gui from the installed game's own copy, with the Starhammer changes.

    python tools/make_menu_layout.py --game "<path to Stellaris>"

The base game changes its main-menu layout between versions (4.6 added a Scenarios button), so the mod's
copy is generated, never hand-kept. Run it again after a game patch. Two changes are made:
  1. the background button behind every front-end screen shows the still picture, not the animated scene;
  2. the still background and the Sisyphus AI mark are also drawn first inside frontend_background_view
     (the main menu), which is the placement seen working in the game.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GAME = Path(r"F:\SteamLibrary\steamapps\common\Stellaris")

ICONS = (
    "\n\t\t# Starhammer: still background, drawn first so everything else sits on top. Offset cancels the margin.\n"
    "\t\ticonType = {\n\t\t\tname = \"starhammer_background\"\n\t\t\tspriteType = \"GFX_starhammer_menu_bg\"\n"
    "\t\t\tposition = { x = -50 y = -50 }\n\t\t\talwaysTransparent = yes\n\t\t}\n\n"
    "\t\t# Starhammer: the Sisyphus AI mark, lower right. 300 x 248 pixels.\n"
    "\t\ticonType = {\n\t\t\tname = \"sisyphus_logo\"\n\t\t\tspriteType = \"GFX_sisyphus_logo\"\n"
    "\t\t\torientation = lower_right\n\t\t\tposition = { x = -300 y = -248 }\n\t\t\talwaysTransparent = yes\n\t\t}\n"
)


def main() -> int:
    game = DEFAULT_GAME
    if "--game" in sys.argv:
        game = Path(sys.argv[sys.argv.index("--game") + 1])
    src = (game / "interface" / "frontend.gui").read_text(encoding="utf-8-sig")

    # Keep the base game's background button (the empire-select and game-setup screens sit on it too; with it
    # removed they are plain black) but give it the still picture instead of the animated scene's sprite.
    button = re.search(r'[ \t]*buttonType = \{\s*name = "animated_background".*?\n[ \t]*\}\n', src, re.S)
    if not button or '"GFX_frontend_animated_bg"' not in button.group(0):
        raise SystemExit("animated_background button not found: the base game's menu layout has changed")
    out = src.replace(button.group(0), button.group(0).replace('"GFX_frontend_animated_bg"', '"GFX_starhammer_menu_bg"'))

    view = out.find('name = "frontend_background_view"')
    margin = re.compile(r'margin = \{.*?\n[ \t]*\}\n', re.S).search(out, view)
    if view < 0 or not margin:
        raise SystemExit("frontend_background_view or its margin block not found: the menu layout has changed")
    out = out[:margin.end()] + ICONS + out[margin.end():]

    if out.count("{") != out.count("}"):
        raise SystemExit("unbalanced braces in the result")
    dest = ROOT / "mod" / "interface" / "frontend.gui"
    dest.write_text(out, encoding="utf-8", newline="\n")
    print("wrote", dest, "from", game)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
