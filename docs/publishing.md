# Publishing a mod from the game

Both games publish mods from **Mods → My Mods → Publish**. The game zips **every file in the mod folder** except
`thumbnail.png` and `info.json`, uploads it to the official mod service and shows the result.

## "Unable to publish mod - error code: 5"

That message (string 72257 in Age of Empires III: DE) is the game's generic text for a refusal by the mod service:
the game has its own messages for a bad title, description, thumbnail, a failed zip or a missing Xbox sign-in, so a
bare number means the service itself said no.

On 2026-12-07 the SP Cheat Panel folder also held its Python build tools and a README, and the zip the game left in
`%LOCALAPPDATA%\Temp\Age of Empires 3 DE\mods\tempmod.zip` showed that they were uploaded. The mod service accepts
only game file types; its staff have named single stray files (`.uvw`, `.fbx`, `.bmp`, `.pdn`, `.jpeg`) as the
cause of failed uploads in all three games. That is why:

- the mod folders in this repository contain **only game files** (plus `thumbnail.png`), and the generators,
  documentation and tests live outside them;
- `python -m spcheat check-package <mod folder> --game aoe3|aom` checks a folder before you publish it, and CI runs it
  on every change.

## Checklist

1. Close the game, then copy the mod folder from `mods/` into the game's local mods folder:
   - AoE3 DE: `%USERPROFILE%\Games\Age of Empires 3 DE\<your id>\mods\local\SPCheatPanel`
   - AoM Retold: `%USERPROFILE%\Games\Age of Mythology Retold\<your id>\mods\local\SPCheatPanelMyth`
2. Run `python -m spcheat check-package <that folder> --game aoe3` (or `--game aom`); it must print
   `RESULT: ready to publish`.
3. Start the game, open **Mods → My Mods**, tick **Published** and delete any leftover entry from a failed attempt.
4. Select the mod → **Publish**:
   - **Name**: letters, digits and spaces, 50 characters at most.
   - **Visibility**: *Public*, or *Unlisted* for a quiet first test.
   - **Thumbnail**: the folder's `thumbnail.png` (a 16:9 PNG). Never re-pick the file that is already inside the
     mod folder with *Change Thumbnail*.
   - **Description**: plain text, 500 characters at most (the box holds no more), without `< > % \ = "`.
5. **Publish Now**. Success reads "Mod published successfully!".

If the game still shows a number, upload the same folder, zipped from inside (so `Data\` or `game\` is at the root
of the zip), on the official mods website: it shows the service's own error text instead of a number.

## Descriptions used

SP Cheat Panel (AoE3 DE), 468 characters:

```
Single-player cheat panel. Click the treasure chest on your Town Center, build the SP Cheat Treasury with the free wagon and use its 18 buttons: add any resource (1,000, 10,000 or 100,000 per click), Free Population, Fast Mode, God Mode, Money Rain, gather rate x2 to x10, Endless Resources, Free Age-Ups, War Mode, Reveal Map and the SP Overlord hero. Only your own faction gets the cheats; computer players never do. Additive data mod. Disable it before multiplayer.
```
