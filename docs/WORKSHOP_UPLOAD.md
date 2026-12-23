# Uploading Starhammer to the Steam Workshop

The upload is done from the owner's Steam account through the Stellaris launcher. Nothing here uploads by itself.

## Before the first upload

1. Rebuild against the installed game (after any Stellaris patch):

   ```
   python tools/build.py --game "<path to Stellaris>"
   python tools/write_static_loc.py
   python tools/make_menu_layout.py --game "<path to Stellaris>"
   python tools/make_menu_art.py
   python tools/package.py
   ```

   `package.py` checks the mod folder (descriptor, thumbnail under 1 MB, balanced brackets, no stray files) and
   writes `dist/starhammer_<version>.zip`.

2. The launcher must list the mod. It does when a `.mod` file in
   `Documents\Paradox Interactive\Stellaris\mod\` points at the `mod/` folder of this repository
   (`path="F:/StellarisMod/ultra-trek-wars/mod"` on the build machine).

## Upload

1. Start Stellaris from Steam so the Paradox launcher opens (not the game exe directly).
2. Launcher: **Mods** > **Mod tools** > **Upload Mod**.
3. Pick **Starhammer**. Target: **Steam Workshop**.
4. Paste the text of `docs/workshop_description.txt` as the description. The thumbnail is read from
   `mod/thumbnail.png`.
5. Upload. The launcher writes `remote_file_id="..."` into the descriptor: commit that line, it is what makes
   the next upload an update instead of a second Workshop item.
6. On the new Workshop page (Steam client): set visibility, and under **Add/Remove Required Items** add the
   shipset mods listed in the description.

## Updating

Bump `version` in `mod/descriptor.mod`, rebuild, run `package.py`, then Upload Mod again with a change note.

## Known trap

On 2026-12-23 the launcher wrote an empty `dlc_load.json` (no mods enabled). If the mod list is empty after
using the launcher, re-enable the mods in a launcher playset or run `python tools/make_playset.py`.
