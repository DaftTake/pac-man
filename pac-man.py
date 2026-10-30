import sys
from src.config.loader import ConfigLoader


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 pac_man.py <config.json>")
        sys.exit(1)
    try:

        loader = ConfigLoader(sys.argv[1])
        config = loader.load()
    except ImportError as e:
        print(f"Error: Missing required Modul . {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR : {e}")
        sys.exit(1)

    for warning in loader.warnings:
        print(f"[WARNING] {warning}")

    try:
        from src.maze.adapter import create_maze
        from src.maze.navigation import can_move
    except ImportError as e:
        print(f"[ERROR] Cannot import the maze generator ({e}).")
        sys.exit(1)

    # this is only test adapter is woking, we will remove it later
     for number, level in enumerate(config.levels, start=1):
        if number == 1:
            seed = config.seed
        else:
            seed = 0
        try:
            maze = create_maze(level, seed)
        except ValueError as exc:
            print(f"[ERROR] Level {number}: {exc}")
            sys.exit(1)
        # print(number, level.width, level.height,
            # len(maze.pacgums), maze.player_spawn)
        # print("-" * 20)
        # can_move(maze.grid, (4, 142), "up")





if __name__ == "__main__":
    main()