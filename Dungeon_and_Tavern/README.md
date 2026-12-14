# Dungeon & Tavern

A local, silent idle RPG for a Linux desktop. Steve explores the left edge while Bea runs the Crooked Crown on the right. Both windows share a single clock and save. The space between them belongs to your desktop.

## Play

To install a copy in your KDE Games menu and start it, run `./install-and-play` in a desktop terminal. Run it again to update the installed copy. Your saves stay in place. The launcher also has a **Use movable windows** action.


To play directly from this directory, run

```sh
./play
```

Steve sets out immediately. The first trip takes 44 seconds. When **Forge** lights up, spend 12 gold and 3 ore on Steve's first coat to beat the Skeleton King on his first attempt. Save the gold for Pip and Steve will eventually win through training.

The launcher uses Ubuntu's `/usr/bin/python3`. This machine already has the dependencies. For another Ubuntu 26.04 installation, the packages are

```sh
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtqml python3-pyqt6.qtquick \
  qml6-module-qtqml qml6-module-qtqml-models qml6-module-qtqml-workerscript \
  qml6-module-qtquick qml6-module-qtquick-window libqt6waylandclient6
sudo apt install layer-shell-qt qml6-module-org-kde-layershell
```

The second line supplies KDE docking. Wayland with the KDE module defaults to dock mode. Other Qt platforms and installations without the QML module use two ordinary windows. Use **`./play --manual`** to force movable windows if your compositor ignores the dock requests. Both modes use the same save. The game requires no server, sign-in, downloaded assets or audio.

[Normal width](docs/normal.png) · [Minimum width](docs/minimum.png) · [Compact](docs/compact.png) · [Desktop test report](docs/desktop.md)

## Around the two windows

- **Dungeon** shows the next uncleared floor, time remaining, power compared with difficulty, and the party's pack. Scroll or drag to inspect other rooms. **Follow** returns to the current room.
- **Party** explains power. Click a character or portrait for their story. Use **Back** to return to the previous scroll position. Retire a level 10 hero from their story when a teammate can stay behind. Their coat stays with the slot.
- **Forge** and **Hire** show effects and prices. You can only spend the wallet above the tavern. While the party is away, purchases reserve funds immediately and take effect on return. During rest they take effect immediately. Orders never delay departure.
- **Journal** shows returns, bosses, celebrations and time away. Click an entry to see the hero or trophy. Click a prize over the bar for its history. **Party → Portraits** keeps retired adventurers accessible.
- **Menu** changes both widths from 120 to 180 in 10-pixel steps, selects a monitor, toggles motion, and switches between dock and overlay on supported desktops. Click either compact strip to expand both. **Hide both** is available with a system tray. Use the lantern tray menu to restore or quit. Pointer pass-through stays disabled.
- **Save & quit** closes both windows. Closing a manual window also exits. While hidden, the game continues without animated redraws.

## Saves and recovery

The default folder is `~/.local/share/dungeon-and-tavern/`. Setting `XDG_DATA_HOME` moves it to `$XDG_DATA_HOME/dungeon-and-tavern/`. A separate demo can be started with `XDG_DATA_HOME="$(mktemp -d)" ./play`.

- `game.json` contains the versioned checkpoint, hero careers, up to 100 recent events and settings. `game.bak` holds the previous good checkpoint. Each write uses an atomic replacement. `game.lock` prevents concurrent writers and can remain on disk after exit.
- The game checks the file digest and tries the backup if needed. If both fail, it preserves both files and prints an error. To restore your own copy, quit the game, move the existing files somewhere safe and put the intact copy at `game.json`.
- Commands, phase changes, clean exit and a 30-second checkpoint interval trigger saves. A monotonic clock that includes suspend time drives Linux play. On launch, the game compares UTC with the saved checkpoint. Negative gaps award nothing. Absences of at least a minute get one journal summary. Each absence awards at most eight hours, and the return checkpoint is saved before the game appears.

## Development

```sh
python3 -m unittest -v
python3 -m tests.capture
```

The tests and captures use temporary saves and Qt offscreen rendering. `python3 -m unittest tests.test_game tests.test_storage` runs without Qt. Gameplay constants and progression prices live in [balance.py](balance.py). [game.py](game.py) implements the deterministic rules and [storage.py](storage.py) owns the clock and save. [desktop.py](desktop.py) selects the QML window adapter. The Qt Quick painted strips use original artwork in [scenery.py](scenery.py) and [sprites.py](sprites.py).
