# Install NeoRetro on a clean Supernova profile

Use an RG 40XX H running muOS 2612 and disposable storage. Keep personal profiles and games outside the test. Record the firmware version and the hashes of the files you ship. The setup path uses the handheld buttons. SSH is only for observing state, collecting evidence and running the Explore scenarios.

## Prepare two independent profiles

Start each run with MustardOS active, list view, no installed Companion, and no previous import marker on the hook card. Include at least two systems, a square test cover, a custom folder image and a user-created `.nogrid` file. Save the original images and record the current visual settings, startup setting and managed RetroArch values.

- **Clean install.** Leave `MUOS/init/` empty. In particular, leave the dark and light cover caches absent.
- **Upgrade from 2606.** Before extraction, set **Configuration → Storage → User Hook Scripts** to the card with the old `MUOS/init/`. Seed a recognizable schedule in `neoretro-companion/config.env`, an original cover under `neoretro-companion-backup/game-box/` and a legacy `gridmodecontent.orig` of `1`. Set the Supernova grid value to `0`. Keep a copy of the old tree. Include an old unnumbered NeoRetro task to check cleanup after Setup.

## Use the handheld menus

1. Put the Dark archive directly in `SD1/ARCHIVE/` and Light in `SD2/ARCHIVE/`. Keep the Companion archive out of the installation until the standalone check. Confirm the list in **Applications → Archive Manager** identifies both cards. Select **A** on each theme. Wait for **Extraction complete** and press **B**. Verify extracted files against the archives before applying any preset.
2. Open **Configuration → Customisation → Theme → Theme Picker**. Select the installed theme with **A**. Record the launcher and open Explore manually. Run the standalone scenario on the clean profile. Check the system label and picture change together.
3. Extract `NeoRetro-Companion-Supernova.muxzip` with Archive Manager. Verify both the startup scripts and Task Toolkit entries. Go to **Applications → Task Toolkit → NeoRetro Tasks → 1. NeoRetro - Setup & Menu**. When upgrading an older Task Toolkit folder, select the Setup entry with the hyphen. Reopen Task Toolkit after Setup exits. Only the three numbered entries should remain. The clean profile should offer setup choices. The upgrade should show the imported settings. Apply **As in Screenshots** and wrap the test cover. Exit the task and close Task Toolkit.
4. Save the new profile and the original cover backup. Extract the same Companion archive again. Confirm the profile and backup still match, then reopen Task Toolkit. Expect only the numbered Setup, Toggle and Uninstall tasks. Record the launcher, open Explore and run the Hybrid scenario. Check a game list and its cover without starting a game.
5. On the upgrade profile, edit the schedule, reopen Setup and reboot the dedicated test device. Confirm that the edited schedule survives, the hook runs once, and the original `init/` files stay unchanged. Never reboot a shared device running a temporary test profile.
6. Replace one generated folder image with a different image. Use **2. NeoRetro - Toggle Dark & Light**. Confirm that your edit survives the switch and remains in place after reinstalling Companion. Run **3. NeoRetro - Uninstall & Restore** and confirm the prompt. Leave the folder and reopen Task Toolkit to refresh the list. Check the original cover, the replacement image and the user-created `.nogrid`. Check for leftover generated PNGs in `box`, `box_dark` and `box_light`. Confirm that the launcher themes remain selectable and that the Companion tasks, hooks and watcher are gone.
7. Compare Supernova settings with their original values, including the grid value of `0`. On upgrade the retired backup should retain the old `1` under `.legacy-settings/`. Verify the original cover by content, even when the progress dialog reports success.

Repeat with User Hook Scripts initially off. Enable Companion background tasks and install the Observer client on the same test card. Remove Companion and verify that User Hook Scripts stays on. Reboot without starting Observer manually. Confirm that the receiver gets a new sample with the new boot's uptime.

In a separate upgrade run, replace a previously framed cover with a new untagged PNG before installation. Include a 640×480 PNG with transparent corners. Check that the old backup cannot replace the new cover during a theme switch or uninstall.

After personalizing Home, extract both themes again, then reinstall Companion. Open Setup & Menu and exit without choosing a preset. The Content card and grid tile should show the handheld in both palettes. Replace the grid image with a custom PNG and reopen Setup. The custom file should stay unchanged.

## Explore and power on Supernova (#12)

Start with Empty Folders visible and Folder Item Count off. Put five games in one folder and leave another empty. Apply As in Screenshots. The empty folder should disappear and the other label should end in `(5)`. Move the selection onto that folder in the three-slot carousel. At 640×480 its centered frame should measure 196×274 in both palettes. Check the same folders in List. Turn the count off manually and repeat Setup. It should stay off. Uninstall should restore the original empty folder setting.

Before removing Companion, switch from List to Hybrid to Carousel and back to List in both palettes. In Hybrid, expect a carousel of systems and a list of games. In Carousel, scroll between two games and compare their covers. Set one folder to List in Customise. Its games should stay in a list while the other folders use Carousel. Check that the folder setting and the original `.nogrid` survive the return to List.

Save a copy of each manually replaced tile in `grid`, `grid_dark` and `grid_light`. Compare those copies after switching palettes, rebuilding and uninstalling. On upgrade, check that untouched tiles from the previous release still switch palettes.

On a dedicated device, save the opposite palette and power off completely. Start with Power. Compare the first Home screen with the schedule before opening any menu. Check the saved theme separately. Record the power timers before a long render and compare them afterward, including disabled values. Enable a short sleep interval, unplug USB and wait for automatic suspend. Wake with Power. Confirm the boot ID and profile match their earlier values. Restore the original timers.

The Explore scenarios require the top-level system list in the foreground. They move the selection by one item. Compare the saved screenshots by eye. A nonblank frame alone cannot establish that the layout, labels or selection are correct.
