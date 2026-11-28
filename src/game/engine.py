from src.config.loader import GameConfig
from src.entities.pacgum import PACGUM, SUPER_PACGUM, Pellets
from src.entities.player import Player
from src.entities.ghosts import GhostMode, GhostState
from src.maze.adapter import MazeData, Position
from src.entities.ghosts import Ghost, Inky, Pinky, Blinky, Clyde
from src.game.cheat import CheatMode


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
        self.power_remaining = 0.0
        self.paused = False
        self.game_over = False
        self.cheats = CheatMode()

        self.MOVE_INTERVAL = 0.125
        self.POWER_DURATION = 6.0
        self.GHOST_RES_DELAY = 5.0
        self.SCATTER_DURATION = 3.0
        self.scatter_remaining = self.SCATTER_DURATION
        # we create the e once so we keep their data between steps
        self.player = Player(maze.player_spawn, config.lives)
        self.pellets = Pellets.from_maze(maze)
        self.level_complete = self.pellets.is_empty

        top_left, top_right, bottom_left, bottom_right = maze.ghost_spawns

        self.blinky = Blinky(top_right, top_right)
        self.pinky = Pinky(top_left, top_left)
        self.inky = Inky(bottom_right, bottom_right)
        self.clyde = Clyde(bottom_left, bottom_left)

        self.ghosts: list[Ghost] = [
            self.blinky,
            self.pinky,
            self.inky,
            self.clyde,
        ]
        # we need to associate each ghost with its previous cell so the rendere
        # can draw them from where they were to where they are now
        self.previous_player_position = self.player.position
        self.previous_ghost_positions = {}
        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position

        # Each ghost has it own remaining waiting time

        self.ghost_wait_remaining: dict[Ghost, float] = {}

        for ghost in self.ghosts:
            self.ghost_wait_remaining[ghost] = 0.0

    def request_direction(self, direction: str) -> None:
        """
        Give the player a requested direction for the next move.
        """
        self.player.set_direction(direction)

    def step(self) -> bool:
        """
        Move the player one step and collect a pellet if it exists in that cell
        """
        self.previous_player_position = self.player.position
        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position
        self.update_power_time()

        self.player.update(self.maze.grid)
        self.update_ghost_wait_timers()

        pellet = self.pellets.eat(self.player.position)

        if pellet == PACGUM:
            self.score += self.config.points_per_pacgum
        elif pellet == SUPER_PACGUM:
            self.score += self.config.points_per_super_pacgum
            self.start_power_effect()

        blinky_pos = self.blinky.position

        for ghost in self.ghosts:
            ghost.update(
                self.maze.grid,
                self.player.position,
                self.player.direction,
                blinky_pos,
            )
        if self.scatter_remaining > 0:
            self.scatter_remaining -= self.MOVE_INTERVAL
            if self.scatter_remaining <= 0:
                for ghost in self.ghosts:
                    ghost.set_mode(GhostMode.CHASE)
        lost_life = self.handle_collisions()
        if not lost_life and self.pellets.is_empty:
            self.level_complete = True
        return lost_life



    def update_ghost_wait_timers(self) -> None:
        """
        Advance each captured ghost's waiting timer
        """
        for ghost in self.ghosts:
            if ghost.state != GhostState.WAITING:
                continue

            self.ghost_wait_remaining[ghost] -= self.MOVE_INTERVAL

            if self.ghost_wait_remaining[ghost] <= 0:
                self.ghost_wait_remaining[ghost] = 0.0
                ghost.respawn()

                if self.power_remaining > 0:
                    ghost.make_frightened()

    def update(self, dt: float) -> None:
        """
        Advance game time and run movement
        """
        if self.paused or self.game_over or self.level_complete:
            return

        if self.cheats.take_skip_level():
            self.level_complete = True
            self.move_elapsed = 0.0
            return

        if dt <= 0:
            return

        # only use the time available before the level ends.

        elapsed = min(dt, self.time_remaining)
        self.time_remaining -= elapsed
        self.move_elapsed += elapsed

        # One update can contain enough time for several moves

        while self.move_elapsed >= self.MOVE_INTERVAL:
            self.move_elapsed -= self.MOVE_INTERVAL
            lost_life = self.step()

            if lost_life or self.level_complete:
                # start a fresh movement interval after the collision.
                self.move_elapsed = 0.0
                return

        if self.time_remaining == 0:
            self.handle_timeout()

    def handle_timeout(self) -> None:
        """
        Lose one life when the level timer runs out.
        """
        self.player.lose_life()
        self.move_elapsed = 0.0
        if self.player.lives == 0:
            self.game_over = True
        else:
            self.reset_after_death()
            self.time_remaining = float(self.config.level_max_time)

    def pause(self) -> None:
        """
        Pause movement and the level clock
        """
        self.paused = True

    def resume(self) -> None:
        """
        Continue from the saved game time
        """

        self.paused = False

    def get_movement_progress(self) -> float:
        return self.move_elapsed / self.MOVE_INTERVAL

    def start_power_effect(self):
        """
        Start or refresh the power effect
        """

        self.power_remaining = self.POWER_DURATION

        for ghost in self.ghosts:
            ghost.make_frightened()

    def update_power_time(self) -> None:
        """
        Advance the power timer by one movement interval
        """
        if self.power_remaining <= 0:
            return

        self.power_remaining -= self.MOVE_INTERVAL
        if self.power_remaining <= 0:
            self.power_remaining = 0.0
            for ghost in self.ghosts:
                ghost.end_frightened()

    def touch_player(self, ghost: Ghost) -> bool:
        """
        Check whether this ghost touchd the plater during the step
        """

        if self.player.position == ghost.position:
            return True

        player_entered_ghost_cell = (
            self.player.position == self.previous_ghost_positions[ghost]
        )

        ghost_entered_player_cell = (
            ghost.position == self.previous_player_position
        )

        return player_entered_ghost_cell and ghost_entered_player_cell

    def reset_after_death(self) -> None:
        """
        Reset player and effects after losing a heart
        """
        self.player.respawn()
        self.scatter_remaining = self.SCATTER_DURATION
        self.previous_player_position = self.player.position
        self.power_remaining = 0.0

        for ghost in self.ghosts:
            ghost.reset()
            self.ghost_wait_remaining[ghost] = 0.0
            self.previous_ghost_positions[ghost] = ghost.position

    def handle_collisions(self) -> bool:
        """
        Handle contact and report whether the player lost a life
        """

        for ghost in self.ghosts:
            if not self.touch_player(ghost):
                continue

            if ghost.state == GhostState.FRIGHTENED:
                ghost.get_eaten()
                self.score += self.config.points_per_ghost
                self.ghost_wait_remaining[ghost] = self.GHOST_RES_DELAY
                # capture sends ghost directly to spawn
                # make the drawing position change immediatly
                self.previous_ghost_positions[ghost] = ghost.position

            elif ghost.state == GhostState.NORMAL and not self.cheats.invincible:
                self.player.lose_life()

                if self.player.lives == 0:
                    self.game_over = True
                    # Stop the display at the final positions.
                    self.previous_player_position = self.player.position
                    for other_ghost in self.ghosts:
                        self.previous_ghost_positions[other_ghost] = other_ghost.position
                else:
                    self.reset_after_death()

                # one collision step can only remove one life
                return True
        return False

