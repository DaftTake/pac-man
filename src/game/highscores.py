"""Read and write the ten best scores."""

import json
from pathlib import Path


class HighscoreManager:
    def __init__(self, filename: str, config_file: str) -> None:
        name = Path(filename)
        config_path = Path(config_file).resolve()
        if name.name != filename or name.suffix.lower() != ".json":
            raise ValueError("Highscore filename must be a .json filename")
        self.path = config_path.parent / name
        if self.path.resolve() == config_path:
            raise ValueError("Highscore file cannot be the config file")
        self.scores: list[tuple[str, int]] = []
        self.warnings: list[str] = []
        self.ready = False

    def load(self) -> list[tuple[str, int]]:
        """Read valid scores; protect files that are not highscore files."""
        self.scores = []
        self.ready = False
        try:
            with self.path.open("r") as file:
                data = json.load(file)
        except FileNotFoundError:
            self.ready = True
            return self.scores
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            self.warnings.append(f"Could not read highscores: {exc}")
            return self.scores

        if not isinstance(data, dict) or not isinstance(data.get("highscores"), list):
            self.warnings.append("Highscore file has an invalid format")
            return self.scores

        self.ready = True
        for entry in data["highscores"]:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            score = entry.get("score")
            if self.valid_name(name) and type(score) is int and score >= 0:
                self.scores.append((name, score))
        self.scores.sort(key=lambda item: item[1], reverse=True)
        self.scores = self.scores[:10]
        return self.scores

    def valid_name(self, name: object) -> bool:
        if not isinstance(name, str):
            return False
        if len(name) == 0 or len(name) > 10:
            return False

        has_letter_or_number = False
        for character in name:
            if character == " ":
                continue
            if not character.isascii() or not character.isalnum():
                return False
            has_letter_or_number = True

        return has_letter_or_number

    def add(self, name: str, score: int) -> None:
        """Add a final score and keep the best ten."""
        if not self.valid_name(name):
            raise ValueError("Name must be 1-10 letters, numbers, or spaces")
        if type(score) is not int or score < 0:
            raise ValueError("Score must be a non-negative integer")
        self.scores.append((name, score))
        self.scores.sort(key=lambda item: item[1], reverse=True)
        self.scores = self.scores[:10]

    def save(self) -> bool:
        """Save scores without replacing an unrelated or unreadable file."""
        if not self.ready:
            self.warnings.append("Load highscores before saving; existing file was left alone")
            return False
        entries = []
        for name, score in self.scores:
            entries.append({"name": name, "score": score})
        try:
            with self.path.open("w") as file:
                json.dump({"highscores": entries}, file, indent=2)
                file.write("\n")
        except OSError as exc:
            self.warnings.append(f"Could not save highscores: {exc}")
            return False
        return True
