from enum import Enum, auto
from src.maze.navigation import can_move, step

# a position contains two coordinates xandy
# this is a type hint explaining the data it does not contain a position
Position = tuple[int, int]


# a ghost must choose a direction when it reaches a junction
# # (i.e: which direction to choose when reaching a turn)
# we use this order to make the turning of the ghost predictable
# if two directions are equally close to the target,
# the target that appears in this list wins

TURN_ORDER = ("up", "left", "down", "right")

# A ghost cannot turn around and go back from the way it came,
# this table helps us find the reverse of the current direction
# example : if ghost moves "up", OPPOSITE["up"] gives us "down"


OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

DIRECTION_OFFSET = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0)
}


class GhostMode(Enum):
    """
    The normal movement modes
    """
    # we use enum because only these two modes are valud and also
    # helps with spelling mistakes
    CHASE = auto()
    SCATTER = auto()


class GhostState(Enum):
    """
    List the possible conditions of one ghost.
    """

    NORMAL = auto()
    FRIGHTENED = auto()
    EATEN = auto()
    WAITING = auto()


class Ghost:
    """
    Store the data and movement methods shared by all ghosts.
    """

    def __init__(self, spawn: Position, scatter_target: Position) -> None:
        # save the ghosts starting location
        # when ghost moves and position changes, and spawn helps up reset back
        # (using reset())
        self.spawn = spawn
        self.position = spawn

        # this is the corner that ghost escapes to in scatter mode
        self.scatter_target = scatter_target
        self._reverse_pending = False

        self._skip_frightened_move = False

        self.mode = GhostMode.SCATTER
        self.state = GhostState.NORMAL
        # To prevent immediate reversal we need last direction | None means
        # Ghost hasn't moved yet
        self.direction: str | None = None

    def set_mode(self, mode: GhostMode) -> None:
        """
        Change the mode and request one reverse moment.
        """
        if mode == self.mode:
            return
        self.mode = mode

        self._reverse_pending = True

    def get_eaten(self) -> None:
        """
        Return a frightened ghost to spawn and make it wait
        """
        if self.state != GhostState.FRIGHTENED:
            return

        self.position = self.spawn
        self.direction = None
        self._reverse_pending = False
        self.state = GhostState.WAITING

    def respawn(self) -> None:
        """
        Make a waiting ghost active again
        """
        if self.state == GhostState.WAITING:
            self.state = GhostState.NORMAL

    def make_frightened(self) -> None:
        """
        Make an active ghost frightened
        """
        if self.state in (GhostState.EATEN, GhostState.WAITING):
            return

        if self.state != GhostState.FRIGHTENED:
            self._skip_frightened_move = False
        self.state = GhostState.FRIGHTENED

        self._reverse_pending = True

    def end_frightened(self) -> None:
        """
        Return a frightened ghost its normal state.
        """
        if self.state == GhostState.FRIGHTENED:
            self.state = GhostState.NORMAL

    @property
    def is_dangerous(self) -> bool:
        """
        Return True when this ghost can harm the player.
        """
        return self.state == GhostState.NORMAL

    @property
    def is_edible(self) -> bool:
        """
        Return True when the player can eat this ghost
        """
        return self.state == GhostState.FRIGHTENED

    def reset(self) -> None:
        """Return the ghost to its starting position"""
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
        Return a chase target
        Each child class must provide its own target rule
        """
        raise NotImplementedError("Each ghost must define its chase target.")

    def get_legal_directions(self, grid: list[list[int]]) -> list[str]:
        """
        Find permitted moves from the current position
        """
        # check walls before comparing distances.
        # a nearby target does not make a wall passable
        legal = []
        # This loop checks four directions around one cell. It does not loop
        # through the entire grid.
        for direction in TURN_ORDER:
            if can_move(grid, self.position, direction):
                legal.append(direction)

        # before the first move, there is no direction to reverse to so
        if self.direction is None:
            return legal

        # now we create a list that contains all legal movements without the
        # reverse of the current direction
        without_reverse = []
        reverse = OPPOSITE[self.direction]

        for direction in legal:
            if direction != reverse:
                without_reverse.append(direction)

        # if this lists exists then it should be returned if atleast one is
        # available
        if without_reverse:
            return without_reverse

        # if only a reverse direction is legal then it should be allowed,
        # so the ghost doesn't get stuck on a dead end
        return legal

    # method needs the maze to check movement and a target to comprase against,
    # it already has the ghost position through self.position
    def choose_direction(
            self, grid: list[list[int]], target: Position
            ) -> str | None:
        """
        Choose the permitted next cell closest to the target
        """
        # we must check walls and the reversal rule before comparing distances
        legal = self.get_legal_directions(grid)

        # we check the candidates one a time so we keep track of the current
        # best direction and its distance
        best_direction = None
        best_distance = None

        for direction in legal:
            # inspect a possible next position
            next_position = step(grid, self.position, direction)
            # for each direction step returns the next cell and we store it in
            # a local variable
            # and we calculate how close the candidate is to the target

            difference_x = next_position[0] - target[0]
            difference_y = next_position[1] - target[1]

            distance = difference_x**2 + difference_y**2

            if best_distance is None or distance < best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def choose_flee_direction(
        self, grid: list[list[int]], player_pos: Position
    ) -> str | None:
        """
        Select the legal next cell farthest from the player.
        """
        legal = self.get_legal_directions(grid)

        best_direction: str | None = None
        best_distance: int | None = None

        for direction in legal:
            next_position = step(grid, self.position, direction)
            difference_x = next_position[0] - player_pos[0]
            difference_y = next_position[1] - player_pos[1]

            distance = difference_x**2 + difference_y**2

            # for fleeing a larger distance is better
            if best_distance is None or distance > best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def take_forced_reverse(self, grid: list[list[int]]) -> bool:
        """
        Perform the requested reversal.
        Return True if the ghost moved.
        """
        if not self._reverse_pending:
            return False

        # consume the request so it happens only once.
        self._reverse_pending = False

        # before the first movement there is no direction to reverse
        if self.direction is None:
            return False

        reverse = OPPOSITE[self.direction]

        # check the movement before applying it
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
        Select a target, select a direction, and move one cell
        """
        if self.state in (GhostState.EATEN, GhostState.WAITING):
            return
        if self.state == GhostState.FRIGHTENED:
            if self._skip_frightened_move:
                self._skip_frightened_move = False
                return
            self._skip_frightened_move = True

        # a forced reversal uses this complete movement update
        if self.take_forced_reverse(grid):
            return

        if self.state == GhostState.FRIGHTENED:
            direction = self.choose_flee_direction(grid, player_pos)
        else:
            if self.mode == GhostMode.SCATTER:
                target = self.scatter_target
            else:
                # ask the ghost object for its target
                # For example, Blinky, this calls Blinky.choose_target()
                target = self.choose_target(player_pos, player_direction, blinky_pos)
            direction = self.choose_direction(grid, target)

        if direction is None:
            return

        # Only now do we change the movement data.
        self.direction = direction
        self.position = step(grid, self.position, direction)


