# Bomberman

A tile based Bomberman style arcade game made with Python 3 and Pygame CE.
Move through a generated maze, place bombs to clear destructible walls, and
defeat every enemy before time runs out.

## Run the game

You need Python 3.10 or newer. Install Python from [python.org](https://www.python.org/downloads/)
if it is not already installed. On Windows, enable **Add Python to PATH** in
the installer. Then open a terminal in the folder containing this README and
copy the command for your system. It creates a private `.venv` folder, installs
the game dependency from `requirements.txt`, and starts the game. Run it again
later to update dependencies and play.

### Windows (PowerShell)

```powershell
if (-not (Test-Path .venv)) { py -3 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

If `py` is not recognized, install Python from python.org with **Add Python to
PATH** enabled, then reopen PowerShell and try again.

### Linux (Terminal)

```bash
if [ ! -d .venv ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

On Debian or Ubuntu, if creating the virtual environment reports that `venv`
is missing, run `sudo apt install python3-venv` once, then copy the Linux
commands again. Other Linux distributions may package the venv support
separately.

## How to play

Start from the main menu. Move around the maze and press Space to leave a bomb.
Bombs detonate after two seconds. Their flames travel in four directions,
stopping at solid walls and stopping after destroying the first destructible
wall in each direction. Flames can trigger other bombs. Avoid flames and enemy
contact; each hit costs a life. Clear all enemies to advance to the next level.

Each level lasts up to three minutes. Defeating an enemy earns 100 points times
the current level. Clearing a level also awards 10 points for each whole second
remaining. If time expires, the level restarts and costs a life. The game ends
when no lives remain.

The four enemy colors have different base movement speeds. All move through
open tiles and change direction when blocked or after a short interval. Yellow
enemies sometimes choose a direction that moves them closer to the player.
Enemies get faster as levels increase.

## Screenshots and level structure

The main menu and game-over screen use the `cover_start.png` and
`cover_game_over.png` artwork shown below. Press Enter or Space at the start
cover to begin a run.

![Bomberman main menu](docs/screenshots/main-menu.png)

During a level, the maze fills the main area and the panel below shows score,
level, remaining enemies, time, and lives. Move through the maze, place bombs,
and avoid enemies and explosions.

![Level one gameplay with player, enemies, maze, and HUD](docs/screenshots/level-one-gameplay.png)

This annotated map explains the solid walls, breakable walls, open paths, and
spawn positions. The outer border and fixed interior blocks form the maze;
breakable blocks can be cleared with bombs. The top spawn lane stays clear.
Defeat every enemy to advance. Later levels add enemies and breakable walls,
and the layout is repeatable for each level number.

![Annotated level map and level progression](docs/screenshots/level-structure.png)

Press Escape during play to pause. Clearing the last enemy opens the level
complete screen; press Enter or Space to continue. Losing all lives opens the
game over screen.

### Paused

![Pause screen](docs/screenshots/pause-screen.png)

### Level cleared

![Level cleared screen](docs/screenshots/level-cleared.png)

### Game over

![Game over screen](docs/screenshots/game-over.png)

## Controls

| Input | Action |
| --- | --- |
| Arrow keys or WASD | Move |
| Space | Place a bomb; also starts or advances from menus |
| Enter | Start, resume, or advance, depending on the current screen |
| Escape | Pause while playing; return to menu from some end screens; quit from the main menu |
| R | Restart from the pause or game over screen |
| `+` / `-` | Increase or decrease window scale |
| On-screen `+` / `-` buttons | Increase or decrease window scale |

The window has four scale settings: 75%, 100%, 125%, and 150%.

## Map and level generation

There is no separate base map file. `MapManager` builds the tile grid in
`game/map_manager.py`. The default map is 15 columns by 13 rows. Its outer edge
and every other tile at even coordinates are solid walls. Other open cells may
receive destructible walls at random. The player spawn lane along the top is
kept clear, and enemies spawn on that lane away from the player.

Each level uses a seed derived from its level number, so the same level number
produces the same wall layout and enemy setup. Destructible wall density and
enemy count increase with level. Bombs can remove destructible walls during a
level; those changes are reset when a level is started again.

## Project layout

| Path | Responsibility |
| --- | --- |
| `main.py` | Starts the game loop |
| `settings.py` | Map dimensions, screen size, movement speeds, timers, and colors |
| `game/game.py` | Main loop, input, game states, level setup, scoring, and rendering |
| `game/map_manager.py` | Generates and renders the tile map; converts between world and tile coordinates |
| `game/player.py` | Player movement, wall and bomb collision, lives, and sprite rendering |
| `game/enemy.py` | Enemy movement, direction choices, collision, and rendering |
| `game/bomb.py` | Bomb placement, fuses, chain reactions, blast behavior, and rendering |
| `game/hud.py` | Score, level, enemy count, timer, lives, and resize buttons |
| `game/asset_manager.py` | Loads image assets and creates placeholders when an image is missing |
| `game/game_state.py` | Defines the menu, playing, paused, level-complete, and game-over states |
| `assets/` | Optional images used by the game |

## Python code walkthrough for beginners

### Where Python starts

`main.py` is the entry point. When you run `python main.py`, Python reaches
this check:

```python
if __name__ == "__main__":
    main()
```

`main()` creates a `BombermanGame` object and calls its `run()` method. The
main class is in `game/game.py`. An `import` at the top of a file makes code
from another file available. For example, `game.py` imports `Player` so it
can create the player when a level starts.

### Classes, objects, and `self`

A class describes an object and the data and actions it has. `Player` in
`game/player.py` is a class. The line `self.player = Player(...)` in
`game/game.py` creates a player object.

Inside a method, `self` means “this particular object.” The player's position
is stored as `self.x` and `self.y`, so each player object has its own
coordinates. A method is a function that belongs to a class. For example,
`self.player.update(...)` asks the current player object to handle movement
for this frame.

### Variables and common containers

The game uses a few common Python containers:

- A **list** keeps an ordered group of items. `self.enemies` is a list of
  enemies. The game loops through it to update and draw each one.
- A **list of lists** stores the map grid. In `map_manager.py`,
  `self.tiles[y][x]` means column `x` of row `y`.
- A **set** stores distinct values. The player's `escaped_bombs` set remembers
  bombs the player has stepped off, so the player can move away from a newly
  placed bomb.
- A **dictionary** stores values by key. `self.explosions` maps each tile in a
  blast to the time left for that flame.
- `TileType` and `GameState` are **enums**: named choices such as
  `TileType.SOLID_WALL` and `GameState.PAUSED`.

### The game loop: input, update, draw

`BombermanGame.run()` repeats while `self.running` is true. Each pass is one
frame. It reads input events, updates the game if it is playing, and renders
the current screen. `pygame` handles the window, keyboard events, rectangles,
images, and drawing.

The loop measures `dt`, the number of seconds since the previous frame. Moving
by `speed * dt` keeps movement consistent when the frame rate changes. The
game caps unusually large `dt` values so a computer pause does not make the
player jump a long distance.

### Following one movement update

The player movement code is `Player.update()` in `game/player.py`:

1. It checks which movement keys are held and turns them into `dx` and `dy`
   values. Left or up is negative; right or down is positive.
2. It multiplies the direction by the player's speed and `dt` to get the
   distance for this frame.
3. It temporarily moves the player and builds a `pygame.Rect` around the
   player. Rectangles make collision checks easier.
4. `game_map.solid_at_world(rect)` checks whether that rectangle overlaps a
   wall. If it does, the code restores the old coordinate.

The player's position uses pixels. The map uses tile coordinates. Methods
such as `world_to_tile()` and `tile_center()` in `MapManager` convert between
them.

### How a level is made

`BombermanGame._start_level()` in `game/game.py` starts a level. It asks the
`MapManager` to generate a grid, places the player near the upper left, creates
enemies, clears the bomb manager, and changes the state to `PLAYING`.

In `MapManager.generate()`, a nested loop visits every row and column. The
coordinates `x` and `y` decide whether a tile is a border wall, an inside
wall, or open floor. `random.Random(seed)` makes the layout repeatable for
the same level. A seed is the starting value for a random number generator.

### Bombs and explosions

`BombManager` in `game/bomb.py` owns a list of bombs. Each bomb has a tile, a
fuse timer, and a blast range. During an update, the manager subtracts `dt`
from each fuse. When a fuse reaches zero, `_blast_cells()` checks tiles in
the four directions. A solid wall stops the blast. A destructible wall is
removed and stops that direction's blast. If a blast hits another bomb, that
bomb is queued to explode too; this is a chain reaction.

### Game states

`GameState` in `game/game_state.py` names the screens the game can be in:
`MAIN_MENU`, `PLAYING`, `PAUSED`, `LEVEL_COMPLETED`, and `GAME_OVER`. The main
loop updates the player, bombs, and enemies only while the state is
`PLAYING`. Input handling changes the state when the player starts, pauses,
clears a level, or loses.

### Trace an action through the code

To follow bomb placement, start at keyboard handling in
`BombermanGame._events()` in `game/game.py`. Pressing Space calls
`_place_bomb()`, which asks `BombManager.place()` to add a bomb. The main loop
then calls `BombManager.update()` each frame until that bomb explodes.

When changing something, find the class or method named here, read it and
the code that calls it, then make one small change at a time. Assets are
optional: if an image is missing, `AssetManager` builds a colored placeholder,
so you can still run and study the game.

## Configuration

Change the shared values in `settings.py`:

- `TILE_SIZE`, `MAP_COLUMNS`, and `MAP_ROWS` control the grid.
- `SCREEN_WIDTH` and `HUD_HEIGHT` control the logical screen and status panel.
- `PLAYER_SPEED` and `ENEMY_SPEEDS` control movement.
- `BOMB_FUSE`, `EXPLOSION_DURATION`, and `LEVEL_DURATION` control timers.
- `COLORS` provides fallback colors and interface colors.

`BOMB_RANGE` is defined there as a default value, while the current player
starts with a bomb range of 2 in `game/player.py`. The player's starting bomb
limit is also 2. On later levels, bomb range increases by one every three
levels, up to 5.

## Art assets

The game looks for these PNG files under `assets/`:

| Folder | Expected files |
| --- | --- |
| `assets/player/` | `player_idle.png`, `player_up.png`, `player_down.png`, `player_left.png`, `player_right.png`, `player_hit.png` |
| `assets/enemies/` | `enemy_red.png`, `enemy_blue.png`, `enemy_green.png`, `enemy_yellow.png` |
| `assets/tiles/` | `grass.png`, `wall_solid.png`, `wall_destructible.png`, `wall_destroyed.png` |
| `assets/bombs/` | `bomb.png`, `bomb_animated.png` |
| `assets/explosions/` | `explosion_center.png`, `explosion_horizontal.png`, `explosion_vertical.png`, `explosion_up.png`, `explosion_down.png`, `explosion_left.png`, `explosion_right.png` |
| `assets/ui/` | `heart.png`, `clock.png`, `bomb_icon.png`, `game_logo.png`, `background.png`, `game_over_photo.png` |

Missing images are replaced with colored placeholders; the game does not
download or generate artwork. Transparent PNGs work well for sprites. Images
are scaled to fit their display size. The current renderer does not use every
listed image in every situation; for example, `wall_destroyed.png` is loaded
by the asset manager but destroyed walls are rendered as grass.

## Requirements

- Python 3
- Pygame CE 2.5 or later, below version 3 (`pygame-ce>=2.5,<3`)

The `pygame-ce` package is imported in Python as `pygame`.
