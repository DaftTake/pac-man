from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Dict, List

# walid bla manhtaj naxreh data class :)
# na9der ndirl level = LevelConfig(width=walid, height=moussa) 
@dataclass
class LevelConfig:
    width: int
    height: int 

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

# had ster field(default_factory=list) fiels hia func men dataclass
# darnaha hitach ghadi yatra error ila darna empty list like [] hitach "[]" mutable
# ou ila 9adina bzf dail objects men GameConfig 

class ConfigLoader:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.warnings: List[str] = [] # darna hadi hitach khasna nkamlo men ba3ed
        # na9raw had errors li 3andana ou ptab3ohom without stoping..

    def _read_raw(self) -> Dict[str, Any]:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                lines: List[str] = f.readlines() # returned list of stringes
        except FileNotFoundError:
            self.warnings.append(
                f"Config file '{self.path}' not found. Using defaults."
            )
            return {}
        except OSError as exc:
            self.warnings.append(
                f"Could not read '{self.path}' ({exc}). Using defaults."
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
            if not stripped.startswith("#") and not stripped.startswith("//"):
                result += line
        return result