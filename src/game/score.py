class Score:
    """
    Keep point values separate from the running total in this helper. The
    current engine updates its own score directly.
    """

    def __init__(
        self,
        points_per_pacgum: int,
        points_per_super_pacgum: int,
        points_per_ghost: int,
    ) -> None:

        self.points_per_pacgum: int = points_per_pacgum
        self.points_per_super_pacgum: int = points_per_super_pacgum
        self.points_per_ghost: int = points_per_ghost
        self.value: int = 0

    def add_pacgum(self) -> None:
        self.value += self.points_per_pacgum

    def add_super_pacgum(self) -> None:
        self.value += self.points_per_super_pacgum

    def add_ghost(self) -> None:
        self.value += self.points_per_ghost
