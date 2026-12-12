"""Run one level and keep game rules separate from drawing."""
from src.config.loader import GameConfig
from src.entities.pacgum import PACGUM, SUPER_PACGUM, Pellets
from src.entities.player import Player
from src.entities.ghosts import (
    Ghost, GhostMode, GhostState, Inky, Pinky, Blinky, Clyde,
)
from src.maze.adapter import MazeData, Position
from src.game.cheat import CheatMode


# Combined contact radius in cells; sprites can touch before centers meet.
CONTACT_DISTANCE = 0.65
# Limit time between contact checks so actors do not pass through each other.
MAX_COLLISION_STEP = 1 / 128


def moving_position(
    start: Position, end: Position, progress: float
) -> tuple[float, float]:
    """
    Find the visible position between the start and destination cells.

    The stored position is already the destination. Using movement progress
    lets collisions follow the sprite instead of hitting the player early.
    """
    x = start[0] + (end[0] - start[0]) * progress
    y = start[1] + (end[1] - start[1]) * progress
    return x, y


class GameEngine:
    """Own the actors, timers and score for one level."""

    def __init__(self, config: GameConfig, maze: MazeData):
        """
        Set up a fresh level with separate player and ghost movement clocks.
        """
        self.config = config
        self.maze = maze
        self.score = 0
        # Ghost time is shared; the player clock allows independent starts.
        self.move_elapsed = 0.0
        self.player_move_elapsed = 0.0
        self.power_remaining = 0.0
        self.paused = False
        self.game_over = False
        self.cheats = CheatMode()

        self.MOVE_INTERVAL = 0.25
        self.GHOST_INTERVAL = 0.50
        self.ghost_move_interval = self.GHOST_INTERVAL
        self.POWER_DURATION = 6.0
        self.GHOST_RES_DELAY = 5.0
        # Keep the full duration for resets and count down a separate value.
        self.SCATTER_DURATION = 3.0
        self.scatter_remaining = self.SCATTER_DURATION
        self.player = Player(maze.player_spawn, config.lives)
        self.pellets = Pellets.from_maze(maze)
        self.level_complete = self.pellets.is_empty

        # Give larger mazes more time based on their starting pellet count.
        count = self.pellets.remaining
        self.time_limit = float(config.level_max_time)
        if count > 200:
            self.time_limit = round(self.time_limit * count / 200)
        self.time_remaining = self.time_limit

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
        self.previous_player_position = self.player.position
        self.previous_ghost_positions = {}
        self.ghost_wait_remaining: dict[Ghost, float] = {}

        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position
            self.ghost_wait_remaining[ghost] = 0.0

    def request_direction(self, direction: str) -> None:
        """
        Remember the requested turn and start moving if the player is stopped.

        A stopped player should not have to wait for the next ghost tick. While
        moving, the player keeps the turn queued until the next cell.
        """
        self.player.set_direction(direction)
        if self.paused or self.game_over or self.level_complete:
            return
        if self.previous_player_position == self.player.position:
            self.step_player()

    def step_player(self) -> None:
        """
        Save the start cell before choosing the next destination.

        The renderer needs both cells to draw the movement between them.
        """
        self.player_move_elapsed = 0.0
        self.previous_player_position = self.player.position
        self.player.update(self.maze.grid)

    def step_ghosts(self) -> None:
        """Save each start cell, then choose the next ghost destinations."""
        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position

        # Inky needs Blinky before this step, not a position changed mid-loop.
        blinky_pos = self.blinky.position

        for ghost in self.ghosts:
            ghost.update(
                self.maze.grid,
                self.player.position,
                self.player.direction,
                blinky_pos,
            )

    def update_ghost_timers(self, dt: float) -> None:
        """
        Count scatter and respawn time in seconds, not movement steps.

        Slower ghosts should not have to wait longer to respawn. Scatter ends
        once per start/reset; there is no repeating chase/scatter cycle.
        """
        if self.scatter_remaining > 0:
            self.scatter_remaining -= dt
            if self.scatter_remaining <= 0:
                for ghost in self.ghosts:
                    ghost.set_mode(GhostMode.CHASE)

        for ghost in self.ghosts:
            if ghost.state != GhostState.WAITING:
                continue

            self.ghost_wait_remaining[ghost] -= dt

            if self.ghost_wait_remaining[ghost] <= 0:
                self.ghost_wait_remaining[ghost] = 0.0
                ghost.respawn()

                # A returning ghost must respect power that is still active.
                if self.power_remaining > 0:
                    ghost.make_frightened()

    def update(self, dt: float) -> None:
        """
        Spend this frame's time in small pieces and check events along the way.

        Stop at arrivals, power expiry or timeout so their effects happen in
        order. Short collision checks also catch contact between cell centers.
        """
        if self.paused or self.game_over or self.level_complete:
            return

        if self.cheats.take_skip_level():
            self.level_complete = True
            return

        if dt <= 0:
            return

        if self.previous_player_position == self.player.position:
            self.step_player()

        # Split a long frame instead of skipping arrivals or contact checks.
        while dt > 0:
            elapsed = min(
                dt, MAX_COLLISION_STEP, self.time_remaining,
                self.ghost_move_interval - self.move_elapsed,
            )
            if self.power_remaining > 0:
                elapsed = min(elapsed, self.power_remaining)
            player_moving = (
                self.previous_player_position != self.player.position
            )
            if player_moving:
                elapsed = min(
                    elapsed, self.MOVE_INTERVAL - self.player_move_elapsed
                )

            self.move_elapsed += elapsed
            if player_moving:
                self.player_move_elapsed += elapsed
            self.time_remaining -= elapsed
            dt -= elapsed
            self.update_power_time(elapsed)
            self.update_ghost_timers(elapsed)

            # Collect first so a power pellet can protect us on this arrival.
            reached_cell = self.player_move_elapsed == self.MOVE_INTERVAL
            if reached_cell:
                self.collect_pellet()

            if self.handle_collisions():
                # Contact already cost a life; do not charge timeout again.
                if self.time_remaining == 0 and not self.game_over:
                    self.time_remaining = self.time_limit
                return

            if reached_cell and self.pellets.is_empty:
                self.level_complete = True
                return

            if self.time_remaining == 0:
                self.handle_timeout()
                return

            if reached_cell:
                self.step_player()
            if self.move_elapsed == self.ghost_move_interval:
                self.move_elapsed = 0.0
                self.step_ghosts()

    def collect_pellet(self) -> None:
        """
        Remove a pellet on arrival, when the sprite has reached its cell.

        Removing it when we choose the destination would make it vanish early.
        """
        pellet = self.pellets.eat(self.player.position)
        if pellet == PACGUM:
            self.score += self.config.points_per_pacgum
        elif pellet == SUPER_PACGUM:
            self.score += self.config.points_per_super_pacgum
            self.start_power_effect()

    def handle_timeout(self) -> None:
        """Lose one life and give surviving players a fresh level timer."""
        self.lose_life()
        if not self.game_over:
            self.time_remaining = self.time_limit

    def lose_life(self) -> None:
        """
        Use the same death rule for ghost contact and timeout.

        Only reset the actors if a life remains; otherwise end the game.
        """
        self.player.lose_life()
        if self.player.lives == 0:
            self.game_over = True
        else:
            self.reset_after_death()

    def pause(self) -> None:
        """Make update return early so movement and game timers stay frozen."""
        self.paused = True

    def resume(self) -> None:
        """Allow updates again without resetting any game timers."""

        self.paused = False

    def get_movement_progress(self) -> float:
        """Return ghost movement progress: 0 at the start, 1 at arrival."""
        return self.move_elapsed / self.ghost_move_interval

    def set_ghost_move_interval(self, interval: float) -> None:
        """
        Keep the same visible progress when changing ghost speed.

        For example, halfway through a move must stay halfway after slowing
        down. Rescale elapsed time to match the new interval.
        """
        progress = self.get_movement_progress()
        self.ghost_move_interval = interval
        self.move_elapsed = progress * interval

    def get_player_movement_progress(self) -> float:
        """Use the player clock so slowing ghosts does not slow Pac-Man."""
        return self.player_move_elapsed / self.MOVE_INTERVAL

    def start_power_effect(self) -> None:
        """
        Refresh the power timer and give ghosts twice as long per move.

        Longer smooth moves give half speed without skipping movement steps.
        Waiting ghosts ignore make_frightened until they respawn.
        """

        self.power_remaining = self.POWER_DURATION
        self.set_ghost_move_interval(self.GHOST_INTERVAL * 2)

        for ghost in self.ghosts:
            ghost.make_frightened()

    def update_power_time(self, dt: float) -> None:
        """End frightened state and restore ghost speed when power runs out."""
        if self.power_remaining <= 0:
            return

        self.power_remaining -= dt
        if self.power_remaining <= 0:
            self.power_remaining = 0.0
            self.set_ghost_move_interval(self.GHOST_INTERVAL)
            for ghost in self.ghosts:
                ghost.end_frightened()

    def reset_after_death(self) -> None:
        """
        Reset all actors and effects, but keep the score and remaining pellets.

        Match previous positions to spawn positions so the renderer does not
        animate a trip across the maze after the reset.
        """
        self.player.respawn()
        self.move_elapsed = 0.0
        self.player_move_elapsed = 0.0
        self.ghost_move_interval = self.GHOST_INTERVAL
        self.scatter_remaining = self.SCATTER_DURATION
        self.previous_player_position = self.player.position
        self.power_remaining = 0.0

        for ghost in self.ghosts:
            ghost.reset()
            self.ghost_wait_remaining[ghost] = 0.0
            self.previous_ghost_positions[ghost] = ghost.position

    def handle_collisions(self) -> bool:
        """
        Check visible contact and return True if the player loses a life.

        Use each actor's own progress because their speeds can differ. A True
        result tells update to stop, preventing more life losses in this frame.
        """

        player_center = moving_position(
            self.previous_player_position, self.player.position,
            self.get_player_movement_progress(),
        )
        for ghost in self.ghosts:
            if ghost.state not in (GhostState.NORMAL, GhostState.FRIGHTENED):
                continue
            ghost_center = moving_position(
                self.previous_ghost_positions[ghost], ghost.position,
                self.get_movement_progress(),
            )
            difference_x = player_center[0] - ghost_center[0]
            difference_y = player_center[1] - ghost_center[1]
            # Squared distance gives circular contact without a square root.
            distance = difference_x**2 + difference_y**2
            if distance > CONTACT_DISTANCE**2:
                continue

            if ghost.state == GhostState.FRIGHTENED:
                ghost.get_eaten()
                self.score += self.config.points_per_ghost
                self.ghost_wait_remaining[ghost] = self.GHOST_RES_DELAY

                # Teleport the drawing too, rather than sliding back to spawn.
                self.previous_ghost_positions[ghost] = ghost.position

            elif (
                ghost.state == GhostState.NORMAL and not self.cheats.invincible
            ):
                self.lose_life()
                return True
        return False
