from src.maze.navigation import can_move, step

# a position contains two coordinates xandy
# this is a type hint explaining the data it does not contain a position
Position = tuple[int, int]


# a ghost must choose a direction when it reaches a junction (i.e: which direction to choose when reaching a turn)
# we use this order to make the turning of the ghost predictable
# if two directions are equally close to the target, the target that appears in this list wins

TURN_ORDER = ("up", "left", "down", "right")

#A ghost cannot turn around and go back from the way it came, this table helps us find the reverse of the current direction
# example : if ghost moves "up", OPPOSITE["up"] gives us "down"


OPPOSITE = {
    "up": "down",
    "down": "up",
    "left": "right",
    "right": "left"
}

class Ghost:
    """
    Store the data and movement methods shared by all ghosts.
    """

    def __init__(self, spawn: Position) -> None:
        # save the ghosts starting location
        # when ghost moves and position changes, and spawn helps up reset back (using reset())
        self.spawn = spawn
        self.position = spawn

        # To prevent immediate reversal we need last direction | None means Ghost hasn't moved yet
        self.direction: str | None = None

    def reset(self) -> None:
        """Return the ghost to its starting position"""
        self.position = self.spawn
        self.direction = None

    def choose_target(self, player_pos: Position) -> Position:
        """
        Return a chase target
        Each child class must provide its own target rule
        """
        raise NotImplementedError(
            "Each ghost must define its chase target."
        )

    def get_legal_directions(self, grid: list[list[int]]) -> list[str]:
        """
        Find permitted moves from the current position
        """
        # check walls before comparing distances.
        # a nearby target does not make a wall passable
        legal = []
        # This loop checks four directions around one cell. It does not loop through the entire grid.
        for direction in TURN_ORDER:
            if can_move(grid, self.position, direction):
                legal.append(direction)

        # before the first move, there is no direction to reverse to so
        if self.direction is None:
            return legal

        # now we create a list that contains all legal movements without the reverse of the current direction
        without_reverse = []
        reverse = OPPOSITE[self.direction]

        for direction in legal:
            if direction != reverse:
                without_reverse.append(direction)

        # if this lists exists then it should be returned if atleast one is available
        if without_reverse:
            return without_reverse

        # if only a reverse direction is legal then it should be allowed, so the ghost doesn't get stuck on a dead end
        return legal
# method needs the maze to check movement and a target to comprase against, it already has the ghost position through self.position
    def choose_direction(self, grid: list[list[int]], target: Position) -> str | None:
        """
        Choose the permitted next cell closest to the target
        """
        # we must check walls and the reversal rule before comparing distances 
        legal = self.get_legal_directions(grid)

        # we check the candidates one a time so we keep track of the current best direction and its distance
        best_direction = None
        best_distance = None

        for direction in legal:
            # inspect a possible next position
            next_position = step(grid, self.position, direction)
            # for each direction step returns the next cell and we store it in a local variable
            # and we calculate how close the candidate is to the target

            difference_x = next_position[0] - target[0]
            difference_y = next_position[1] - target[1]

            distance = difference_x ** 2 + difference_y ** 2

            if best_distance is None or distance < best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def update(self, grid: list[list[int]], player_pos: Position) -> None:
        """
        Select a target, select a direction, and move one cell
        """

        # ask the ghost object for its target
        # For example, Blinky, this calls Blinky.choose_target()
        target = self.choose_target(player_pos)

        direction = self.choose_direction(grid, target)

        if  direction is None:
            return

        # Only now do we change the movement data.
        self.direction = direction
        self.position = step(grid, self.position, direction)

class Blinky(Ghost):
    """
    (RED) Chase the player's current cell
    """
    def choose_target(self, player_pos: Position) -> Position:
        # blinky wants to reach the plater, we rreturn the player current cell as the target
        return player_pos