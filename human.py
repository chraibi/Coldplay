class Human:
    def __init__(self, human_id: int, speed: float, time_gap: float, repulsion_strength: float, position: tuple[float, float], zone_id: int = -1, route_id: int = -1) -> None:
        self.human_id: int = human_id
        self.speed: float = speed  # in m/s
        self.time_gap: float = time_gap  # Default time gap in seconds
        self.repulsion_strength: float = repulsion_strength  # Default repulsion strength
        self.position: tuple[float, float] = position  # Initial position
        self.zone_id: int = zone_id # Zone assignment
        self.route_id: int = route_id  # To be assigned when added to simulation

        self.agent_id: int = -1  # To be assigned when added to simulation