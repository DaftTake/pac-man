"""Temporary viewer: remove it when the real engine is ready."""

import random

from src.config.loader import ConfigLoader
from src.entities.pacgum import Pellets
from src.entities.player import Player
from src.maze.adapter import Position, create_maze
from src.maze.navigation import can_move, step
from src.ui.renderer import Canvas, Renderer

MOVE_INTERVAL = 0.15
GHOST_INTERVAL = 0.01  # GHOST
DIRECTIONS = ("up", "down", "left", "right")


def ghost_options(grid: list[list[int]], pos: Position) -> list[Position]:  # GHOST
    """Return the cells a ghost can reach in one step."""  # GHOST
    return [  # GHOST
        step(grid, pos, name)  # GHOST
        for name in DIRECTIONS  # GHOST
        if can_move(grid, pos, name)  # GHOST
    ]  # GHOST


def main() -> None:
    """Show the first level, a moving player and a random ghost."""
    config = ConfigLoader("config.json").load()
    maze = create_maze(config.levels[0], config.seed)
    player = Player(maze.player_spawn, config.lives)
    pellets = Pellets.from_maze(maze)
    ghost = maze.ghost_spawns[0]  # GHOST

    canvas = Canvas(800, 640, "Pac-Man")
    renderer = Renderer(canvas)
    renderer.set_level(maze)

    timer = 0.0
    ghost_timer = 0.0  # GHOST
    dt = 0.0
    while not canvas.should_close():
        for key in canvas.poll_keys():
            if key in DIRECTIONS:
                player.set_direction(key)

        timer += dt
        while timer >= MOVE_INTERVAL:
            timer -= MOVE_INTERVAL
            player.update(maze.grid)
            pellets.eat(player.position)

        ghost_timer += dt  # GHOST
        while ghost_timer >= GHOST_INTERVAL:  # GHOST
            ghost_timer -= GHOST_INTERVAL  # GHOST
            options = ghost_options(maze.grid, ghost)  # GHOST
            if options:  # GHOST
                ghost = random.choice(options)  # GHOST

        renderer.update_actor("player", player.position, MOVE_INTERVAL, dt)
        renderer.update_actor("ghost0", ghost, GHOST_INTERVAL, dt)  # GHOST
        renderer.draw_frame(pellets.pacgums, pellets.super_pacgums)
        dt = canvas.present()
    canvas.close()


if __name__ == "__main__":
    main()