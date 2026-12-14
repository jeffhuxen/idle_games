# Pocket Railway

A silent Linux desktop idle game. Ironpeak mines ore on the left. A freight train rolls out of that window and into Port Azure on the right, unloads, then makes the return trip. The desktop between them stays available for work.

![The mining town and port with a shortened gap between the windows](docs/railway.png)

[Full desktop layout](docs/crossing.png) · [Sunset at 120 px](docs/minimum.png) · [Night at 180 px](docs/night.png) · [Compact](docs/compact.png) · [Upgrades and settings](docs/controls.png) · [Gold ship](docs/gold.png)

## Play

Run from this directory in your desktop session.

```sh
./play
```

Use **`./install-and-play`** to install a private copy under your application data folder, add Pocket Railway to the Games menu and start it. Running the installer again updates the copy and keeps the save. To use two movable windows, run **`./play --manual`** or choose the launcher’s movable windows action.

No input is required. The first train takes 5 seconds to load 12 ore, 8 to travel and 5 to unload. You earn 48 coins at 18 seconds. The empty train returns at 26 seconds. Production continues through the whole trip.

- **Upgrades** on the left spends earned coins. Upgrade mine tools when trains leave light. Improve rolling stock for more capacity and faster trips. Improve the trade office for better prices. The first tool upgrade costs 40 coins. A train already on the line keeps its current cargo and travel time.
- **Log** on the right shows shipments, purchases, trade ranks and time away. Timestamps are hours, minutes and seconds since the railway opened. Every seventeenth ship is golden and pays double. The line automatically unlocks better rates at 5, 25, 100, 500, 2,000 and 10,000 trips.
- **Scroll or drag** either side to explore the galleries or the sea below. Tap **Surface** to get back to the tracks. The sky follows local time.
- **Menu** sets the width from 120 to 180 pixels, changes motion, chooses a display when multiple are connected, hides both sides or saves and quits. **Compact** shrinks both to 64 pixels. Click either strip to expand.
- **Dock** requests reserved space at each screen edge on KDE Wayland. **Overlay** requests always-on-top windows without reserved space and offers click-through. In movable mode the corresponding button toggles the always-on-top hint.
- **Restore interaction** from the tray or run `./play` again. A second launch asks the first process to show both windows and clear click-through. Hiding stops animation while production continues. Hidden and click-through states reset on launch.

## Requirements

Python 3 with PyQt6, Qt Quick and QML. The launch scripts use `/usr/bin/python3`. All sprites ship locally. On Ubuntu 26.04 the relevant packages are

```sh
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtquick python3-pyqt6.qtqml \
  qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtqml \
  qml6-module-qtqml-models qml6-module-qtqml-workerscript
sudo apt install libqt6waylandclient6 layer-shell-qt qml6-module-org-kde-layershell
```

The second line supplies Wayland docking. If the KDE QML module is missing or Qt uses another display platform, the game uses ordinary windows. Compositors control placement and input behavior. If a compositor ignores the dock requests, quit the game before launching with `--manual`.

## Saves

Both windows use one simulation and one save. The default directory is `~/.local/share/pocket-railway/`, or `$XDG_DATA_HOME/pocket-railway/` when set. The game replaces `railway.json` atomically at phase changes, purchases, settings changes and exit. It tries `railway.bak` if the primary save is unreadable. An advisory lock prevents two writers. If both checkpoints are damaged, the game leaves them in place.

The running clock includes Linux suspend time. On launch, elapsed wall time is counted once, up to seven days per absence. Negative gaps award nothing. Absences of at least one minute get a log summary. Offline trips use the same rules and never spend your coins.

## Verification

```sh
python3 -m unittest -v
python3 -m tests.capture
```

These use temporary saves and the Qt offscreen backend. The screenshots combine actual window captures on a plain background. Only the two side strips are app windows. To rebuild the sprite sheets from the original JavaScript drawing routines, run `python3 bake.py` with PyQt6.

Verified in this workspace on Ubuntu 26.04 with Qt 6.10. The suite checks crossings, sales, upgrades, gold ships, save recovery, offline progress, KDE QML creation and offscreen mouse controls. The desktop tests passed at 100%, 125% and 150% Qt scale. A simulated eight hours without input yielded 1,108 deliveries, 11,524 ore exported and 90,680 coins, identical to one-second steps. A separate 28-second offscreen run of `./play` completed the first sale and return.

The sandbox blocked the live Wayland socket and the private bus needed for a virtual KWin session. Edge placement, reserved work area, tray visibility, actual click-through, monitor switching and physical suspend/resume still need a live desktop check. The installer and its desktop entry were tested in a temporary application data folder.
