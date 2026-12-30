# Bomberman

A tile based Bomberman style arcade game made with Python 3 and Pygame CE.
Move through a generated maze, place bombs to clear destructible walls, and
defeat every enemy before time runs out.

## Run the game

From the project directory, create a virtual environment and install the
dependency:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

On Debian or Ubuntu, install the `python3-venv` package if creating the virtual
environment fails. You can also activate the environment with
`source .venv/bin/activate` and then run `python -m pip install -r
requirements.txt` and `python main.py`.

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