class Blinky(Ghost):
    """
    (RED) Chase the player's current cell
    """

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        # blinky wants to reach the player, we rreturn the player current cell
        # as the target
        return player_pos


class Pinky(Ghost):
    """
    Aim four cells ahead of the player during chase.
    """

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        # before the player picks a direction aim at the current cell
        if player_direction is None:
            return player_pos

        player_x, player_y = player_pos
        offset_x, offset_y = DIRECTION_OFFSET[player_direction]

        target_x = player_x + (4 * offset_x)
        target_y = player_y + (4 * offset_y)

        return target_x, target_y


class Inky(Ghost):
    """
    Use Blinky's position and the player's direction to aim
    """

    def choose_target(
        self,
        player_pos: Position,
        player_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        # Inky needs blinky's position to calculate the offset
        if blinky_pos is None:
            raise ValueError("Inky needs Blinky's position during chase")

        # with no player direction use the player's current cell as the point
        # ahead
        ahead_x, ahead_y = player_pos

        if player_direction is not None:
            step_x, step_y = DIRECTION_OFFSET[player_direction]
            ahead_x += 2 * step_x
            ahead_y += 2 * step_y
        # Find the offset from the Blinky to the point ahead
        blinky_x, blinky_y = blinky_pos
        offset_x = ahead_x - blinky_x
        offset_y = ahead_y - blinky_y

        return ahead_x + offset_x, ahead_y + offset_y


class Clyde(Ghost):
    """
    Chase pac-man from a distance and aim for the corner up close.
    """

    def choose_target(
        self,
        player_pos: Position,
        play_direction: str | None = None,
        blinky_pos: Position | None = None,
    ) -> Position:
        # Measure from Clyde's current cell to Pacman's current cell
        difference_x = self.position[0] - player_pos[0]
        difference_y = self.position[1] - player_pos[1]
        distance = difference_x**2 + difference_y**2

        # compared distance and see if they exceed 8 cells away from player
        if distance >= 64:
            return player_pos

        return self.scatter_target
