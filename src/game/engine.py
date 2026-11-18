from src.config.loader import GameConfig
from src.entities.pacgum import PACGUM, SUPER_PACGUM, Pellets
from src.entities.player import Player
from src.maze.adapter import MazeData
from src.entities.ghosts import Ghost, Inky, Pinky, Blinky, Clyde


MOVE_INTERVAL = 0.125
POWER_DURATION = 6.0


class GameEngine:
    """
    Manage the player, pellets, and score for one level.
    """

    def __init__(self, config: GameConfig, maze: MazeData):
        self.config = config
        self.maze = maze
        self.score = 0
        self.time_remaining = float(config.level_max_time)
        self.move_elapsed = 0.0
        self.paused = False

        # we create these once so we keep their data between steps
        self.player = Player(maze.player_spawn, config.lives)
        self.pellets = Pellets.from_maze(maze)

        top_left, top_right, bottom_left, bottom_right = maze.ghost_spawns

        self.blinky = Blinky(top_right, top_right)
        self.pinky = Pinky(top_left, top_left),
        self.inky = Inky(bottom_right, bottom_right),
        self.clyde = Clyde(bottom_left, bottom_left)

        self.ghosts: list[Ghost] = [
            self.blinky,
            self.pinky,
            self.inky,
            self.clyde,
        ]

    def request_direction(self, direction: str) -> None:
        """
        Give the player a requested direction for the next move.
        """
        self.player.set_direction(direction)

    def step(self) -> None:
        """
        Move the player one step and collect a pellet if it exists in that cell
        """
        #

        self.player.update(self.maze.grid)

        pellet = self.pellets.eat(self.player.position)

        if pellet == PACGUM:
            self.score += self.config.points_per_pacgum
        elif pellet == SUPER_PACGUM:
            self.score += self.config.points_per_super_pacgum

        blinky_pos = self.blinky.position

        for ghost in self.ghosts:
            ghost.update(
                self.maze.grid,
                self.player.position,
                self.player.direction,
                blinky_pos,
            )

    def update(self, dt: float) -> None:
        """
        Advance the game by dt seconds
        """

        if self.paused or dt <= 0 or self.time_remaining <= 0:
            return

        # only use the time available before the level ends.

        elapsed = min(dt, self.time_remaining)
        self.time_remaining -= elapsed
        self.move_elapsed += elapsed

        # One update can contain enough time for several moves

        while self.move_elapsed >= MOVE_INTERVAL:
            self.move_elapsed -= MOVE_INTERVAL
            self.step()

    def pause(self) -> None:
        """
        Pause movement and the level clock
        """
        self.pause = True

    def resume(self) -> None:
        """
        Continue from the saved game time
        """

        self.pause = False
