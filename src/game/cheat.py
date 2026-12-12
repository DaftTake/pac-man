class CheatMode:
    """Keep ongoing effects and one-time requests together across levels."""

    def __init__(self) -> None:
        """Start each game with all cheats off."""
        self.enabled: bool = False
        self.invincible: bool = False
        self.skip_level_requested: bool = False

    def toggle_enabled(self) -> None:
        """
        Turning cheats off also cancels any skip the engine has yet to read.
        """
        self.enabled = not self.enabled
        if not self.enabled:
            self.invincible = False
            self.skip_level_requested = False

    def toggle_invincible(self) -> None:
        """
        Only allow protection from ghost contact while cheats are enabled.
        """
        if self.enabled:
            self.invincible = not self.invincible

    def request_skip_level(self) -> None:
        """Leave the level change to the engine's next active update."""
        if self.enabled:
            self.skip_level_requested = True

    def take_skip_level(self) -> bool:
        """
        Clear the request as we read it so one press skips only one level.
        """
        requested = self.skip_level_requested
        self.skip_level_requested = False
        return requested

    def active_labels(self) -> list[str]:
        """Show lasting effects on the HUD. A skip has no ongoing effect."""
        if not self.enabled:
            return []
        labels = ["ON"]
        if self.invincible:
            labels.append("INVINCIBLE")
        return labels
