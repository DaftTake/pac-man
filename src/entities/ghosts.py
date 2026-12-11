"""Share ghost movement rules while giving each ghost its own chase target."""
from enum import Enum, auto
from src.maze.navigation import can_move, step


# A position is an (x, y) pair; this name is only a type hint.
Position = tuple[int, int]


# Keep equal-distance choices predictable: the first direction wins.
TURN_ORDER = ("up", "left", "down", "right")


# Find the backward direction for dead ends and requested reversals.
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

# Convert a direction into a one-cell offset for target prediction.
DIRECTION_OFFSET = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0)
}


class GhostMode(Enum):
    """Choose the normal target: pursue the player or head toward a corner."""

    CHASE = auto()
    SCATTER = auto()


class GhostState(Enum):
    """
    Track whether a ghost can move, harm the player or be eaten.

    State is separate from mode so frightened movement can temporarily replace
    chase or scatter without forgetting the normal target rule.
    """

    NORMAL = auto()
    FRIGHTENED = auto()
    EATEN = auto()
    WAITING = auto()


class Ghost:
    """
    Share movement and state changes; subclasses only choose chase targets.
    """

    def __init__(self, spawn: Position, scatter_target: Position) -> None:
        """
        Remember spawn separately from position so movement cannot erase it.
        """
        self.spawn = spawn
        self.position = spawn

        self.scatter_target = scatter_target
        self._reverse_pending = False

        # Begin at the corner target to give the player an opening break.
        self.mode = GhostMode.SCATTER
        self.state = GhostState.NORMAL

        # None means no previous move, so there is nothing to reverse yet.
        self.direction: str | None = None

    def set_mode(self, mode: GhostMode) -> None:
        """
        Change the target rule and request one reversal on the next move.

        Setting the same mode again should not cause another reversal.
        """
        if mode == self.mode:
            return
        self.mode = mode

        self._reverse_pending = True

    def get_eaten(self) -> None:
        """
        Send an edible ghost straight to spawn and leave it waiting.

        The engine owns the delay and scoring; this method changes the actor.
        """
        if self.state != GhostState.FRIGHTENED:
            return

        self.position = self.spawn
        self.direction = None
        self._reverse_pending = False
        self.state = GhostState.WAITING

    def respawn(self) -> None:
        """
        Reactivate a waiting ghost when the engine says its delay has ended.
        """
        if self.state == GhostState.WAITING:
            self.state = GhostState.NORMAL

    def make_frightened(self) -> None:
        """
        Make an active ghost edible and request a turn away.

        Waiting or eaten ghosts must stay inactive until their respawn.
        """
        if self.state in (GhostState.EATEN, GhostState.WAITING):
            return

        self.state = GhostState.FRIGHTENED

        self._reverse_pending = True

    def end_frightened(self) -> None:
        """
        Restore normal state without changing the current chase/scatter mode.
        """
        if self.state == GhostState.FRIGHTENED:
            self.state = GhostState.NORMAL

    @property
    def is_dangerous(self) -> bool:
        """Only a normal ghost can cost the player a life."""
        return self.state == GhostState.NORMAL

    @property
    def is_edible(self) -> bool:
        """Only a frightened ghost can be captured for points."""
        return self.state == GhostState.FRIGHTENED

    def reset(self) -> None:
        """
        Start fresh at spawn, including scatter mode and no remembered turn.
        """
        self.position = self.spawn
        self.direction = None
        self._reverse_pending = False
        self.mode = GhostMode.SCATTER
        self.state = GhostState.NORMAL

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        """
        Let each subclass supply its chase target.

        Fail here if a new ghost forgets to define its own targeting rule.
        """
        raise NotImplementedError("Each ghost must define its chase target.")

    def get_legal_directions(self, grid: list[list[int]]) -> list[str]:
        """
        Check walls, then avoid turning back unless it is the only way out.

        This keeps ghosts moving forward while still letting them leave dead
        ends. The returned order also decides ties when comparing targets.
        """

        legal = []

        for direction in TURN_ORDER:
            if can_move(grid, self.position, direction):
                legal.append(direction)

        if self.direction is None:
            return legal

        without_reverse = []
        reverse = OPPOSITE[self.direction]

        for direction in legal:
            if direction != reverse:
                without_reverse.append(direction)

        # Prefer forward choices; otherwise keep the dead-end escape route.
        if without_reverse:
            return without_reverse

        return legal

    def choose_direction(
            self, grid: list[list[int]], target: Position
            ) -> str | None:
        """
        Choose the legal next cell with the smallest squared target distance.

        This compares immediate choices, not complete paths through the maze. A
        target may lie outside the maze; only the actual move must be legal.
        """

        legal = self.get_legal_directions(grid)

        best_direction = None
        best_distance = None

        for direction in legal:
            next_position = step(grid, self.position, direction)

            difference_x = next_position[0] - target[0]
            difference_y = next_position[1] - target[1]

            # Squaring keeps the same distance ranking without a square root.
            distance = difference_x**2 + difference_y**2

            # Strict comparison keeps the first direction when distances tie.
            if best_distance is None or distance < best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def choose_flee_direction(
        self, grid: list[list[int]], player_pos: Position
    ) -> str | None:
        """
        Choose the legal next cell farthest from the player.

        Frightened ghosts run away from Pac-Man rather than toward a corner.
        The usual wall and no-reversal rules still apply.
        """
        legal = self.get_legal_directions(grid)

        best_direction: str | None = None
        best_distance: int | None = None

        for direction in legal:
            next_position = step(grid, self.position, direction)
            difference_x = next_position[0] - player_pos[0]
            difference_y = next_position[1] - player_pos[1]

            distance = difference_x**2 + difference_y**2

            # For fleeing, a larger distance is the better choice.
            if best_distance is None or distance > best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def take_forced_reverse(self, grid: list[list[int]]) -> bool:
        """
        Try the requested reversal once and report whether it moved the ghost.

        This is the exception to the normal no-reversal rule, but it still
        cannot move through a wall.
        """
        # Each request is consumed once, even if reversal is blocked.
        if not self._reverse_pending:
            return False

        self._reverse_pending = False

        if self.direction is None:
            return False

        reverse = OPPOSITE[self.direction]

        if not can_move(grid, self.position, reverse):
            return False

        self.direction = reverse
        self.position = step(grid, self.position, reverse)

        return True

    def update(
        self,
        grid: list[list[int]],
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> None:
        """
        Choose and apply one cell move; the engine decides when to call this.

        Waiting ghosts do nothing. A forced reversal takes priority, then
        frightened movement, then the current scatter or chase target.
        """
        if self.state in (GhostState.EATEN, GhostState.WAITING):
            return

        # Reversing already moves one cell; do not move a second time.
        if self.take_forced_reverse(grid):
            return

        if self.state == GhostState.FRIGHTENED:
            direction = self.choose_flee_direction(grid, player_pos)
        else:
            if self.mode == GhostMode.SCATTER:
                target = self.scatter_target
            else:
                # The subclass supplies its target; movement stays shared.
                target = self.choose_target(
                    player_pos, player_direction, blinky_pos
                )
            direction = self.choose_direction(grid, target)

        if direction is None:
            return

        self.direction = direction
        self.position = step(grid, self.position, direction)


class Blinky(Ghost):
    """Chase the player directly by targeting the current player cell."""

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        """Use the player cell without adding any prediction."""
        return player_pos


class Pinky(Ghost):
    """Aim four cells ahead to approach where the player is heading."""

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        """
        Project the player direction four cells ahead, or use the current cell.
        """
        if player_direction is None:
            return player_pos

        player_x, player_y = player_pos
        offset_x, offset_y = DIRECTION_OFFSET[player_direction]

        target_x = player_x + (4 * offset_x)
        target_y = player_y + (4 * offset_y)

        return target_x, target_y


class Inky(Ghost):
    """Use both the player and Blinky to vary the chase target."""

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        """
        Aim two cells ahead of the player, then extend away from Blinky.

        Adding the Blinky-to-ahead offset again doubles that vector. Blinky's
        position therefore changes the target even if Pac-Man stays still.
        """
        # Missing Blinky would silently change Inky into a different AI.
        if blinky_pos is None:
            raise ValueError("Inky needs Blinky's position during chase")

        ahead_x, ahead_y = player_pos

        if player_direction is not None:
            step_x, step_y = DIRECTION_OFFSET[player_direction]
            ahead_x += 2 * step_x
            ahead_y += 2 * step_y

        blinky_x, blinky_y = blinky_pos
        offset_x = ahead_x - blinky_x
        offset_y = ahead_y - blinky_y

        return ahead_x + offset_x, ahead_y + offset_y


class Clyde(Ghost):
    """Chase from far away and head toward the corner when close."""

    def choose_target(
        self,
        player_pos: Position,
        play_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        """Chase at eight cells or more; use the scatter target when closer."""
        difference_x = self.position[0] - player_pos[0]
        difference_y = self.position[1] - player_pos[1]
        distance = difference_x**2 + difference_y**2

        # Distance is squared, so compare with 8 squared, which is 64.
        if distance >= 64:
            return player_pos

        return self.scatter_target
