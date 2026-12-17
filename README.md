# tempo
Twenty-five minutes of focus, a short break, repeat: tempo runs the classic pomodoro loop twenty-five minutes of focus, a short break, repeat, with a longer break after every fourth round, and a counter that tells you how many focus blocks you finished today.

It was written for people who want a timer that stays out of the way. The window shows one large clock, a colour that tells you which phase you are in (red for focus, green for a short break, blue for a long one), and a handful of buttons. When a phase ends the app rings the system bell and rolls straight into the next one, so you do not have to click anything to keep the cycle going.

## What you get

- Focus, short break and long break phases that follow one another automatically.
- Every length is adjustable, from 1 to 180 minutes, and so is how many focus blocks happen before a long break (1 to 12).
- A running count of completed focus sessions for the current day. It starts again at zero when the date changes.
- The remaining time is mirrored in the window title, so you can read it from the taskbar or a window switcher while another program is in front.
- Pause, resume, reset the current phase, or skip ahead to the next phase.
- Your lengths and today's count are remembered between launches.

## Installing and starting it

You need Python 3.8 or newer with tkinter. On Windows and macOS installers from python.org include it. On Debian or Ubuntu run `sudo apt install python3-tk`; on Fedora it is `python3-tkinter`.

There is nothing to install beyond that. From the folder that holds `app.py`:

```
python3 app.py
```

If you received the packaged release instead, run `python3 tempo.pyz`.

## Keys

| Key | What it does |
| --- | --- |
| Space | Start or pause |
| R | Reset the current phase to its full length |
| S | Skip to the next phase |
| Ctrl+0 | Zero today's session count (asks first) |
| Ctrl+Q | Quit and save |

Space, R and S are ignored while the cursor is inside one of the number boxes, so typing a value never triggers the timer. Press Enter or click out of the box to apply a new value.

## Where things are saved

One small JSON file holds the four lengths, the long-break interval, today's count and the date that count belongs to:

- macOS and Linux: `~/.config/tempo/state.json`
- Windows: `%APPDATA%\tempo\state.json`

Delete the file to return to the defaults (25 / 5 / 15 minutes, long break every 4). A damaged or hand-edited file that no longer parses is quietly ignored and replaced on the next save.

## How the cycle works

1. You press Space and the focus clock counts down.
2. At zero the bell rings, the session count goes up by one, and the next phase starts by itself.
3. If the new total is a multiple of your long-break interval you get the long break, otherwise the short one.
4. When the break ends the next focus block begins.

Skipping a focus block does not count it as completed. Skipping a break simply returns you to focus. Changing a length while the timer is running affects the next phase, not the one on screen; while paused or stopped it resets the clock to the new value immediately.

## Things it does not do

- It does not keep the clock honest across sleep. The countdown is driven by one-second ticks, so if the machine suspends mid-phase the timer pauses with it and will be late.
- The alert is only the system bell. There is no popup, no sound file and no notification centre integration, so on a muted machine you may miss the end of a phase. Glance at the title bar colour or the window title.
- History is not recorded. Only the count for today is kept, not a log of past days.
- Settings are global; there is no notion of profiles or named presets.
- It does not start phases on a schedule or sync between computers.

## Questions people ask

**Why did my count go back to zero?** It is a daily counter. When the app launches on a different date than the one stored, it starts from zero. Ctrl+0 does the same thing on demand.

**Can I use a 50/10 rhythm?** Yes. Enter 50 for focus and 10 for short break, and set the long-break interval to whatever feels right.

**Does the break start without me asking?** Yes, and that is deliberate. If you would rather decide yourself, pause as soon as the phase changes.

**Can I run two copies?** You can, but they share the same state file and whichever closes last wins.

**The window title flickers a bit.** It changes every second with the countdown; some window managers redraw the title bar on each change.

## A worked example

Say you are writing a report and set 40 minutes of focus, 8 of short break, 20 of long break, with a long break every third round. You press Space at 09:00. At 09:40 the bell rings, the counter reads 1 and the green short break starts. At 09:48 it rings again and focus resumes. After the third focus block the counter reads 3, and because 3 divides evenly by your interval the next break is the blue long one. If the phone rings during the second block, press Space to pause, and press it again when you are back; nothing is lost and nothing counts until a block runs to zero.

## Tips for using it well

- Keep the window small and in a corner of the screen. The coloured digits are readable at a glance, and the title bar mirrors the clock for when the window is hidden behind others.
- If a block finishes early because you really did finish, press S rather than waiting. It moves on without crediting a session you did not complete, which keeps the count honest.
- Treat the daily number as a gentle feedback signal rather than a target. Six to ten blocks is a typical productive day for focused desk work.
- Use R when you get interrupted early in a block and want a clean start rather than a half-spent clock.

## Behaviour details worth knowing

The clock is a plain countdown in whole seconds. The state file is written whenever you change a setting, whenever a focus block completes, and when you close the window. If the file cannot be written (a read-only home folder, for instance), the app carries on and simply will not remember anything. Values typed into the number boxes are cleaned up: text that is not a number leaves the old value in place, and numbers outside the allowed range are pulled back to the nearest limit.

Because the phase change calls the bell, some desktop environments show a visual flash instead of a sound. That is a system setting, not something the app controls.

## Ideas for later

- A choice of sound for the end of each phase.
- A small per-day log so you can see how the week went.
- A compact mode that shrinks the window to just the clock.
- Optional pause when the screen locks.

## License

MIT, see LICENSE.
