# 2D Metroidvania Game

A small 2D platform game made with Python and `pygame-ce`. The player explores one level using
movement, jumping, dash, wall jumping and healing. There are no enemies or combat, as stated in the
scope of the project report.

![Dashing between platforms](docs/screenshot.png)

## How to run (Windows)

You need Python 3.10 or newer from [python.org](https://www.python.org/downloads/).

1. Open PowerShell in the project folder (the one that contains `main.py`).
2. Create a virtual environment:
   ```powershell
   python -m venv .venv
   ```
3. Install the dependencies:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
4. Start the game:
   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

**Using the Run button in VS Code?** It may use your main Python instead of `.venv`. If you see
`No module named 'pygame'`, run this once and try again:

```powershell
python -m pip install -r requirements.txt
```

On macOS or Linux, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

## Controls

| Action | Key |
|---|---|
| Move | A / D or Left / Right arrow |
| Jump | Space (a short press gives a short jump) |
| Wall jump | Space, in the air while touching a wall |
| Dash | Shift |
| Heal | H (on the ground, when a heart is missing) |
| Start / play again | Enter |
| Restart / quit | R / Esc |

**Goal:** reach the blue portal at the right end of the level.

**Tips:** jump and then dash to cross the wide spike pit. To climb a tall wall, hold the direction
key towards it and press Space each time you touch it.

## Folder structure

```
main.py               starts the game
game/
  settings.py         all numbers and colours (speed, gravity, ...)
  controls.py         Input System
  player.py           Player Movement System and Ability System
  physics.py          Physics System and Collision Detection System
  level.py            Environment System
  renderer.py         drawing
  game.py             gameplay loop, joins everything together
levels/level1.txt     the level map, can be edited in any text editor
tests/test_game.py    automatic tests
```

## How it works

Every frame (60 times per second) the game loop in `game/game.py` does this:

```
Read keys -> Update player -> Apply physics -> Detect collisions -> Update game state -> Draw
```

| Topic | Explanation | Where |
|---|---|---|
| Movement | Speed rises by acceleration and falls by friction. Distance = speed x time. | `Player.walk`, `Player.move` |
| Gravity | `v = u + at` gives the new speed, `s = ut + 1/2 at^2` gives the distance. | `physics.apply_gravity` |
| Jump | Gives an upward speed, only when the player is on the ground. | `Player.jump` |
| Dash | Fast movement for 0.15 s without gravity, then a cooldown of 0.8 s. | `Player.dash` |
| Wall jump | If a wall is touched in the air, push away from it and upwards. | `Player.jump`, `physics.find_wall` |
| Healing | Stand still for 0.6 s to get one heart back, then wait for the cooldown. | `Player.heal` |
| Collision | Bounding boxes: if the player overlaps a solid tile, move the player back to its edge. | `physics.move_horizontally`, `physics.move_vertically` |
| Level | Each symbol in the text map becomes a 40 x 40 pixel tile. | `level.py` |

The current state of the player (IDLE, RUN, JUMP, FALL, DASH, HEAL) is shown at the top right of
the screen, which is useful when demonstrating the mechanics.

In Pygame the y-axis points **down**, so an upward speed is negative.

## Testing

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

The tests cover the test plan of the report:

| ID | Test | Result |
|---|---|---|
| TC01 | Move right | Pass |
| TC02 | Move left | Pass |
| TC03 | Jump, no second jump in the air, jump height matches the formula | Pass |
| TC04 | Player stops when the key is released | Pass |
| TC05 | Dash and dash cooldown | Pass |
| TC06 | Wall contact is detected | Pass |
| TC07 | Wall jump goes away from the wall and upwards | Pass |
| TC08 | Healing works, and is refused at full health or in the air | Pass |
| TC09 | Player lands and stays on a platform | Pass |
| TC10 | Walls, ceilings and spikes are handled | Pass |
| TC11 | A simple bot plays the level from start to goal | Pass |
| TC12 | Dash and wall jump work together, and the level needs both | Pass |

## Note on technology

The report mentions C# and its code screenshots are from the Godot engine. This version implements
the same mechanics and the same system design in Python with `pygame-ce`.

## Possible improvements

More levels, enemies, combat, boss battles, sound and a save system (section 8.6 of the report).
