from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Dict, List
from .defaults import (
    DEFAULT_CONFIG,
    MIN_LEVELS,
    MIN_LEVEL_SIZE,
    MAX_LEVEL_WIDTH,
    MAX_LEVEL_HEIGHT,
)
from typing import Optional


@dataclass
class LevelConfig:
    """Keep the dimensions together so each level can have its own size."""

    width: int
    height: int


@dataclass
class GameConfig:
    """Give game code named settings after the loader checks the raw JSON."""

    highscore_filename: str
    seed: int
    lives: int
    level_max_time: int
    points_per_pacgum: int
    points_per_super_pacgum: int
    points_per_ghost: int
    # Give each config its own list so edits cannot leak between games.
    levels: List[LevelConfig] = field(default_factory=list)


class ConfigLoader:
    """Collect warnings so one bad setting does not stop the game loading."""

    def __init__(self, path: str) -> None:
        """Store the config path and start with an empty warning list."""
        self.path = Path(path)
        self.warnings: List[str] = []

    def _read_raw(self) -> Dict[str, Any]:
        """Use one file warning instead of a warning for every missing key."""
        try:
            # Accept a UTF-8 file with or without a byte order mark.
            with open(self.path, "r", encoding="utf-8-sig") as f:
                lines: List[str] = f.readlines()
        except FileNotFoundError:
            self.warnings.append(
                f"Config file '{self.path}' not found. Using defaults."
            )
            return DEFAULT_CONFIG
        except (OSError, UnicodeDecodeError) as e:
            self.warnings.append(
                f"Could not read '{self.path}' ({e}). Using defaults."
            )
            return DEFAULT_CONFIG

        cleaned = self._strip_comments(lines)

        try:
            data = json.loads(cleaned)
        except ValueError as exc:
            # This covers broken JSON and integers too long for Python.
            self.warnings.append(
                f"Invalid JSON in '{self.path}' ({exc}). Using defaults."
            )
            return DEFAULT_CONFIG

        if not isinstance(data, dict):
            self.warnings.append(
                "Config root must be a JSON object. Using defaults."
            )
            return DEFAULT_CONFIG

        return data

    def _strip_comments(self, lines: List[str]) -> str:
        """
        Replace whole comment lines with newlines to preserve JSON error
        line numbers. Keep markers inside JSON strings intact.
        """
        result = ""
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                result += "\n"
            else:
                result += line
        return result

    def _merge_with_defaults(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        """Warn before replacing a missing or invalid setting."""
        result: Dict[str, Any] = {}

        for key, default_value in DEFAULT_CONFIG.items():
            # Each level has its own dimensions to check.
            if key == "levels":
                continue

            # The config itself may already be named highscores.json.
            if key == "highscore_filename" and default_value == self.path.name:
                default_value = "game_scores.json"

            value = raw.get(key)
            if not self._is_valid_scalar(key, value, default_value):
                self.warnings.append(
                    f"Invalid or missing '{key}', using default "
                    f"({default_value})."
                )
                value = default_value

            result[key] = value

        return result

    def _is_valid_scalar(self, key: str, value: Any, default: Any) -> bool:
        """
        Check the expected type before comparing values against their
        limits.
        """
        # Python treats bool as a kind of int. True must not become one life.
        if isinstance(default, int) and not isinstance(default, bool):
            if not isinstance(value, int) or isinstance(value, bool):
                return False

        # lives must started by 3 lives min.
        if key == "lives" and value < 3:
            return False

        if isinstance(default, str):
            if not isinstance(value, str):
                return False

        if key in {"lives", "level_max_time"} and value <= 0:
            return False

        if key.startswith("points_per_") and value < 0:
            return False

        # Zero requests a random maze, which is reserved for later levels.
        if key == "seed" and value <= 0:
            return False

        # Keep saves beside the config and reject the config's own filename.
        if key == "highscore_filename":
            filename = Path(value)
            if (
                filename.name != value
                or filename.suffix.lower() != ".json"
                or filename.name == self.path.name
            ):
                return False

        return True

    def _validate_single_level(
        self, entry: Any, index: int
    ) -> Optional[LevelConfig]:
        """
        Skip a malformed entry, but replace a bad dimension independently so
        the other dimension can still be used.
        """
        if not isinstance(entry, dict):
            self.warnings.append(
                f"Level #{index + 1} is not a valid object, skipping."
            )
            return None

        default = DEFAULT_CONFIG["levels"][0]

        width = entry.get("width")
        if (
            not isinstance(width, int)
            or isinstance(width, bool)
            or not (MIN_LEVEL_SIZE <= width <= MAX_LEVEL_WIDTH)
        ):
            self.warnings.append(
                f"Level #{index + 1}: missing or invalid 'width', using "
                f"default ({default['width']})."
            )
            width = default["width"]

        height = entry.get("height")
        if (
            not isinstance(height, int)
            or isinstance(height, bool)
            or not (MIN_LEVEL_SIZE <= height <= MAX_LEVEL_HEIGHT)
        ):
            self.warnings.append(
                f"Level #{index + 1}: missing or invalid 'height', using "
                f"default ({default['height']})."
            )
            height = default["height"]

        return LevelConfig(width=width, height=height)

    def _validate_levels(self, raw_levels: Any) -> List[LevelConfig]:
        """
        Keep valid levels in order and fill any gaps with default levels.
        """
        levels: List[LevelConfig] = []

        if isinstance(raw_levels, list) and raw_levels:
            for i, entry in enumerate(raw_levels):
                level = self._validate_single_level(entry, i)

                if level is not None:
                    levels.append(level)
        else:
            self.warnings.append(
                "Missing, empty or invalid 'levels' array. Using defaults."
            )

        return self._pad_to_minimum(levels)

    def _pad_to_minimum(self, levels: List[LevelConfig]) -> List[LevelConfig]:
        """
        Append default sizes until the minimum is met. Longer lists stay
        intact.
        """
        defaults = DEFAULT_CONFIG["levels"]

        index = 0
        while len(levels) < MIN_LEVELS:
            # Wrap around if we need more levels than the default list
            # contains.
            default_level = defaults[index % len(defaults)]
            levels.append(
                LevelConfig(
                    width=default_level["width"],
                    height=default_level["height"],
                )
            )
            index += 1

        return levels

    def load(self) -> GameConfig:
        """
        Read the file once and validate simple settings and levels
        separately.
        """
        raw = self._read_raw()
        merged = self._merge_with_defaults(raw)
        merged["levels"] = self._validate_levels(raw.get("levels"))
        return self._build_config(merged)

    def _build_config(self, merged: Dict[str, Any]) -> GameConfig:
        """
        Turn the checked dictionary into the object the rest of the game
        uses.
        """
        return GameConfig(
            highscore_filename=merged["highscore_filename"],
            seed=merged["seed"],
            lives=merged["lives"],
            level_max_time=merged["level_max_time"],
            points_per_pacgum=merged["points_per_pacgum"],
            points_per_super_pacgum=merged["points_per_super_pacgum"],
            points_per_ghost=merged["points_per_ghost"],
            levels=merged["levels"],
        )
