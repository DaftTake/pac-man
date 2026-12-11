import sys
from src.config.loader import ConfigLoader


def main() -> int:
    """Return a process exit code so the shell can tell if startup failed."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py config.json")
        return 1

    loader = ConfigLoader(sys.argv[1])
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
        app = App(config, sys.argv[1])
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
