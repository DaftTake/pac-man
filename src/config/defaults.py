from typing import Any, Dict, List, TypedDict


class DefaultLevel(TypedDict):
    """
    Describe the width and height keys used before building a LevelConfig.
    """

    width: int
    height: int


DEFAULT_HIGHSCORE_FILENAME: str = "highscores.json"
DEFAULT_SEED: int = 42
DEFAULT_LIVES: int = 3
DEFAULT_LEVEL_MAX_TIME: int = 90

DEFAULT_POINTS_PER_PACGUM: int = 10
DEFAULT_POINTS_PER_SUPER_PACGUM: int = 50
DEFAULT_POINTS_PER_GHOST: int = 200


# Grow the maze one dimension at a time as the default levels progress.
DEFAULT_LEVELS: List[DefaultLevel] = [
    {"width": 21, "height": 21},
    {"width": 23, "height": 21},
    {"width": 23, "height": 23},
    {"width": 25, "height": 23},
    {"width": 25, "height": 25},
    {"width": 27, "height": 25},
    {"width": 27, "height": 27},
    {"width": 29, "height": 27},
    {"width": 29, "height": 29},
    {"width": 31, "height": 29},
]


MIN_LEVELS: int = 10
MIN_LEVEL_SIZE: int = 11
MAX_LEVEL_WIDTH: int = 31
MAX_LEVEL_HEIGHT: int = 29

SUPER_PACGUM_COUNT: int = 4

# The loader uses these keys to decide which settings it recognizes.
DEFAULT_CONFIG: Dict[str, Any] = {
    "highscore_filename": DEFAULT_HIGHSCORE_FILENAME,
    "seed": DEFAULT_SEED,
    "lives": DEFAULT_LIVES,
    "level_max_time": DEFAULT_LEVEL_MAX_TIME,
    "points_per_pacgum": DEFAULT_POINTS_PER_PACGUM,
    "points_per_super_pacgum": DEFAULT_POINTS_PER_SUPER_PACGUM,
    "points_per_ghost": DEFAULT_POINTS_PER_GHOST,
    "levels": DEFAULT_LEVELS,
}
