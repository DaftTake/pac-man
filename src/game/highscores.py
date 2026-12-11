"""Load, validate and save the ten best scores beside the game config."""

import json
from pathlib import Path


class HighscoreManager:
    """
    Keep scores in memory and collect file warnings for the caller to show.
    """
    def __init__(self, filename: str, config_file: str) -> None:
        """
        Choose a JSON filename beside the config and protect the config itself.

        Reject paths so the score setting cannot choose a different directory.
        Loading must happen before saving to check any existing file first.
        """
        name = Path(filename)
        config_path = Path(config_file).resolve()
        if name.name != filename or name.suffix.lower() != ".json":
            raise ValueError("Highscore filename must be a .json filename")
        self.path = config_path.parent / name
        # Resolve both paths so an alias to the config is also rejected.
        if self.path.resolve() == config_path:
            raise ValueError("Highscore file cannot be the config file")
        self.scores: list[tuple[str, int]] = []
        self.warnings: list[str] = []
        # Ready means load has allowed saving, not merely that scores exist.
        self.ready = False

    def load(self) -> list[tuple[str, int]]:
        """
        Return valid scores sorted highest first, keeping at most ten.

        A missing file is normal on the first run. An unreadable file or wrong
        outer format leaves saving disabled so we do not overwrite it. Inside a
        valid score list, skip bad entries instead of losing all the good ones.
        """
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

        if (
            not isinstance(data, dict)
            or not isinstance(data.get("highscores"), list)
        ):
            self.warnings.append("Highscore file has an invalid format")
            return self.scores

        self.ready = True
        for entry in data["highscores"]:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name", "")
            score = entry.get("score")
            # JSON booleans behave like integers in Python; reject them here.
            if self.valid_name(name) and type(score) is int and score >= 0:
                self.scores.append((name, score))
        self.scores.sort(key=lambda item: item[1], reverse=True)
        self.scores = self.scores[:10]
        return self.scores

    def valid_name(self, name: object) -> bool:
        """
        Accept 1-10 ASCII letters, digits or spaces, but not spaces alone.

        Check one character at a time so the accepted name rules stay clear.
        """
        if not isinstance(name, str):
            return False
        if len(name) == 0 or len(name) > 10:
            return False

        # Spaces are allowed inside a name, but cannot be the whole name.
        has_letter_or_number = False
        for character in name:
            if character == " ":
                continue
            if not character.isascii() or not character.isalnum():
                return False
            has_letter_or_number = True

        return has_letter_or_number

    def add(self, name: str, score: int) -> None:
        """
        Validate a finished score and keep the best ten in memory.

        Raise ValueError if the name or score breaks the validation rules.
        Saving is separate; adding a score does not write to disk.
        """
        if not self.valid_name(name):
            raise ValueError("Name must be 1-10 letters, numbers, or spaces")
        if type(score) is not int or score < 0:
            raise ValueError("Score must be a non-negative integer")
        self.scores.append((name, score))
        self.scores.sort(key=lambda item: item[1], reverse=True)
        self.scores = self.scores[:10]

    def save(self) -> bool:
        """
        Write the current scores and return whether the write succeeded.

        Only write after load accepted the file or found that it did not exist.
        Report file errors as warnings so the caller can keep the game running.
        """
        if not self.ready:
            self.warnings.append(
                "Load highscores before saving; existing file was left alone"
            )
            return False
        # Tuples are convenient in memory; named fields make the JSON clear.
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
