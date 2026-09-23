from typing import Any, Dict, List, TypedDict

class DefaultLevel(TypedDict): # make new typehint for my mypy. was List[Dict[str, int]]
    width: int
    height: int
    pacgum: int

DEFAULT_HIGHSCORE_FILENAME: str = "highscores.json"
DEFAULT_SEED: int = 42
DEFAULT_LIVES: int = 3
DEFAULT_LEVEL_MAX_TIME: int = 90

DEFAULT_POINTS_PER_PACGUM: int = 10
DEFAULT_POINTS_PER_SUPER_PACGUM: int = 50
DEFAULT_POINTS_PER_GHOST: int = 200


DEFAULT_LEVELS: List[DefaultLevel] = [
    {"width": 21, "height": 21, "pacgum": 42},
]


MIN_LEVELS: int = 10
LEVEL_GROWTH_FACTOR: float = 1.10
MIN_LEVEL_SIZE: int = 11
MAX_LEVEL_SIZE: int = 51


SUPER_PACGUM_COUNT: int = 4 # hadi ghadi tab9a constant.

# darna had dict bach f lmarhala jaya dail loader f loader.py na9der nakhed defualt
# configuration easy ou khalit hadouk les value bohdhom bach na9der nakhdem bihom menba3ed
# bla manb9a ndir  config.lives == DEFAULT_CONFIG["lives"] .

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