"""Start the game with a JSON configuration file."""

import sys


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python pac-man.py <config.json>")
        return 1

    try:
        from viewer import main as run_game
        run_game(sys.argv[1])
    except (ImportError, ValueError, OSError) as exc:
        print(f"[ERROR] {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
