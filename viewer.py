DIRECTIONS = ("up", "down", "left", "right")

WINDOW_WIDTH = 1800
WINDOW_HEIGHT = 960


def main(config_path: str = "config.json") -> None:
    """
    Preview the first level directly. The full menu and level loop live in
    App.
    """
    from src.config.loader import ConfigLoader
    from src.game.engine import GameEngine
    from src.game.highscores import HighscoreManager
    from src.ui.renderer import Canvas, Renderer
    from src.ui.hud import Hud

    loader = ConfigLoader(config_path)
    config = loader.load()
    for warning in loader.warnings:
        print(f"[WARNING] {warning}")
    highscores = HighscoreManager(config.highscore_filename, config_path)
    highscores.load()
    for warning in highscores.warnings:
        print(f"[WARNING] {warning}")
    from src.maze.adapter import create_maze

    maze = create_maze(config.levels[0], config.seed)
    engine = GameEngine(config, maze)
    canvas = Canvas(WINDOW_WIDTH, WINDOW_HEIGHT, "Pac-Man")
    try:
        renderer = Renderer(canvas)
        renderer.set_level(maze)
        hud = Hud(canvas)

        dt = 0.0
        while not canvas.should_close():
            for key in canvas.poll_keys():
                if key in DIRECTIONS:
                    engine.request_direction(key)
                elif key == "pause":
                    if engine.paused:
                        engine.resume()
                    else:
                        engine.pause()
                elif key == "cheat":
                    engine.cheats.toggle_enabled()
                elif key == "invincible":
                    engine.cheats.toggle_invincible()
                elif key == "skip":
                    engine.cheats.request_skip_level()
            engine.update(dt)

            # Pass both ends of each move so drawing can follow engine
            # progress.
            player = (engine.previous_player_position, engine.player.position)
            ghosts = [
                (
                    (engine.previous_ghost_positions[ghost], ghost.position),
                    ghost.state.name.lower(),
                )
                for ghost in engine.ghosts
            ]
            renderer.tick(dt)
            renderer.draw_frame(
                engine.pellets.pacgums,
                engine.pellets.super_pacgums,
                player,
                ghosts,
                engine.get_movement_progress(),
                engine.power_remaining,
                engine.get_player_movement_progress(),
            )
            hud.draw_all(
                engine.score,
                engine.player.lives,
                1,
                len(config.levels),
                engine.time_remaining,
                engine.cheats.active_labels(),
            )
            # Use the time spent on this frame for the next engine update.
            dt = canvas.present()
    finally:
        # Release the window even if drawing or input raises an error.
        canvas.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (ImportError, ValueError, OSError) as exc:
        print(f"[ERROR] {exc}")
        raise SystemExit(1)
