# Deeprock Industries

A silent pixel-art idle game for Linux. Watch a mine descend on the left side of your desktop while a factory grows toward space on the right. The crew runs both sites while you work.

## Play

From the project directory, run `./play`. To install a copy in the Games menu and start it, run `./install-and-play`. Running the installer again updates the copy and keeps your save. Use `./play --manual` for two movable windows.

[Full desktop layout](docs/desktop.png) · [Night at 120 px](docs/minimum.png) · [Compact](docs/compact.png) · [Crew and upgrades](docs/controls.png) · [Launch](docs/launch.png)

![The first 20 seconds of play, with the desktop gap shortened](docs/play.gif)

## Your first shift

- A truck leaves every 20 seconds. The first 24 ore arrive at 10 seconds. The factory sells its first bar a second later and starts building floor 6.
- At 19 seconds you can buy **Drill rigs** for $84. You can also wait a second and buy **Smelters** for $96. Click the ore or cash counter to see where production slows down. Bigger trucks help if ore piles up at the mine. Cranes speed up construction and Exports raise prices.
- The crew digs a gallery every 10 meters. Every second gallery increases the base sale price. Friends arrive in pairs on floors 6, 9, 14, 22, 35 and 60.
- Click **Crew** or a worker in either window to see their mood, memories and assignment. Working a preferred job gives a 50% bonus to that worker's contribution. Friends in matching roles each get another 30%. Pair Extract with Smelt, Drill with Build, or Haul with Trade. Short breaks restore mood.
- Check the **shift log** beside Crew for discoveries, new hires, time away and launches. A rare crystal brings a cash bonus one minute in and every five minutes after that. Once the factory reaches floor 20, rocket launches take over that schedule. Without purchases the first launch comes at 16 minutes.

You can leave everything alone. Construction, hiring, training, breaks, sales and launches are automatic. Your cash stays in the wallet until you spend it.

## Desktop controls

- Scroll or drag either world independently. Drag the thin bar at the right edge to travel long distances. Hover over a room to identify it. Click the depth or floor number to jump between the road and the newest work. The camera follows new construction once you return to the growing end.
- The gear beside **Upgrades** opens [settings](docs/settings.png). Set both widths from 120 to 180 pixels, choose a display if several are connected, or reduce motion. Compact mode uses 80 pixels per side. Click either strip to expand. The sky follows local time.
- On KDE Wayland, dock mode asks the compositor to reserve space on both edges. Overlay mode requests always-on-top windows without reserving space. Movable windows have an **On top** toggle. Enabling overlay or On top reveals **Click-through**.
- Use the tray icon or launch again to restore both windows and re-enable clicks. **Hide both** stops drawing while the game runs. **Save & quit** closes both sides. To change between movable and docked windows, quit before relaunching.

## Saves

The default directory is `~/.local/share/deeprock-industries/`. Set `XDG_DATA_HOME` to use another data directory. To try a separate game, run `XDG_DATA_HOME="$(mktemp -d)" ./play`.

Both sides share one simulation and a single writer lock. The game replaces `game.json` atomically every 30 seconds, on player changes and at exit. A checksum protects the checkpoint. The game tries `game.bak` if the main file is unreadable and preserves both files if neither loads.

The clock includes Linux suspend time. On restart the game applies elapsed wall time once, up to seven days per absence. Negative gaps give no progress. The shift log summarizes absences of at least a minute.

## Requirements and verification

The launchers use `/usr/bin/python3` with PyQt6, Qt Quick and QML. Artwork is generated locally. On Ubuntu 26.04 the relevant packages are

```sh
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtquick python3-pyqt6.qtqml \
  qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtqml \
  qml6-module-qtqml-models qml6-module-qtqml-workerscript
sudo apt install libqt6waylandclient6 layer-shell-qt qml6-module-org-kde-layershell
```

The second command supplies Wayland docking. Without the KDE QML module or on other Qt platforms the game opens movable windows.

```sh
python3 -m unittest -v
python3 -m tests.capture
python3 -m tests.preview
```

These use temporary saves and Qt's offscreen backend. The last command requires ffmpeg to regenerate the animated preview. The images show the two game windows on a plain background. The game creates no center window.

The 16 tests passed at 100%, 125%, 150% and 200% Qt scale. Eight hours of unattended play gave 1,440 deliveries, 193 floors and 93 launches, identical to one-second updates. A separate 42-second launch through `./play` completed the first hire and the temporary installation resumed its save. The KDE window component loaded offscreen. The sandbox blocked the Wayland display and a private D-Bus session, so compositor placement, reserved space, tray visibility, monitor switching, actual click-through and physical suspend still need a live desktop check.
