from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Dict, List
from .defaults import (
    DEFAULT_CONFIG,
    MIN_LEVELS,
    MIN_LEVEL_SIZE,
    MAX_LEVEL_SIZE,
)
from typing import Optional

# walid bla manhtaj naxreh data class :)
# na9der ndirl level = LevelConfig(width=walid, height=moussa) 
@dataclass
class LevelConfig:
    width: int
    height: int
    pacgum: int 

# hna dataclass ghadi tsahel 3lina lkhamda, accses-> obj.walid
@dataclass
class GameConfig:

    highscore_filename: str
    seed: int
    lives: int
    level_max_time: int
    points_per_pacgum: int
    points_per_super_pacgum: int
    points_per_ghost: int
    levels: List[LevelConfig] = field(default_factory=list)

# had ster field(default_factory=list) fiels hia funt men dataclass
# darnaha hitach ghadi yatra error ila darna empty list like [] hitach "[]" mutable

class ConfigLoader:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.warnings: List[str] = [] # darna hadi hitach khasna nkamlo men ba3ed
        # na9raw had errors li 3andana ou natba3hom without stoping..

    def _read_raw(self) -> Dict[str, Any]:
        try:
            with open(self.path, "r", encoding="utf-8-sig") as f:
                lines: List[str] = f.readlines() # returned list of stringes
        except FileNotFoundError:
            self.warnings.append(
                f"Config file '{self.path}' not found. Using defaults."
            )
            return {}
        except (OSError, UnicodeDecodeError) as e:
            self.warnings.append(
                f"Could not read '{self.path}' ({e}). Using defaults."
            )
            return {}

        cleaned = self._strip_comments(lines)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            self.warnings.append(
                f"Invalid JSON in '{self.path}' ({exc}). Using defaults."
            )
            return {}

        if not isinstance(data, dict):
            self.warnings.append(
                "Config root must be a JSON object. Using defaults."
            )
            return {}

        return data

    def _strip_comments(self, lines: List[str]) -> str:

        result = ""
        for line in lines:
            stripped = line.strip()
            if  stripped.startswith("#") and  stripped.startswith("//"):
                result += "\n"
            else:
                result += line
        return result

    def _merge_with_defaults(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        result: Dict[str, Any] = {}

        for key, default_value in DEFAULT_CONFIG.items():
            if key == "levels":
                continue  # handled separately by _validate_levels

            value = raw.get(key, default_value)
            if not self._is_valid_scalar(key, value, default_value):
                self.warnings.append(
                    f"Invalid or missing '{key}', using default "
                    f"({default_value})."
                )
                value = default_value

            result[key] = value

        return result

    def _is_valid_scalar(
        self, key: str, value: Any, default: Any
    ) -> bool:

        if isinstance(default, int) and not isinstance(default, bool):
            if not isinstance(value, int) or isinstance(value, bool):
                return False

        if isinstance(default, str):
            if not isinstance(value, str):
                return False

        if key in {"lives", "level_max_time"} and value <= 0:
            return False

        if key.startswith("points_per_") and value < 0:
            return False

        if key == "seed" and value < 0:
            return False

        if key == "highscore_filename" and not value.strip():
            return False # we shoud handle more detais here.

        return True
    # //////////////// levelss parts

    def _validate_single_level(
        self, entry: Any, index: int
    ) -> Optional[LevelConfig]:

        if not isinstance(entry, dict):
            self.warnings.append(
                f"Level #{index + 1} is not a valid object, skipping."
            )
            return None

        default = DEFAULT_CONFIG["levels"][0]

        width = entry.get("width", default["width"])
        if not isinstance(width, int) or isinstance(width, bool) or not (
            MIN_LEVEL_SIZE <= width <= MAX_LEVEL_SIZE
        ):
            self.warnings.append(
                f"Level #{index}: invalid 'width', using default "
                f"({default['width']})."
            )
            width = default["width"]

        height = entry.get("height", default["height"])
        if not isinstance(height, int) or isinstance(height, bool) or not (
            MIN_LEVEL_SIZE <= height <= MAX_LEVEL_SIZE
        ):
            self.warnings.append(
                f"Level #{index}: invalid 'height', using default "
                f"({default['height']})."
            )
            height = default["height"]
        
        pacgum = entry.get("pacgum", default["pacgum"])
        if not isinstance(pacgum, int) or isinstance(pacgum, bool) or pacgum < 0:
            self.warnings.append(
                f"Level #{index}: invalid 'pacgum', using default "
                f"({default['pacgum']})."
            )
            pacgum = default["pacgum"]

        return LevelConfig(width=width, height=height, pacgum=pacgum)


    def _validate_levels(self, raw_levels: Any) -> List[LevelConfig]:
        levels: List[LevelConfig] = []

        if isinstance(raw_levels, list):
            for i, entry in enumerate(raw_levels):
                level = self._validate_single_level(entry, i)

                if level is not None:
                    levels.append(level)
        else:
            self.warnings.append(
                "Missing or invalid 'levels' array. Using default level."
            )

        if not levels:
            default = DEFAULT_CONFIG["levels"][0]
            levels.append(
                LevelConfig(
                    width=default["width"],
                    height=default["height"],
                    pacgum=default["pacgum"]
                    )
            )


        return self._pad_to_minimum(levels)

    def _pad_to_minimum(
        self, levels: List[LevelConfig]
    ) -> List[LevelConfig]:
        defaults = DEFAULT_CONFIG["levels"]

        index = 0
        while len(levels) < MIN_LEVELS:
            default_level = defaults[index % len(defaults)]
            levels.append(
                LevelConfig(
                    width=default_level["width"],
                    height=default_level["height"],
                    pacgum=default_level["pacgum"],
                )
            )
            index += 1

        return levels

    def load(self) -> GameConfig:
        raw = self._read_raw()
        merged = self._merge_with_defaults(raw)
        merged["levels"] = self._validate_levels(raw.get("levels"))
        return self._build_config(merged)

    def _build_config(self, merged: Dict[str, Any]) -> GameConfig:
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