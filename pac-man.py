import sys
from src.config.loader import ConfigLoader


def main() -> int:
    if len(sys.argv) != 2:
        print("Us: python3 pac-man.py config.json")
        return 1

    loader = ConfigLoader(sys.argv[1])
    config = loader.load()
    for warning in loader.warnings:
        print(f"[WARNING] {warning}")

    try:
        from src.game.app import App
    except ImportError as exc:
        print(f"ERROR required package is missing: {exc}")
        return 1

    try:
        app = App(config, sys.argv[1])
        app.run()
    except Exception as exc:  # last resort: a message, never a traceback
        print(f"[ERROR] The game stopped: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())