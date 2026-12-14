# Little Lighthouse

A quiet pixel-art idle game for Linux. A fishing fleet works the left edge of your desktop. On the right, the keeper of Port Luma guides the boats back to a growing hillside town. The two windows share one game and leave the middle of your screen free.

## Play

From this directory, run `./play`. Use `./play --manual` for two movable windows. To install a copy in your Games menu and start it, run `./install-and-play`. Quit the running game before switching modes. Repeating the install updates the copy and keeps your save.

[Full desktop layout](docs/desktop.png) · [First morning](docs/start.png) · [Night](docs/night.png) · [Festival](docs/dusk.png) · [Compact](docs/compact.png)

![Twenty seconds at Port Luma, with the gap between windows shortened](docs/play.gif)

## Your first few minutes

- **Watch Poppy.** She starts on Gull Bank. At 16 seconds her first five sprat sell for 20 coins. The left timer tracks the next boat due at the pier. Each boat lands every 32 seconds.
- **Spend or save.** Open **Upgrades** to buy Wide nets for 20 coins. They add two fish to every boat's haul. Fish stalls increase the price per fish. The beacon lens multiplies earnings when a white whale appears. Upgrades turn gold when you can afford one.
- **Grow the town.** The fish market opens after ten fish sold. The right progress bar tracks the next landmark. Each building or improvement adds one coin per fish. After the festival square opens, another resident arrives every 500 fish.
- **Meet the fleet.** Fern joins after 3 landings, Sunny after 12 and Iris after 40. The white whale first appears just before landing 4 and returns every 24 landings. The bonus is automatic.
- **Check your records.** Click **Fleet** for routes, loads and arrival times. **Fish book** records 15 species and their price bonuses. Click the coin counter or **Menu → Harbor log** for time away, discoveries and recent events.

Boats, sales, discoveries and construction continue without input. Only purchases spend coins. Scroll or drag each side independently to visit the reef and the shipwreck. **Surface** returns to the boats. Lighting follows local time.

## Desktop controls

Open **Menu** in the right window. Adjust both widths from 120 to 180 logical pixels, select a display when several are connected, or reduce motion. **Compact** uses 64 pixels per side. Click either side to expand.

On KDE Wayland, dock mode requests space along the edges. Overlay mode requests the top layer without reserving space. Movable windows have an **On top** toggle. Overlay and On top expose **Click-through**. Use the tray icon or run `./play` again to show both windows and restore clicks. **Hide both** keeps the clock running and stops drawing. **Save & quit** closes both windows.

## Local saves

The default location is `~/.local/share/little-lighthouse/`. The installer places the program in the `app/` subdirectory. To try a separate save, run `XDG_DATA_HOME="$(mktemp -d)" ./play`.

The game saves on purchases and settings changes, every 30 seconds and on exit. A lock prevents concurrent writers. Checkpoints are checksummed and replaced atomically. The game can recover from `game.bak` if `game.json` is damaged. It preserves both files if neither is readable.

Linux boot time counts time spent asleep. Restarting applies elapsed wall time once. Each absence is capped at seven days and negative clock gaps award nothing. The harbor log summarizes absences of at least a minute.

## Dependencies and verification

The launchers use `/usr/bin/python3`, PyQt6 and Qt Quick. The artwork is drawn locally. For an Ubuntu 26.04 system missing these components, install the base packages and the optional KDE Wayland docking packages.

```sh
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtquick python3-pyqt6.qtqml \
  qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtqml \
  qml6-module-qtqml-models qml6-module-qtqml-workerscript
sudo apt install libqt6waylandclient6 layer-shell-qt qml6-module-org-kde-layershell
```

The game falls back to movable windows outside Wayland or when the KDE module cannot load. Use `--manual` if your compositor does not support edge docking.

```sh
python3 -m unittest -v
python3 -m tests.capture
python3 -m tests.preview
```

These commands use temporary saves. The second regenerates screenshots and the third uses ffmpeg to create the animated preview. The screenshots place the two actual window captures against a plain background.

All 12 tests passed offscreen at 100%, 125%, 150% and 200% scaling. An unattended eight-hour simulation matched one-second updates at 3,574 landings, 29,419 fish and 543,999 coins. The launcher completed its first sale, the temporary install resumed that checkpoint and the desktop entry passed validation.

The KDE window component loaded offscreen. The sandbox blocked the live Wayland socket and private D-Bus session. Actual edge placement, reserved space, tray visibility, click-through, monitor changes and physical suspend still need a live desktop check.

The desktop shell and save handling build on the local Deeprock Industries project. The panel controls adapt the local Pocket Railway UI. The fleet, town, economy and animated scenery live in this project and run independently.
