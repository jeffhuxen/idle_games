# Desktop and playtest report

## Environment

The host reports Ubuntu 26.04.1, KDE Plasma on Wayland, Python 3.14.4 and Qt/PyQt 6.10.2. The installed KDE layer-shell QML module is 6.6.4. The saved KWin configuration lists 3440 × 1440 at scale 1. Connecting to the running Wayland display returned “Operation not permitted” from this sandbox. Live output geometry and compositor behavior could not be measured.

## What ran

- Created two plain 160-pixel Qt Quick surfaces and a tray menu first. Both KDE dock components instantiated offscreen. The ordinary windows remained separate through width changes, hide, restore and close. Instantiating a component does not verify KWin placement.
- Drove the integrated Qt Quick windows with mouse events at 100%, 125% and 150% Qt scaling. Exercised buying a coat, the first boss, banking a trophy, recruitment, retirement confirmation, successors, portrait navigation, independent scrolling, Back, Follow, width changes, reduced motion and compact restore. A simulated tray availability flag let the hide and restore handlers run. One clock advanced while hidden.
- Ran the opening unattended for 190 real seconds offscreen. The process used about 2.5 CPU seconds by the 188-second observation. Steve banked 12 gold and 3 ore at 44 seconds, retreated at 88, cleared the King at 160 and returned with the crown at 188. The wallet then held 36 gold and 7 ore after nine attempts.
- Launched `./play` with an isolated data directory, verified that a second process exited with an already-running message and that SIGTERM caused a clean exit with both checkpoint files.
- Tested recovery from a damaged save, refusal to overwrite two damaged files, resuming at the first boss boundary, one-second steps against one long advance, and the ten-hour absence cap.

## Screenshot walkthrough

These are actual offscreen window captures at their window positions on a plain 1280 × 960 test background. Only the two strips are part of the app. The captures use a fixed evening sky and a controlled clock. Recreate them with `python3 -m tests.capture`.

| Moment | What to look for |
| --- | --- |
| [First return](return.png) | Steve sits with Bea. Forge lights up and the pack is empty. |
| [Workshop](workshop.png) | The first coat costs the full haul for one extra power. |
| [160 px](normal.png) | At 82 seconds Steve faces the King with 9 power against 9. |
| [Trophy](trophy.png) | At 104 seconds the crooked crown hangs over the bar. Pip is affordable. |
| [120 px](minimum.png) | Pip and Steve explore the flooded archive together. |
| [64 px](compact.png) | The two strips retain portraits, timer, wallet and upgrade status. |
| [Time away](away.png) | The journal summarizes a simulated ten-hour gap capped at eight hours, with Pip and the coat. |

## Spending choices

These separate simulated runs began with Steve alone and no purchases. The eight-hour comparison also ran in 28,800 one-second steps. Time at the desktop for a full workday remains untested.

| Elapsed | Cleared | Attempts | Gold banked | Ore banked | Bosses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15 minutes | 38 | 43 | 208 | 38 | 7 |
| 1 hour | 156 | 173 | 868 | 155 | 31 |
| 8 hours | 1,262 | 1,389 | 7,060 | 1,261 | 252 |

The proposed linear prices funded all hires and coats by one hour for 600 gold and 135 ore. The first two ranks still cost 12/3 and 24/6. Ranks 3–5 now cost 108/21, 540/99 and 2,160/390 gold/ore. Both hires and three fully upgraded coats total 8,592 gold and 1,557 ore. At one hour, a player can concentrate resources on one rank-four coat or spread rank-three coats among the party. Even after eight hours a player must choose who reaches rank five first. Room timing, rewards and opening outcomes remain unchanged.

## Live KDE checks still needed

1. Start `./play` on a Plasma Wayland desktop. Maximize an editor, keep typing through travel and returns, and check both work-area reservations and panel access. Switch to overlay, resize, compact, then expand.
2. Move both strips to another monitor, test a fractional scale and disconnect the selected monitor. Verify placement and that the remaining screen stays usable.
3. Use the tray to hide and restore both strips. Check that input works after restoration and that hiding or quitting releases the work area. Verify suspend and resume on real hardware. Pointer pass-through is disabled pending reliable tray recovery.
4. If docking fails, quit from Menu or the tray and launch `./play --manual`. Manually position the two windows. This mode requests no exclusive zones.
