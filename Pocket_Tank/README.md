# Pocket Tank

A silent Linux desktop idle game. Coral Bay and Pearl Key sit above two halves of one ocean. Fish and cargo carriers swim off the inner edge of one window and into the other. Only the two strips are game windows, so the middle of the desktop stays free.

## Play

Run `./play` from this directory. To add Pocket Tank to the Games menu and start it, run `./install-and-play`. Run the installer again to update an existing installation. For movable windows, use `./play --manual` or the corresponding launcher action.

![A yellow submarine and a turtle delivering cargo between two coastal towns](docs/play.gif)

The animation shows 20 seconds of play after the turtle joins. The gap is shortened for the preview.

[Desktop crossing](docs/crossing.png) · [Starting towns](docs/harbors.png) · [Night](docs/night.png) · [The seabed](docs/deep.png) · [Full reef](docs/full.png) · [Compact](docs/compact.png) · [Minimum width](docs/minimum.png)

## Life in the bay

- **Sunbeam** starts trading automatically. It spends two seconds loading, swims for ten seconds and earns 24 coins on its first delivery. Each direction pays. Every tenth delivery across the fleet pays double.
- **Upgrades** lets you buy bigger cargo nets, speed up the currents or improve the market price. Your first 24 coins cover a net upgrade. New speed takes effect on the next trip. Cargo and price are counted at arrival. The game never spends your coins for you.
- **Click either town name** for fleet details. A sea turtle starts carrying goods from Pearl Key at five deliveries. A manta ray joins at 32. The countdown on the left tracks the next arrival across all routes.
- **Guide** tracks 16 species. Each new discovery raises the price of every good by one coin. New homes and coral appear as trade grows. The sky follows local time.
- **Click a glowing pearl** for a bonus worth one ordinary submarine delivery. A pearl appears every 45 seconds, alternating shores, and lasts 23 seconds.
- **Scroll or drag** to dive below the towns. The two scenes scroll together. Each seabed chest holds three submarine deliveries’ worth of coins and refills five minutes after opening. Click **Surface** to return.
- **Log** shows deliveries, discoveries, purchases and earnings while away. The times count from the opening of the route.

[Upgrades and guide](docs/controls.png) · [Settings and fleet](docs/menu.png)

## Desktop controls

The gear beside Upgrades opens settings. Set the width from 120 to 180 pixels, choose a monitor when several are connected, reduce motion or shrink both shores to 80 pixels. Click either compact strip to expand both.

On KDE Wayland, dock mode requests reserved space at the display edges. Overlay mode keeps the game on top without reserving space. In movable mode, **On top** toggles the window hint. Overlay and On top enable the **Click-through** option. Use the tray icon or launch again to restore both windows and clicks. **Hide both** suspends drawing while trade continues. **Save & quit** closes the game.

## Saves

Both windows share one clock and one save under `~/.local/share/pocket-tank/` or `$XDG_DATA_HOME/pocket-tank/` when set. The installer uses the same folder and keeps your save. Pocket Railway's files are separate.

The game saves every 30 seconds, after purchases and collections, on settings changes and at exit. An advisory lock prevents two writers. Checkpoints use a checksum and atomic replacement. If `game.json` is damaged, the game tries `game.bak` and preserves both if neither is readable.

Linux suspend time counts toward trade. On reopening, the game applies up to seven days of elapsed time once. Negative gaps give no rewards. Absences of at least a minute get a summary in the log.

## Requirements and checks

The launchers use `/usr/bin/python3` with PyQt6, Qt Quick and QML. The artwork is drawn locally. Ubuntu 26.04 packages are listed below.

```sh
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtquick python3-pyqt6.qtqml \
  qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtqml \
  qml6-module-qtqml-models qml6-module-qtqml-workerscript
sudo apt install libqt6waylandclient6 layer-shell-qt qml6-module-org-kde-layershell
```

The second command supplies KDE Wayland docking. Without that QML module or on another Qt platform, the game opens movable windows.

```sh
python3 -m unittest -v
python3 -m tests.capture
python3 -m tests.preview
```

The tests and previews use temporary saves and offscreen rendering. Only the animated preview requires ffmpeg. The desktop tests cover Qt window creation, controls and pointer events. Live compositor placement, reserved space, tray behavior, click-through, monitor switching and physical suspend need a live desktop to verify.
