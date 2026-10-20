import sys
from src.config.loader import ConfigLoader


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 pac_man.py <config.json>")
        sys.exit(1)

    loader = ConfigLoader(sys.argv[1])
    config = loader.load()

    for warning in loader.warnings:
        print(f"[WARNING] {warning}")

    # print(f"Config loaded successfully: {len(config.levels)} levels.")
    # print(f"  seed={config.seed}, lives={config.lives}, "
    #       f"level_max_time={config.level_max_time}")
        
    # print("seed", config.seed)
    # print("filename", config.highscore_filename)
    # print("lives", config.lives)
    # print("time iv", config.level_max_time)
    # print("ghost", config.points_per_ghost)
    # print("normal_pacgum", config.points_per_pacgum)
    # print("super", config.points_per_super_pacgum)
    for i, level in enumerate(config.levels, 1):
        print(i, level)
    # next step: pass `config` to the maze generator adapter waild


if __name__ == "__main__":
    main()