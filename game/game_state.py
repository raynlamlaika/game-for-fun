from enum import Enum, auto


class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    LEVEL_COMPLETED = auto()
    GAME_OVER = auto()
