from src.config.loader import GameConfig
from src.entities.pacgum import PACGUM, SUPER_PACGUM, Pellets
from src.entities.player import Player
from src.entities.ghosts import Ghost, GhostMode, GhostState, Inky, Pinky, Blinky, Clyde
from src.maze.adapter import MazeData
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
        self.player_move_elapsed = 0.0
        self.power_remaining = 0.0
        self.paused = False
        self.game_over = False
        self.cheats = CheatMode()

        self.MOVE_INTERVAL = 0.25
        self.ghost_move_interval = self.MOVE_INTERVAL
        self.POWER_DURATION = 6.0
        self.GHOST_RES_DELAY = 5.0
        self.SCATTER_DURATION = 3.0
        self.scatter_remaining = self.SCATTER_DURATION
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
        self.previous_player_position = self.player.position
        self.previous_ghost_positions = {}
        self.ghost_wait_remaining: dict[Ghost, float] = {}

        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position
            self.ghost_wait_remaining[ghost] = 0.0

    def request_direction(self, direction: str) -> None:
        """
        Buffer a turn, or start immediately when the player is stopped.
        """
        self.player.set_direction(direction)
        if self.paused or self.game_over or self.level_complete:
            return
        if self.previous_player_position == self.player.position:
            self.step_player()

    def step_player(self) -> None:
        """Start the next player move, if the path is open."""
        self.player_move_elapsed = 0.0
        self.previous_player_position = self.player.position
        self.player.update(self.maze.grid)

    def step_ghosts(self) -> None:
        """Prepare the ghosts' next movement segment."""
        for ghost in self.ghosts:
            self.previous_ghost_positions[ghost] = ghost.position

        blinky_pos = self.blinky.position

        for ghost in self.ghosts:
            ghost.update(
                self.maze.grid,
                self.player.position,
                self.player.direction,
                blinky_pos,
            )
    def update_ghost_timers(self, dt: float) -> None:
        """Keep waiting and scatter durations independent of movement speed."""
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
            return

        if dt <= 0:
            return

        if self.previous_player_position == self.player.position:
            self.step_player()

        while dt > 0:
            elapsed = min(
                dt, self.ghost_move_interval - self.move_elapsed, self.time_remaining
            )
            if self.power_remaining > 0:
                elapsed = min(elapsed, self.power_remaining)
            player_moving = self.previous_player_position != self.player.position
            if player_moving:
                elapsed = min(elapsed, self.MOVE_INTERVAL - self.player_move_elapsed)

            contacts = []
            for ghost in self.ghosts:
                if ghost.state not in (GhostState.NORMAL, GhostState.FRIGHTENED):
                    continue
                contact_in = self.time_to_contact(ghost)
                if contact_in is not None and 0 < contact_in <= elapsed:
                    if contact_in < elapsed:
                        contacts = []
                    elapsed = contact_in
                    contacts.append(ghost)

            self.move_elapsed += elapsed
            if player_moving:
                self.player_move_elapsed += elapsed
            self.time_remaining -= elapsed
            dt -= elapsed
            self.update_power_time(elapsed)
            self.update_ghost_timers(elapsed)

            reached_cell = self.player_move_elapsed == self.MOVE_INTERVAL
            if reached_cell:
                self.collect_pellet()

            if self.handle_collisions(contacts):
                if self.time_remaining == 0 and not self.game_over:
                    self.time_remaining = float(self.config.level_max_time)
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
        """Collect the pellet when Pac-Man reaches its cell."""
        pellet = self.pellets.eat(self.player.position)
        if pellet == PACGUM:
            self.score += self.config.points_per_pacgum
        elif pellet == SUPER_PACGUM:
            self.score += self.config.points_per_super_pacgum
            self.start_power_effect()

    def handle_timeout(self) -> None:
        """
        Lose one life when the level timer runs out.
        """
        self.lose_life()
        if not self.game_over:
            self.time_remaining = float(self.config.level_max_time)

    def lose_life(self) -> None:
        """Lose a life and reset the characters or end the game."""
        self.player.lose_life()
        if self.player.lives == 0:
            self.game_over = True
        else:
            self.reset_after_death()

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
        return self.move_elapsed / self.ghost_move_interval

    def set_ghost_move_interval(self, interval: float) -> None:
        """Change speed without changing the ghosts' displayed positions."""
        progress = self.get_movement_progress()
        self.ghost_move_interval = interval
        self.move_elapsed = progress * interval

    def get_player_movement_progress(self) -> float:
        return self.player_move_elapsed / self.MOVE_INTERVAL

    def start_power_effect(self) -> None:
        """
        Start or refresh the power effect
        """

        self.power_remaining = self.POWER_DURATION
        self.set_ghost_move_interval(self.MOVE_INTERVAL * 2)

        for ghost in self.ghosts:
            ghost.make_frightened()

    def update_power_time(self, dt: float) -> None:
        """
        Advance the power timer by elapsed gameplay time.
        """
        if self.power_remaining <= 0:
            return

        self.power_remaining -= dt
        if self.power_remaining <= 0:
            self.power_remaining = 0.0
            self.set_ghost_move_interval(self.MOVE_INTERVAL)
            for ghost in self.ghosts:
                ghost.end_frightened()

    def exchanged_cells(self, ghost: Ghost) -> bool:
        return (
            self.previous_player_position != self.player.position
            and self.player.position == self.previous_ghost_positions[ghost]
            and ghost.position == self.previous_player_position
        )

    def time_to_contact(self, ghost: Ghost) -> float | None:
        player_progress = self.get_player_movement_progress()
        ghost_progress = self.get_movement_progress()
        player_speed = 1 / self.MOVE_INTERVAL
        ghost_speed = 1 / self.ghost_move_interval

        if self.exchanged_cells(ghost):
            return (1 - player_progress - ghost_progress) / (player_speed + ghost_speed)

        if (
            self.previous_player_position != self.player.position
            and self.previous_player_position == self.previous_ghost_positions[ghost]
            and self.player.position == ghost.position
            and player_speed > ghost_speed
        ):
            return (ghost_progress - player_progress) / (player_speed - ghost_speed)
        return None

    def touch_player(self, ghost: Ghost) -> bool:
        """Check contact using each character's own movement time."""
        player_cell = None
        if (
            self.previous_player_position == self.player.position
            or self.player_move_elapsed == self.MOVE_INTERVAL
        ):
            player_cell = self.player.position
        elif self.player_move_elapsed == 0:
            player_cell = self.previous_player_position

        ghost_cell = None
        if (
            self.previous_ghost_positions[ghost] == ghost.position
            or self.move_elapsed == self.ghost_move_interval
        ):
            ghost_cell = ghost.position
        elif self.move_elapsed == 0:
            ghost_cell = self.previous_ghost_positions[ghost]

        if player_cell is not None and player_cell == ghost_cell:
            return True
        return (
            self.exchanged_cells(ghost)
            and self.get_player_movement_progress() + self.get_movement_progress() >= 1
        )

    def reset_after_death(self) -> None:
        """
        Reset player and effects after losing a heart
        """
        self.player.respawn()
        self.move_elapsed = 0.0
        self.player_move_elapsed = 0.0
        self.ghost_move_interval = self.MOVE_INTERVAL
        self.scatter_remaining = self.SCATTER_DURATION
        self.previous_player_position = self.player.position
        self.power_remaining = 0.0

        for ghost in self.ghosts:
            ghost.reset()
            self.ghost_wait_remaining[ghost] = 0.0
            self.previous_ghost_positions[ghost] = ghost.position

    def handle_collisions(self, contacts: list[Ghost]) -> bool:
        """
        Handle contact and report whether the player lost a life
        """

        for ghost in self.ghosts:
            if ghost not in contacts and not self.touch_player(ghost):
                continue

            if ghost.state == GhostState.FRIGHTENED:
                ghost.get_eaten()
                self.score += self.config.points_per_ghost
                self.ghost_wait_remaining[ghost] = self.GHOST_RES_DELAY
                # Teleport the drawing position too.
                self.previous_ghost_positions[ghost] = ghost.position

            elif ghost.state == GhostState.NORMAL and not self.cheats.invincible:
                self.lose_life()
                return True
        return False
