import sys
from pathlib import Path
from src.config.loader import ConfigLoader


def main() -> int:
    """Return a process exit code so the shell can tell if startup failed."""
    # A double-click on the packaged game supplies no config argument.
    if len(sys.argv) == 1 and getattr(sys, "frozen", False):
        config_path = str(Path(sys.executable).with_name("config.json"))
    elif len(sys.argv) == 2:
        config_path = sys.argv[1]
    else:
        print("Usage: python3 pac-man.py config.json")
        return 1

    loader = ConfigLoader(config_path)
    config = loader.load()
    for warning in loader.warnings:
        print(f"[WARNING] {warning}")

    try:
        # Import here so a missing game package gets its own error message.
        from src.game.app import App
    except ImportError as exc:
        print(f"ERROR required package is missing: {exc}")
        return 1

    try:
        # Keep failures while running the game separate from import errors.
        app = App(config, config_path)
        app.run()
    except Exception as exc:
        print(f"[ERROR] The game stopped: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nGame closed.")
