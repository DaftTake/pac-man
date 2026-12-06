class CheatMode:
    def __init__(self):
        self.enabled : bool = False
        self.invincible : bool = False
        self.skip_level_requested : bool = False

    def toggle_enabled(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.invincible = False
            self.skip_level_requested = False

    def toggle_invincible(self) -> None:
        if self.enabled:
            self.invincible = not self.invincible
    
    def request_skip_level(self) -> None:
        if self.enabled:
            self.skip_level_requested = True
    

    def take_skip_level(self) -> bool:
        requested = self.skip_level_requested
        self.skip_level_requested = False
        return requested

    def active_labels(self) -> list[str]:
        if not self.enabled:
            return []
        labels = ["ON"]
        if self.invincible:
            labels.append("INVINCIBLE")
        return labels